"""Chapter 18: Design Google Maps (design chapter). Volume 2."""
import math
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
DAU = 1_000_000_000
NAV_MIN_WEEK = 35
PEAK = 5
PING_S = 15                # batch: phones record every second, send every 15 s
nav_user_s = DAU * NAV_MIN_WEEK * 60 / 7 / 86_400   # users navigating at any moment
loc_qps = nav_user_s / PING_S
TILE_KB = 100
tiles_z21 = 4 ** 21
tile_pb_raw = tiles_z21 * TILE_KB / 1e12


def tile(lat, lon, z):
    """Web Mercator tile x/y for a zoom level."""
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


LAT, LON = 12.9716, 77.5946
TILES = {z: tile(LAT, LON, z) for z in (5, 10, 15)}

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: loading map tiles
N1 = [node('app', 'Phone', L, 40, 'client'), node('cdn', 'CDN', R, 40), node('store', 'Object storage', R, 150, 'db', w=124)]
S1 = Steps()
x15, y15 = TILES[15]
play_flow(S1, N1, [H(1, 'app', 'app', note='tile URLs'), H(2, 'app', 'cdn'), H(3, 'cdn', 'store'), H(4, 'cdn', 'app', reply=True)],
          'load the map',
          'The map is pre-rendered into 256 × 256 tiles for every zoom level. Showing a screen of map is just downloading static images.',
          [f'The phone works out which tiles cover the screen from the position and zoom. At zoom 15 Bengaluru is tile ({x15}, {y15}).',
           f'It requests /tiles/15/{x15}/{y15}.png from the nearest CDN edge.',
           'On a miss, the CDN fetches the tile from object storage, where every tile was rendered in advance.',
           'The tile comes back and is cached on the phone too. Panning loads neighbouring x/y; zooming loads the next level.'],
          extras={1: ([mp('tile for this spot', [(f'zoom {z}', f'x={x}, y={y}') for z, (x, y) in TILES.items()], {'zoom 15': 'active'})], {})})
d_tiles = diagram('tiles', 'Loading map tiles', 'Bengaluru at zoom 15', S1)

# ---------------------------------------------------------------- diagram 2: navigation request
N2 = [node('app', 'Phone', L, 40, 'client'), node('nav', 'Navigation service', R, 40, w=136),
      node('geo', 'Geocoding', L, 150), node('plan', 'Route planner', R, 150, w=124),
      node('sp', 'Shortest path', L, 260, w=112), node('eta', 'ETA service', R, 260, w=112)]
S2 = Steps()
play_flow(S2, N2, [
    H(1, 'app', 'nav'), H(2, 'nav', 'geo'), H(3, 'nav', 'plan'), H(4, 'plan', 'sp'), H(5, 'plan', 'eta'),
    H(6, 'plan', 'nav', reply=True), H(7, 'nav', 'app', reply=True),
], 'get directions',
    'Directions from Cubbon Park to the airport. The road network is a graph, split into routing tiles at several levels of detail.',
    ['The phone asks for directions from its position to "Kempegowda Airport".',
     'Geocoding turns the address into coordinates.',
     'The route planner is asked for the best few routes.',
     'Shortest-path search (A* or Dijkstra) runs over routing tiles: local streets near both ends, highway-level tiles in between, so it never loads the whole graph.',
     'The ETA service predicts each route\'s time from live and historical traffic.',
     'The planner ranks routes by ETA and filters by preferences (avoid tolls).',
     'The phone shows the routes. While driving, it keeps sending its location; if traffic or a wrong turn changes things, the server reroutes and pushes the update.'])
d_nav = diagram('navigation', 'Getting directions', 'Cubbon Park → airport', S2)

