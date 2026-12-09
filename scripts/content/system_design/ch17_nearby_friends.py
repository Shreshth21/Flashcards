"""Chapter 17: Design Nearby Friends (design chapter). Volume 2."""
import math
from sdlib import Steps, H, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
DAU = 100_000_000
ONLINE = 0.10
EVERY_S = 30
FRIENDS = 400
online = DAU * ONLINE
updates_s = online / EVERY_S
# each update is published to the user's channel; about 10% of friends are online and subscribed
fanout_s = updates_s * FRIENDS * ONLINE
RADIUS_KM = 5


def km(a, b):
    """Haversine distance in km."""
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


ANA = (12.9716, 77.5946)      # Cubbon Park
BEN = (12.9756, 77.6066)      # MG Road
CHE = (13.1986, 77.7066)      # Airport
d_ben, d_che = km(ANA, BEN), km(ANA, CHE)
assert d_ben < RADIUS_KM < d_che

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: a location update fans out
N1 = [node('ana', 'Ana\'s phone', L, 40, 'client'), node('ws1', 'WebSocket server', L, 150, w=124),
      node('cache', 'Location cache', R, 40, 'cache', w=124), node('hist', 'Location history', R, 150, 'db', w=124),
      node('pubsub', 'Redis pub/sub', R, 260, w=124), node('ws2', 'WebSocket server', L, 260, w=124),
      node('ben', 'Ben\'s phone', L, 370, 'client')]
S1 = Steps()
play_flow(S1, N1, [
    H(1, 'ana', 'ws1'), H(2, 'ws1', 'cache'), H(3, 'ws1', 'hist'), H(4, 'ws1', 'pubsub'), H(5, 'pubsub', 'ws2'),
    H(6, 'ws2', 'ben'),
], 'a location update',
    'Ana\'s app sends her location every 30 seconds over a WebSocket. Each user has a pub/sub channel; friends who are online subscribe to it.',
    ['Ana\'s phone sends her new location on its open WebSocket.',
     'Her WebSocket server stores it in the location cache with a TTL. When she goes quiet, the entry expires and she drops off everyone\'s map.',
     'It also appends it to the location history database (for analytics or ML), off the hot path.',
     'It publishes the update to Ana\'s channel in Redis pub/sub.',
     'Ben is online and subscribed to Ana\'s channel, so his WebSocket server receives the update.',
     f'Ben\'s server computes the distance ({d_ben:.1f} km, inside {RADIUS_KM} km) and pushes it to Ben\'s phone. For Che, {d_che:.0f} km away, nothing is sent.'],
    extras={2: ([mp('location cache', [('ana', f'{ANA[0]}, {ANA[1]} · TTL 10 min')])], {}),
            6: ([mp('distance check (Ben\'s friends)', [('Ana', f'{d_ben:.1f} km ✓'), ('Che → Ana', f'{d_che:.0f} km ✗')], {'Ana': 'good', 'Che → Ana': 'bad'})], {})})
d_update = diagram('update', 'One location update', 'Ana moves, Ben sees it', S1)

# ---------------------------------------------------------------- diagram 2: going online
S2 = Steps()
S2.add('Ben opens the app. His WebSocket server has to build his first map and set up updates.', text('Ben', 'connects'))
S2.add('It loads Ben\'s friend list (from the user database, cached).', mp('Ben\'s friends', [('ana', 'friend'), ('che', 'friend'), ('dev', 'friend')]))
S2.add('It reads each friend\'s last location from the location cache in one batch. Dev\'s entry has expired, so he counts as offline.',
       mp('location cache', [('ana', 'Cubbon Park'), ('che', 'Airport'), ('dev', '(expired)')], {'dev': 'muted'}))
S2.add(f'Keep the friends within {RADIUS_KM} km and send them to the phone. Then subscribe to every friend\'s channel, near or far, since far friends may come closer.',
       mp('subscriptions', [('ana', 'nearby'), ('che', 'far, still subscribed'), ('dev', 'subscribed')], {'ana': 'good'}))
d_online = diagram('online', 'Going online', 'Ben opens the app', S2)

