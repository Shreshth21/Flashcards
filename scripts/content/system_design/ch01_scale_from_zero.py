"""Chapter 1: Scale From Zero to Millions of Users (concept chapter)."""
from sdlib import Steps, H, L_, arch, arr, diagram, mp, node, play_flow, save_chapter, write_catalog

# ---------------------------------------------------------------- diagram 1: growing the architecture
LX, RX = 70, 250
N = {
    'client': node('client', 'Users', LX, 30, 'client'),
    'dns': node('dns', 'DNS', RX, 30),
    'single': node('single', 'Web + DB', LX, 120),
    'web1': node('web', 'Web server', LX, 120),
    'db1': node('db', 'Database', LX, 210, 'db'),
    'lb': node('lb', 'Load balancer', LX, 120),
    'web2': node('web', 'Web servers ×2', LX, 210, w=120),
    'db2': node('db', 'Primary DB', LX, 300, 'db'),
    'rep': node('rep', 'Read replicas', RX, 300, 'db', w=120),
    'cache': node('cache', 'Cache + sessions', RX, 210, 'cache', w=130),
    'cdn': node('cdn', 'CDN', RX, 120),
}


def stage(keys, links, new):
    return arch([N[k] for k in keys], [L_(*l) for l in links], {k: 'active' for k in new}, 'architecture')


S = Steps()
S.add('Day one: one machine runs the website and the database. Users find it through DNS.',
      stage(['client', 'dns', 'single'], [('client', 'dns'), ('client', 'single')], ['single']))
S.add('Split the database onto its own machine, so web traffic and data can grow separately.',
      stage(['client', 'dns', 'web1', 'db1'], [('client', 'dns'), ('client', 'web'), ('web', 'db')], ['db']))
S.add('Put a load balancer in front of two or more web servers. One server can die and the site stays up; add servers as traffic grows.',
      stage(['client', 'dns', 'lb', 'web2', 'db2'],
            [('client', 'dns'), ('client', 'lb'), ('lb', 'web'), ('web', 'db')], ['lb', 'web']))
S.add('Replicate the database: writes go to the primary, reads spread across replicas. A replica can be promoted if the primary fails.',
      stage(['client', 'dns', 'lb', 'web2', 'db2', 'rep'],
            [('client', 'dns'), ('client', 'lb'), ('lb', 'web'), ('web', 'db'), ('db', 'rep')], ['rep']))
S.add('Add a cache for hot data, and keep login sessions there too, so any web server can handle any request (a stateless web tier).',
      stage(['client', 'dns', 'lb', 'web2', 'db2', 'rep', 'cache'],
            [('client', 'dns'), ('client', 'lb'), ('lb', 'web'), ('web', 'db'), ('db', 'rep'), ('web', 'cache')], ['cache']))
S.add('Serve images, scripts and videos from a CDN close to each user, so they never reach your servers.',
      stage(['client', 'dns', 'lb', 'web2', 'db2', 'rep', 'cache', 'cdn'],
            [('client', 'dns'), ('client', 'lb'), ('lb', 'web'), ('web', 'db'), ('db', 'rep'), ('web', 'cache'), ('client', 'cdn')], ['cdn']))
S.add('Next steps at real scale: message queues for slow work, several data centres, and sharding the database (see the cards).',
      stage(['client', 'dns', 'lb', 'web2', 'db2', 'rep', 'cache', 'cdn'],
            [('client', 'dns'), ('client', 'lb'), ('lb', 'web'), ('web', 'db'), ('db', 'rep'), ('web', 'cache'), ('client', 'cdn')], []))
d_grow = diagram('growth', 'Growing the architecture', 'one server → millions of users', S)

# ---------------------------------------------------------------- diagram 2: one request through the scaled design
F = [node('client', 'Users', LX, 52, 'client'), node('dns', 'DNS', RX, 52), node('lb', 'Load balancer', LX, 142),
     node('cdn', 'CDN', RX, 142), node('web', 'Web servers', LX, 232), node('cache', 'Cache', RX, 232, 'cache'),
     node('db', 'DB replica', LX, 322, 'db')]