chapter = {
    'slug': 'google-maps', 'title': 'Design Google Maps', 'kind': 'design',
    'blurb': 'Pre-rendered map tiles from a CDN, a tiled road graph for routing, live location updates and ETA.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': ['Show the map, give directions with an ETA, and reroute when traffic changes, for a billion users. Location updates from phones also feed traffic data.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DAU / 1e9:.0f}B daily users navigating {NAV_MIN_WEEK} min a week ≈ {nav_user_s / 1e6:.1f}M navigating at once.',
                     f'Phones batch GPS points and send every {PING_S} s ≈ {loc_qps / 1e6:.1f}M location writes/s on average, ≈ {loc_qps * PEAK / 1e6:.0f}M/s at a {PEAK}× peak.',
                     f'Zoom 21 alone has 4^21 ≈ {tiles_z21 / 1e12:.1f} trillion tiles; most are ocean or empty and compress to almost nothing.']},
        {'heading': 'The core design',
         'bullets': ['Map rendering: tiles pre-rendered per zoom level, served as static files from object storage through a CDN.',
                     'Navigation: geocoding → route planner → shortest path on routing tiles → ETA from traffic → rank routes.',
                     'Location service: phones send batched GPS points; they go into a database and a stream (Kafka) for traffic, ETA and map updates.']},
        {'heading': 'Key decisions',
         'bullets': ['Static tiles beat rendering on demand: cacheable by URL, nothing to compute per request.',
                     'Routing tiles at several levels (local roads, arterials, highways) keep the search small for long trips.',
                     'Batch location updates on the phone to cut write traffic.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Vector tiles instead of images: smaller, and the phone renders and rotates them smoothly.', 'Adaptive ETA and rerouting for users already on a route.',
                     'Offline maps: download the tiles of a region in advance.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Google Maps: how is the map image served to millions of phones cheaply?',
         'a': 'The world is pre-rendered into 256×256 tiles for each zoom level and stored in object storage. Phones compute the tile URLs (zoom/x/y) and fetch them through a CDN.', 'diagram': 'tiles'},
        {'id': 'c02', 'q': 'Why can the phone compute tile URLs itself?',
         'a': 'A tile\'s x/y come from a fixed formula on latitude, longitude and zoom, so no server call is needed to find which tiles to load. That keeps URLs stable and very cacheable.'},
        {'id': 'c03', 'q': 'Walk through a directions request.',
         'a': 'Geocode the destination → route planner → shortest-path search over routing tiles → ETA for each candidate from traffic → rank and filter → return routes.', 'diagram': 'navigation'},
        {'id': 'c04', 'q': 'Why split the road graph into routing tiles at several levels?',
         'a': 'The whole graph is far too big to search. Use detailed local tiles near the start and end, and highway-level tiles in between, loading only the tiles the search touches.'},
        {'id': 'c05', 'q': 'How do phones send location without overwhelming the servers?',
         'a': f'Record a point every second but send a batch every {PING_S} s or so. Writes drop about {PING_S}× with little loss of freshness.',
         'followUp': ('Where do those points go?', 'A write-heavy database plus a stream (Kafka), consumed by traffic, ETA, map-update and analytics services.')},
        {'id': 'c06', 'q': 'How does the ETA stay accurate during a trip?',
         'a': 'Live traffic from location updates plus historical patterns feed a prediction model. For users already navigating, the server re-checks their route and pushes a new ETA or reroute.'},
        {'id': 'c07', 'q': 'Image tiles vs vector tiles?',
         'a': 'Image tiles are simple and ready to display. Vector tiles send geometry instead: smaller over the network, sharp at any zoom, and the phone can rotate and restyle them.'},
    ],
    'design': {
        'prompt': 'Design Google Maps: map display, directions with ETA, and rerouting.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'Which features, and how big?',
             'bullets': ['Show the map; directions with ETA; live location updates; reroute on traffic.',
                         f'{DAU / 1e9:.0f}B daily users; ≈ {loc_qps / 1e6:.1f}M location writes/s with batching (≈ {loc_qps * PEAK / 1e6:.0f}M/s at peak); trillions of tiles.']},
            {'title': 'API and data', 'prompt': 'What are the main calls and stores?',
             'bullets': ['GET /tiles/{z}/{x}/{y} (static, CDN).', 'GET /directions?from&to&mode → routes with ETA.', 'POST /locations (batch of GPS points).',
                         'Routing tiles (graph) in object storage; user locations in a write-heavy DB; geocoding table in a key-value store.']},
            {'title': 'High-level design', 'prompt': 'Sketch the three paths.',
             'bullets': ['Tiles: phone → CDN → object storage.', 'Navigation: geocoding, route planner, shortest path, ETA, ranker.', 'Location: phones → location service → DB and Kafka.'],
             'diagram': 'navigation'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Hierarchical routing tiles; precomputing shortcuts.', 'Traffic and ETA from streaming location data.',
                         'Pushing reroutes to drivers already navigating.', 'Vector tiles; offline maps.'], 'diagram': 'tiles'},
        ],
    },
    'diagrams': [d_tiles, d_nav],
}

write_catalog()
save_chapter(chapter)