chapter = {
    'slug': 'nearby-friends', 'title': 'Design Nearby Friends', 'kind': 'design',
    'blurb': 'Show friends within a few kilometres, live: WebSockets, a location cache with TTLs, and a pub/sub channel per user.',
    'readMinutes': 4,
    'recap': [
        {'heading': 'The problem', 'body': [f'Users who opt in see which friends are within {RADIUS_KM} km, with distance and last-updated time, refreshed every {EVERY_S} seconds. Unlike a proximity search, both sides move.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DAU // 1_000_000}M daily users, {int(ONLINE * 100)}% online at once = {online / 1e6:.0f}M connections.',
                     f'One update every {EVERY_S} s ≈ {updates_s:,.0f} updates/s.',
                     f'~{FRIENDS} friends each, {int(ONLINE * 100)}% of them online ≈ {fanout_s / 1e6:.0f}M pushes to check per second: fan-out dominates.']},
        {'heading': 'The core design',
         'bullets': ['Phones keep a WebSocket to stateful WebSocket servers.', 'Latest locations in a cache with a TTL; full history in a write-heavy database (Cassandra).',
                     'A pub/sub channel per user: an update is published once and reaches every subscribed friend\'s server, which checks the distance.']},
        {'heading': 'Key decisions',
         'bullets': ['Redis pub/sub channels are cheap (tiny, created on subscribe); shard them across many Redis servers with consistent hashing.',
                     'The distance check happens on the receiver\'s server, which knows its own user\'s location.',
                     'Only the latest location matters, so losing an update is fine: the next one arrives in 30 s.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Deploys: drain WebSocket servers slowly so users reconnect gradually.', 'Users with thousands of friends: cap the list, or switch to a geohash channel per area.',
                     'Random strangers nearby (opt-in): subscribe to geohash channels instead of friends.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Nearby friends: what makes it harder than a proximity search for businesses?',
         'a': 'Both sides move and the answer must update live. Instead of a read-heavy index, it is a stream of location updates fanned out to friends.', 'diagram': 'update'},
        {'id': 'c02', 'q': 'Walk through what happens when a user\'s location changes.',
         'a': 'Phone → its WebSocket server → save to the location cache (with TTL) and history → publish on the user\'s pub/sub channel → each subscribed friend\'s server computes the distance and pushes it only if within range.', 'diagram': 'update'},
        {'id': 'c03', 'q': 'Why does the location cache use a TTL?',
         'a': 'A user who closes the app or loses signal stops sending updates. When their entry expires, they count as inactive and vanish from friends\' maps without any cleanup job.'},
        {'id': 'c04', 'q': 'Why a pub/sub channel per user rather than looking up each friend on every update?',
         'a': 'Publishing once lets the pub/sub layer route the update to exactly the servers that care. Channels cost almost nothing, so millions are fine; shard them over many Redis servers.',
         'followUp': ('Where is the distance computed?', 'On the subscriber\'s WebSocket server, which holds its own user\'s location in memory.')},
        {'id': 'c05', 'q': 'What happens when a user opens the app?',
         'a': 'Their server loads the friend list, batch-reads friends\' latest locations from the cache, sends those within range, and subscribes to every friend\'s channel.', 'diagram': 'online'},
        {'id': 'c06', 'q': 'What is the hard part of scaling the WebSocket servers?',
         'a': 'They are stateful: each holds open connections. Scaling down or deploying means draining connections so clients reconnect gradually, not all at once.'},
        {'id': 'c07', 'q': 'What is the bottleneck in nearby friends?',
         'a': f'Fan-out: each update goes to many friends. With our numbers that is ≈ {fanout_s / 1e6:.0f}M distance checks per second, which is why pub/sub is spread over many servers.'},
        {'id': 'c08', 'q': 'Which database fits location history, and why?',
         'a': 'A write-heavy, horizontally scalable store such as Cassandra: huge append volume, simple access by user and time.'},
    ],
    'design': {
        'prompt': 'Design a feature that shows which of your friends are near you, updating live.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What exactly is shown, and how often?',
             'bullets': [f'Friends within {RADIUS_KM} km, with distance and timestamp; refresh every {EVERY_S} s; inactive users disappear.',
                         f'{online / 1e6:.0f}M concurrent users → ≈ {updates_s:,.0f} updates/s and far more fan-out.']},
            {'title': 'API and data model', 'prompt': 'What goes over the wire, and what is stored?',
             'bullets': ['WebSocket messages: location update (client → server); friend location (server → client); init.',
                         'Location cache: user_id → (lat, lon, time) with TTL. History: (user_id, time, lat, lon) in Cassandra.']},
            {'title': 'High-level design', 'prompt': 'Sketch the boxes.',
             'bullets': ['WebSocket servers; location cache; history DB; Redis pub/sub; user/friend API over HTTP.'], 'diagram': 'update'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it get hard?',
             'bullets': ['Sharding pub/sub with consistent hashing; resizing it carefully.', 'Draining stateful servers on deploy.',
                         'Users with huge friend lists; "nearby strangers" via geohash channels.'], 'diagram': 'online'},
        ],
    },
    'diagrams': [d_update, d_online],
}

write_catalog()
save_chapter(chapter)