S2 = Steps()
play_flow(S2, F, [
    H(1, 'client', 'dns'), H(2, 'dns', 'client', reply=True),
    H(3, 'client', 'cdn', side=-1),
    H(4, 'client', 'lb'), H(5, 'lb', 'web'), H(6, 'web', 'cache'), H(7, 'web', 'db'),
    H(8, 'web', 'lb', reply=True), H(9, 'lb', 'client', reply=True),
], 'one page load',
    'A user opens the site. Static files and API calls take different paths.',
    ['The browser asks DNS for the site\'s address.',
     'DNS answers with the load balancer\'s public IP (often the nearest data centre\'s).',
     'Images, CSS and scripts come from the CDN edge closest to the user.',
     'The page\'s API call goes to the load balancer.',
     'It forwards to any healthy web server. Servers keep no session state, so any one works.',
     'The server reads the session and hot data from the cache first.',
     'On a cache miss it reads from a database replica, then fills the cache.',
     'The web server returns the response.',
     'The load balancer passes it back to the browser.'])
d_req = diagram('request', 'One request through the scaled design', 'a page load', S2)

# ---------------------------------------------------------------- diagram 3: sharding by user id
S3 = Steps()
users = [(1017, 'ana'), (2290, 'raj'), (3303, 'li'), (4471, 'sam'), (5512, 'zoe'), (6880, 'kai')]
shards = {i: [] for i in range(4)}
S3.add('One database is full. Split users across 4 shards. The shard key is user_id; the rule is user_id % 4.',
       mp('shards', [(f'shard {i}', '—') for i in range(4)]))
for uid, name in users:
    s = uid % 4
    shards[s].append(name)
    S3.add(f'user {uid} ({name}): {uid} % 4 = {s} → shard {s}. Every query for this user goes straight to one shard.',
           mp('shards', [(f'shard {i}', ', '.join(v) or '—') for i, v in shards.items()], {f'shard {s}': 'active'}), user_id=uid)
S3.add('Trouble spots: if ana is a celebrity, shard 1 gets far more traffic than the rest (a hot key); adding a 5th shard changes % 5 for most users (use consistent hashing); joins across shards no longer work.',
       mp('shards', [(f'shard {i}', ', '.join(v) or '—') for i, v in shards.items()], {'shard 1': 'bad'}))
d_shard = diagram('sharding', 'Sharding users by key', 'user_id % 4', S3)

