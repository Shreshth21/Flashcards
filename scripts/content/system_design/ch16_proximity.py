"""Chapter 16: Design a Proximity Service (design chapter). Volume 2."""
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
DAU = 100_000_000
SEARCHES = 5
BUSINESSES = 200_000_000
qps = DAU * SEARCHES / 86_400
BIZ_BYTES = 1_000
biz_gb = BUSINESSES * BIZ_BYTES / 1e9
# geohash index: one row per business (geohash, business id) ≈ 30 bytes
idx_gb = BUSINESSES * 30 / 1e9

# ---------------------------------------------------------------- geohash, computed for real
B32 = '0123456789bcdefghjkmnpqrstuvwxyz'


def geohash(lat, lon, prec):
    lat_r, lon_r = [-90.0, 90.0], [-180.0, 180.0]
    bits, out, even, ch, n = [], [], True, 0, 0
    while len(out) < prec:
        r, v = (lon_r, lon) if even else (lat_r, lat)
        mid = (r[0] + r[1]) / 2
        if v >= mid:
            ch, r[0] = ch * 2 + 1, mid
            bits.append(1)
        else:
            ch, r[1] = ch * 2, mid
            bits.append(0)
        even = not even
        n += 1
        if n == 5:
            out.append(B32[ch])
            ch, n = 0, 0
    return ''.join(out), bits


# MG Road, Bengaluru
LAT, LON = 12.9756, 77.6066
G6, BITS = geohash(LAT, LON, 6)
G4 = G6[:4]
G5 = G6[:5]
CELL_KM = {4: '39 × 20 km', 5: '4.9 × 4.9 km', 6: '1.2 × 0.6 km', 7: '153 × 153 m'}

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: search nearby
N1 = [node('client', 'App', L, 40, 'client'), node('lb', 'Load balancer', R, 40),
      node('lbs', 'Location service', R, 150, w=124), node('geo', 'Geo index cache', L, 150, 'cache', w=124),
      node('biz', 'Business cache', R, 290, 'cache', w=124), node('db', 'DB replicas', L, 290, 'db')]
S1 = Steps()
play_flow(S1, N1, [
    H(1, 'client', 'lb'), H(2, 'lb', 'lbs'), H(3, 'lbs', 'geo'),
    H(4, 'lbs', 'biz'), H(5, 'biz', 'db'), H(6, 'lbs', 'lb', reply=True), H(7, 'lb', 'client', reply=True),
], 'search nearby',
    f'Someone near MG Road searches for restaurants within 500 m. The location service is read-only and stateless; the geo index and business details are cached.',
    ['GET /search/nearby?lat=12.9756&lon=77.6066&radius=500.',
     'The load balancer routes /search to the location service (LBS). Business edits go to a separate business service.',
     f'The LBS picks a precision whose cells are about the radius (6 → {CELL_KM[6]}), computes the user\'s geohash ({G6}) and its 8 neighbours, and reads the business IDs stored under those 9 cells.',
     'Fetch name, address and rating for those IDs from the business cache.',
     'Any IDs missing from the cache are read from a database replica and cached for next time.',
     'Drop the ones farther than 500 m (exact distance), sort by distance and rating, and return a page.',
     'The app shows the pins.'],
    extras={3: ([text('geohash', G6), mp('geo index', [(G6, '[b12, b87, b301]'), ('…8 neighbours', '[b44, …]')])], {})})
d_search = diagram('search', 'Searching nearby', 'restaurants within 500 m', S1)

# ---------------------------------------------------------------- diagram 2: geohash
S2 = Steps()
S2.add('Geohash turns a point into a short string: split the world in half again and again, alternating longitude and latitude, writing 1 for the upper half and 0 for the lower.',
       text('point', f'MG Road: {LAT}, {LON}'))
S2.add(f'The first 10 bits (5 for longitude, 5 for latitude, interleaved). Every 5 bits become one base-32 character.',
       arr([str(b) for b in BITS[:10]], {i: ('active' if i % 2 == 0 else 'compare') for i in range(10)}, label='bits (lon, lat, lon, …)', indices=False),
       text('first 2 characters', G6[:2]))
S2.add(f'Keep going to the precision you need. Each extra character shrinks the cell about 32 times.',
       mp('precision → cell size', [(f'{p} "{G6[:p] if p <= 6 else G6 + "…"}"', CELL_KM[p]) for p in (4, 5, 6, 7)], {6: 'good'}))
S2.add('Shared prefix ≈ nearby: every business in cell ' + G5 + ' has a geohash starting with "' + G5 + '", so a search is a prefix lookup.',
       mp('geo index (prefix lookup)', [(G6, 'b12, b87, b301'), (G5 + 'x', 'b44'), (G5 + 'q', 'b9, b210')], {G6: 'active'}))
S2.add('Edge problem: two places a few metres apart can sit in different cells with no common prefix. So always search the user\'s cell plus its 8 neighbours.',
       arr(['NW', 'N', 'NE', 'W', G6, 'E', 'SW', 'S', 'SE'], {4: 'active'}, label='9 cells searched', indices=False))
d_geohash = diagram('geohash', 'How geohash works', f'{LAT}, {LON}', S2)