chapter = {
    'slug': 'scale-from-zero', 'title': 'Scale From Zero to Millions of Users', 'kind': 'concept',
    'blurb': 'The standard path from one server to a fault-tolerant, multi-tier system, one bottleneck at a time.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The idea', 'body': ['Start with one box and fix the next bottleneck each time traffic grows. Each step removes a single point of failure or moves load somewhere cheaper.']},
        {'heading': 'The usual steps',
         'bullets': ['Split web and database tiers so each can scale on its own.',
                     'Load balancer + several web servers: horizontal scaling and failover.',
                     'Database replication: one primary for writes, replicas for reads.',
                     'Cache hot reads; CDN for static files.',
                     'Make the web tier stateless: sessions live in a shared store.',
                     'Message queues for slow work; several data centres; shard the data.']},
        {'heading': 'Trade-offs to mention',
         'bullets': ['Vertical scaling is simple but has a ceiling and no failover.',
                     'Replicas give read scale but lag behind the primary.',
                     'Caches and CDNs add speed but bring staleness and invalidation work.',
                     'Sharding scales writes but makes joins, resharding and hot keys hard.']},
        {'heading': 'Keep it running', 'bullets': ['Logs, metrics and alerts per tier; automated deploys and tests. At scale you cannot fix what you cannot see.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Vertical vs horizontal scaling: what is the difference, and when does vertical stop working?',
         'a': 'Vertical: a bigger machine (more CPU, RAM). Horizontal: more machines behind a load balancer.',
         'bullets': ['Vertical is simplest but has a hardware ceiling and is a single point of failure.', 'Horizontal scales further and survives a machine failing, but needs a load balancer and stateless servers.']},
        {'id': 'c02', 'q': 'What two problems does a load balancer solve?',
         'a': 'It spreads traffic across web servers, and it routes around a server that goes down.',
         'bullets': ['Clients talk to its public IP; servers sit on private IPs.', 'Add servers behind it when traffic grows.'], 'diagram': 'growth'},
        {'id': 'c03', 'q': 'How does primary–replica database replication work, and what does it buy you?',
         'a': 'All writes go to the primary, which streams changes to replicas; reads are spread across replicas.',
         'bullets': ['More read throughput, and data survives a machine loss.', 'If the primary fails, promote a replica; replicas may lag, so a just-written value can be missing.'], 'diagram': 'growth'},
        {'id': 'c04', 'q': 'What should you think about before adding a cache?',
         'a': 'Cache data that is read often and changes rarely, and decide how it goes stale and gets evicted.',
         'bullets': ['Expiry (TTL): too short means many misses, too long means stale data.', 'Eviction when full: LRU is the usual default.', 'Keep the database as the source of truth; one cache server is a single point of failure.']},
        {'id': 'c05', 'q': 'What does a CDN do, and what are the catches?',
         'a': 'Servers spread around the world keep copies of static files (images, video, CSS, JS) and serve each user from the nearest one.',
         'bullets': ['Costs money per byte, so do not put rarely used files there.', 'Set sensible TTLs; change files by versioned URLs (app.v42.js) rather than purging.', 'Have a fallback to the origin if the CDN is down.']},
        {'id': 'c06', 'q': 'Why make the web tier stateless, and how?',
         'a': 'If a server keeps a user\'s session, that user must always hit the same server (sticky sessions), which makes scaling and failover painful.',
         'bullets': ['Move session data to a shared store (Redis, a NoSQL database).', 'Then any server can handle any request, and autoscaling is easy.'], 'diagram': 'request'},
        {'id': 'c07', 'q': 'What changes when you run in several data centres?',
         'a': 'GeoDNS sends each user to a nearby data centre; if one fails, traffic moves to another.',
         'bullets': ['Data must be replicated across regions.', 'Caches and deploys must stay consistent everywhere.', 'Test failover regularly.']},
        {'id': 'c08', 'q': 'What is a message queue for in a web system?',
         'a': 'Producers put jobs on a durable queue; workers take them off later. Slow work (image processing, emails) leaves the request path.',
         'bullets': ['Producers and consumers scale and fail independently.', 'Queue length tells you when to add workers.']},
        {'id': 'c09', 'q': 'What is sharding, and how do you pick a shard key?',
         'a': 'Split one large database into many smaller ones with the same schema. A shard key (like user_id) decides which shard a row lives on.',
         'bullets': ['Pick a key that spreads data and traffic evenly.', 'Queries that know the key hit one shard.'], 'diagram': 'sharding'},
        {'id': 'c10', 'q': 'What gets hard once data is sharded?',
         'a': 'Resharding when shards fill up, hot keys that overload one shard, and joins across shards.',
         'bullets': ['Consistent hashing reduces data movement when shards are added.', 'Give very hot keys their own shard.', 'Denormalise so queries stay on one shard.'], 'diagram': 'sharding'},
        {'id': 'c11', 'q': 'Besides more servers, what does a large system need to stay healthy?',
         'a': 'Observability and automation: logs, metrics (host, tier, business) and alerts, plus automated builds, tests and deploys.'},
    ],
    'diagrams': [d_grow, d_req, d_shard],
}

write_catalog()
save_chapter(chapter)