chapter = {
    'slug': 'proximity-service', 'title': 'Design a Proximity Service', 'kind': 'design',
    'blurb': 'Find businesses near a point fast: a read-heavy search over a geospatial index (geohash or quadtree).',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['Given a location and a radius, return nearby businesses (like Yelp\'s "near me"). Owners add and edit businesses, but changes may take effect the next day.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DAU // 1_000_000}M daily users × {SEARCHES} searches ≈ {qps:,.0f} searches/s.',
                     f'{BUSINESSES // 1_000_000}M businesses × ~1 KB ≈ {biz_gb:,.0f} GB of details; the geo index is only ≈ {idx_gb:,.0f} GB, so it fits in memory.']},
        {'heading': 'The core design',
         'bullets': ['A stateless location service (LBS) for searches; a separate business service for edits.',
                     'A geospatial index maps cells to business IDs; details come from a cache backed by database replicas.',
                     'Search: the user\'s cell plus its 8 neighbours, then filter by exact distance and rank.']},
        {'heading': 'Key decisions',
         'bullets': ['Index: geohash (simple prefix strings, easy to store in any table or cache) vs quadtree (adapts to density, built in memory) vs Google S2.',
                     'Read-heavy and small: cache the whole index, scale reads with replicas; no need to shard.',
                     'Edits are rare and not urgent: rebuild or update the index nightly.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Too few results: widen the search by dropping a geohash character.', 'Filters (open now, price) applied after the geo lookup.',
                     'Multi-region deployment close to users; respect local data laws.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Proximity service: why not just SELECT businesses WHERE lat BETWEEN … AND lon BETWEEN …?',
         'a': 'Two separate range conditions: an index on latitude finds a whole horizontal band of the world, an index on longitude a vertical one, and intersecting them is slow. You need an index that keeps nearby points together.',
         'diagram': 'geohash'},
        {'id': 'c02', 'q': 'How does geohash encode a location?',
         'a': 'Repeatedly halve the world, alternating longitude and latitude, writing a bit for which half the point is in. Every 5 bits become one base-32 character. Longer strings mean smaller cells.',
         'bullets': [f'Precision 6 ≈ {CELL_KM[6]}; precision 5 ≈ {CELL_KM[5]}.'], 'diagram': 'geohash'},
        {'id': 'c03', 'q': 'Why search the 8 neighbouring geohash cells as well as the user\'s own?',
         'a': 'A user near a cell\'s edge can be metres from businesses in the next cell, which may share no prefix at all. Searching all 9 cells covers the radius.', 'diagram': 'geohash'},
        {'id': 'c04', 'q': 'Geohash vs quadtree: when would you pick each?',
         'a': 'Geohash: fixed grid, plain strings, easy to store in a table or cache and to update. Quadtree: splits a cell only where it is crowded (say, over 100 businesses), so dense cities get small cells; it is built in memory on each server and slower to update.'},
        {'id': 'c05', 'q': 'Walk through a nearby search end to end.',
         'a': 'Load balancer → location service → compute geohash and neighbours → business IDs from the geo index cache → details from the business cache → filter by exact distance, rank, return.', 'diagram': 'search'},
        {'id': 'c06', 'q': 'Does the proximity service need sharding?',
         'a': f'Usually not. The geo index is only ≈ {idx_gb:,.0f} GB and the traffic is reads, so a primary for writes plus read replicas and caches is enough.'},
        {'id': 'c07', 'q': 'A search returns too few results. What do you do?',
         'a': 'Widen it: drop the last geohash character to search a cell about 32 times bigger, and repeat until there are enough.'},
        {'id': 'c08', 'q': 'Why separate the location service from the business service?',
         'a': 'Searches are huge, read-only and latency-sensitive; edits are rare writes. Separate services scale, deploy and cache independently.',
         'followUp': ('How fast must an edit show up in search?', 'Not immediately: agreeing that changes appear the next day lets you rebuild the index in a nightly job.')},
    ],
    'design': {
        'prompt': 'Design a service that finds restaurants near a user (like Yelp\'s nearby search).',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What does it do, and how big is it?',
             'bullets': ['Search by location and radius; view business details; owners add, edit and delete businesses.',
                         'Low latency for search; high availability; edits can be slow to appear.',
                         f'≈ {qps:,.0f} searches/s at {DAU // 1_000_000}M daily users; {BUSINESSES // 1_000_000}M businesses.']},
            {'title': 'API and data model', 'prompt': 'Which endpoints and tables?',
             'bullets': ['GET /search/nearby?lat&lon&radius → businesses (paged).', 'GET/POST/PUT/DELETE /businesses/{id}.',
                         'business(id, name, address, lat, lon, …); geo_index(geohash, business_id), one row per business.']},
            {'title': 'High-level design', 'prompt': 'Sketch the boxes.',
             'bullets': ['Load balancer → location service (search) and business service (edits).', 'Geo index and business details in caches; database primary plus read replicas.'],
             'diagram': 'search'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get interesting?',
             'bullets': ['Geohash vs quadtree vs S2; pick precision from the radius; 9-cell search.', 'Widen when results are few.',
                         'Caching the geohash → IDs map; nightly index rebuilds.', 'Region-local deployments.'],
             'diagram': 'geohash'},
        ],
    },
    'diagrams': [d_search, d_geohash],
}

write_catalog()
save_chapter(chapter)
