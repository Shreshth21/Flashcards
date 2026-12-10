"""Building blocks: the recurring components of System Design, each linked to the chapters that use it.

Each block is stored like a chapter (content/system-design/chapters/block-<id>.json, kind 'block'),
so marking it read, reviewing its cards and the forecast all work unchanged. `usedIn` lists the
chapters that rely on it, with one line on how. All wording and diagrams are original.
"""
from sdlib import CATALOG, H, Steps, arr, diagram, graph, grid, intervals, mp, node, play_flow, save_chapter, text, write_catalog

BLOCKS = []
from blocks_v2 import EXTRA_USED  # noqa: E402  Volume 2 chapters that use the older blocks


def block(id_, title, blurb, recap, cards, diagrams, used_in, credit=None):
    slug = f'block-{id_}'
    BLOCKS.append(next(c for c in CATALOG if c['slug'] == slug))
    assert BLOCKS[-1]['title'] == title and BLOCKS[-1]['number'] == 100 + len(BLOCKS), slug
    for i, c in enumerate(cards, 1):
        c['id'] = f'c{i:02d}'
    return {
        'slug': slug, 'title': title, 'kind': 'block', 'blurb': blurb, 'readMinutes': 2,
        'recap': recap, 'cards': cards, 'diagrams': diagrams,
        'usedIn': [{'chapter': ch, 'note': note} for ch, note in [*used_in, *EXTRA_USED.get(id_, [])]],
        **({'credit': credit} if credit else {}),
    }


def R(heading, body=None, bullets=None):
    r = {'heading': heading}
    if body: r['body'] = body
    if bullets: r['bullets'] = bullets
    return r


def C(q, a, bullets=None, diagram=None, follow=None):
    c = {'q': q, 'a': a}
    if bullets: c['bullets'] = bullets
    if diagram: c['diagram'] = diagram
    if follow: c['followUp'] = {'q': follow[0], 'a': follow[1]}
    return c


chapters = []

# ---------------------------------------------------------------- caching
S = Steps()
NODES = [node('web', 'Web server', 90, 60), node('cache', 'Cache', 250, 60, w=96), node('db', 'Database', 90, 200, 'db', w=112)]
play_flow(S, NODES, [H(1, 'web', 'cache'), H(2, 'cache', 'web', reply=True), H(3, 'web', 'db'), H(4, 'db', 'web', reply=True), H(5, 'web', 'cache')],
          None,
          'Cache-aside: the application checks the cache first and fills it on a miss.',
          ['Look up user:42 in the cache.', 'Miss: nothing stored yet.', 'Read the row from the database.', 'The database returns it.',
           'Store it in the cache with a TTL, so the next read of user:42 skips the database.'])
chapters.append(block(
    'caching', 'Caching', 'Keep hot data in memory so most reads never reach the database.',
    [R('What it is', ['A fast key-value store in memory (Redis, Memcached) holding copies of data that is read often.']),
     R('How it is used', bullets=['Cache-aside: read the cache, on a miss read the database and fill the cache.', 'Write-through: write to cache and database together.',
                                  'Expire entries with a TTL; evict with LRU when memory is full.']),
     R('Trade-offs', bullets=['Stale data until the TTL runs out or the entry is invalidated.', 'Cache stampede when a hot key expires: many requests hit the database at once.',
                              'Memory is expensive: size it for the hot set, not everything.'])],
    [C('Walk through a cache-aside read.', 'Check the cache; on a miss read the database, return the value and store it in the cache with a TTL.', diagram='cache-aside'),
     C('When is caching a bad fit?', 'Data that changes on almost every read, data read only once, or data that must be strongly consistent with no tolerance for staleness.'),
     C('How do you keep a cache from serving stale data forever?', 'Give entries a TTL, and delete or update the cached key when the source data changes.'),
     C('What is a cache stampede and how do you soften it?', 'A hot key expires and many requests miss at once, all hitting the database.',
       ['Let one request refill the key while others wait (a lock).', 'Add jitter to TTLs so keys don\'t expire together.', 'Refresh popular keys before they expire.']),
     C('Which eviction policy would you pick, and why?', 'LRU for most workloads, since recently read items tend to be read again; LFU when a steady set of keys stays popular for a long time; TTL-only expiry when freshness matters more than memory.'),
     C('Write-through vs write-back vs write-around?', 'They differ in when the cache sees a write.',
       ['Write-through: update cache and database together. Reads stay fresh; writes are slower.', 'Write-back: update the cache and flush to the database later. Fast writes, but a cache crash can lose data.', 'Write-around: write only the database and let later reads fill the cache. Good when fresh data is rarely read soon after.'])],
    [diagram('cache-aside', 'Cache-aside read', 'user:42, first read', S)],
    [('scale-from-zero', 'A cache tier in front of the database takes most reads.'),
     ('rate-limiter', 'Request counters live in an in-memory store with expiry.'),
     ('url-shortener', 'Hot code → long URL pairs are cached so redirects skip the database.'),
     ('news-feed', 'Each user\'s feed (post IDs) is kept in a cache.'),
     ('search-autocomplete', 'Top suggestions per prefix are cached, down to the browser.'),
     ('youtube', 'Video metadata and popular thumbnails are cached.'),
     ('google-drive', 'File metadata is cached in front of the metadata database.')],
))

# ---------------------------------------------------------------- CDN
S = Steps()
NODES = [node('u', 'Viewer', 70, 60, 'client', w=96), node('edge', 'CDN edge', 250, 60, w=104), node('origin', 'Origin', 250, 200, w=104)]
play_flow(S, NODES, [H(1, 'u', 'edge'), H(2, 'edge', 'origin'), H(3, 'origin', 'edge', reply=True), H(4, 'edge', 'u', reply=True)],
          None,
          'A CDN serves static files from a server close to the viewer.',
          ['The viewer asks the nearest edge for logo.png.', 'The edge doesn\'t have it yet: it asks the origin.', 'The origin sends the file; the edge keeps a copy until its TTL expires.',
           'The viewer gets the file. Everyone nearby is now served straight from the edge.'])
chapters.append(block(
    'cdn', 'Content delivery network (CDN)', 'Serve static and media files from servers near the user.',
    [R('What it is', ['A network of edge servers around the world that cache static files: images, scripts, video segments.']),
     R('How it is used', bullets=['Pull: the edge fetches from the origin on the first request, then caches.', 'Push: you upload files to the CDN ahead of time.',
                                  'Versioned file names (app.v42.js) make updates instant despite caching.']),
     R('Trade-offs', bullets=['Costs money per GB served: worth it for popular content, not for rarely watched files.', 'Cached copies can be stale until the TTL expires or you purge them.'])],
    [C('Why put a CDN in front of static files?', 'Files come from a server near the user (lower latency) and the origin carries far less traffic.', diagram='cdn-pull'),
     C('Pull CDN vs push CDN?', 'Pull fetches from the origin on first request and caches; push means you upload content to the CDN yourself before anyone asks.'),
     C('How do you ship a new version of a cached file immediately?', 'Change its URL (version or hash in the file name), or purge the old object from the CDN.'),
     C('When might you not serve something from a CDN?', 'Rarely requested files (cost with little benefit), personalised or private content, and anything that changes on every request.')],
    [diagram('cdn-pull', 'First request through a CDN', 'logo.png', S)],
    [('scale-from-zero', 'Static assets move to a CDN to cut latency and origin load.'),
     ('youtube', 'Popular videos stream from CDN edges; the long tail from origin servers.'),
     ('news-feed', 'Images and videos in posts are served by a CDN.')],
))

# ---------------------------------------------------------------- load balancing
S = Steps()
servers = ['web-1', 'web-2', 'web-3']
loads = {s: 0 for s in servers}
S.add('A load balancer spreads requests across identical, stateless web servers. Here: round robin.', mp('requests per server', list(loads.items())))
for i in range(6):
    s = servers[i % 3]
    loads[s] += 1
    S.add(f'Request {i + 1} → {s} (next in turn).', mp('requests per server', list(loads.items()), {s: 'active'}))
loads['web-2'] = 0
S.add('web-2 fails its health check: the balancer stops sending it traffic; the others take its share.', mp('requests per server', [('web-1', loads['web-1']), ('web-2', 'down'), ('web-3', loads['web-3'])], {'web-2': 'bad'}))
chapters.append(block(
    'load-balancing', 'Load balancing', 'Spread requests over many servers and route around failed ones.',
    [R('What it is', ['A component in front of a pool of servers that picks one server per request (or per connection).']),
     R('How it is used', bullets=['Algorithms: round robin, least connections, hashing on a key (sticky routing).', 'Health checks take failed servers out of rotation.',
                                  'Works best with stateless servers: session data lives in a shared store.']),
     R('Trade-offs', bullets=['The balancer itself must be redundant (a pair, or DNS across several).', 'Sticky sessions make scaling and failover harder.'])],
    [C('Why do web servers behind a load balancer need to be stateless?', 'Any request can land on any server, so session data must live in a shared store (cache or database), not in one server\'s memory.'),
     C('Round robin vs least connections?', 'Round robin takes turns; least connections sends work to the server with the fewest open requests, which handles uneven request costs better.', diagram='round-robin'),
     C('How does a load balancer handle a dead server?', 'Health checks fail, it stops routing to that server, and the remaining servers take its traffic.', diagram='round-robin'),
     C('When do you route by a hash of a key instead?', 'When the same key should always reach the same server, such as a cache shard or a chat server holding a user\'s connection.'),
     C('L4 vs L7 load balancing?', 'L4 routes on IP and port without reading the request: fast and works for any protocol. L7 reads the HTTP request (path, headers, cookies), so it can send /api and /static to different pools, terminate TLS and keep sticky sessions, at more cost per request.')],
    [diagram('round-robin', 'Round robin and a failed server', '3 web servers, 6 requests', S)],
    [('scale-from-zero', 'Lets you add web servers horizontally and survive one failing.'),
     ('consistent-hashing', 'Hashing a key to a server is load balancing that keeps keys where they are.'),
     ('url-shortener', 'Spreads create and redirect traffic over stateless web servers.'),
     ('chat-system', 'Routes HTTP traffic; a discovery service picks a chat server per user.'),
     ('notification-system', 'Spreads API calls over notification servers.'),
     ('youtube', 'Spreads API and upload traffic over many servers.'),
     ('google-drive', 'Spreads API and block-upload traffic.')],
))

# ---------------------------------------------------------------- message queues
S = Steps()
NODES = [node('api', 'API server', 80, 60, w=104), node('q', 'Queue', 260, 60, 'db', w=104), node('w', 'Workers', 260, 200, w=104)]
play_flow(S, NODES, [H(1, 'api', 'q'), H(2, 'api', 'api', note='reply 202 now'), H(3, 'w', 'q'), H(4, 'q', 'w', reply=True), H(5, 'w', 'w', note='do the work'), H(6, 'w', 'q')],
          None,
          'A queue lets the fast part (taking the request) and the slow part (doing the work) run separately.',
          ['The API server puts a job on the queue: "resize photo 81".', 'It answers the user straight away; the work happens later.',
           'A free worker asks the queue for the next job.', 'The queue hands over photo 81.', 'The worker resizes it.',
           'It acknowledges the job; only now is it removed from the queue. If the worker had crashed, the job would be handed out again.'])
chapters.append(block(
    'message-queues', 'Message queues', 'Hand work to background workers so spikes and slow jobs don\'t block users.',
    [R('What it is', ['A durable buffer (Kafka, RabbitMQ, SQS) between producers that create messages and consumers that process them.']),
     R('How it is used', bullets=['Decouple: producers don\'t wait for the work to finish.', 'Absorb spikes: the queue grows, workers drain it at their own pace.',
                                  'Scale workers independently; retry failed messages; park poison messages in a dead-letter queue.']),
     R('Trade-offs', bullets=['Usually at-least-once delivery: consumers must be idempotent.', 'Ordering is only guaranteed within a partition/queue, not globally.'])],
    [C('What does a queue buy you between an API and a slow job?', 'The API answers immediately, spikes are buffered, and workers scale on their own.', diagram='queue-job'),
     C('At-least-once delivery means what for consumers?', 'A message can arrive twice (for example after a crash before the ack), so processing must be idempotent: dedupe by message ID or make the effect safe to repeat.'),
     C('When is a message deleted from the queue?', 'After the consumer acknowledges it. Unacknowledged messages become visible again for another worker.', diagram='queue-job'),
     C('What is a dead-letter queue?', 'Where messages go after failing a set number of times, so one bad message doesn\'t block or loop forever.'),
     C('How do you keep messages in order without losing parallelism?', 'Order usually matters only per key (one user, one chat). Partition by that key: each partition is read in order by one consumer, while different partitions are processed in parallel.')],
    [diagram('queue-job', 'A job through a queue', 'resize photo 81', S)],
    [('scale-from-zero', 'Workers process slow jobs from a queue instead of the web tier.'),
     ('notification-system', 'One queue per channel (push, SMS, email) feeds sending workers.'),
     ('news-feed', 'Fan-out of new posts to followers\' feeds runs through a queue.'),
     ('web-crawler', 'The URL frontier is a set of queues feeding downloaders.'),
     ('youtube', 'Transcoding tasks are queued for workers.'),
     ('chat-system', 'Offline messages and push notifications go through queues.')],
))

# ---------------------------------------------------------------- replication
S = Steps()
NODES = [node('app', 'App server', 170, 40, w=104), node('lead', 'Leader', 80, 200, 'db', w=96), node('f', 'Follower', 260, 200, 'db', w=96)]
play_flow(S, NODES, [H(1, 'app', 'lead'), H(2, 'lead', 'f'), H(3, 'lead', 'app', reply=True), H(4, 'app', 'f'), H(5, 'f', 'app', reply=True)],
          None,
          'Replication keeps copies of the data on several machines. Writes go to the leader; followers copy them.',
          ['The app writes a new row to the leader.', 'The leader streams the change to the follower.', 'The leader confirms the write.',
           'A read goes to the follower, taking load off the leader.', 'The follower answers (it may lag a moment behind the leader).'])
chapters.append(block(
    'replication', 'Replication', 'Keep copies of data on several machines for availability and read scaling.',
    [R('What it is', ['Copies of the same data on multiple nodes, kept in sync by shipping changes from one to the others.']),
     R('How it is used', bullets=['Leader–follower: writes to one leader, reads spread over followers.', 'Leaderless (quorum): write to W of N replicas, read from R.',
                                  'Copies in other racks/regions survive hardware and site failures.']),
     R('Trade-offs', bullets=['Asynchronous copies lag: a read right after a write may miss it.', 'Synchronous copies are safer but slower and stall when a replica is down.',
                              'Failover needs care: promote a follower without losing or duplicating writes.'])],
    [C('Why replicate a database?', 'Survive a machine or site failing, and serve more reads by spreading them over copies.', diagram='leader-follower'),
     C('What is replication lag and when does it bite?', 'Followers apply changes slightly after the leader, so reading your own write from a follower can show old data. Read your own writes from the leader, or wait for the replica to catch up.', diagram='leader-follower'),
     C('Synchronous vs asynchronous replication?', 'Synchronous waits for replicas before confirming (no loss, slower, blocked by a slow replica); asynchronous confirms first (fast, can lose the newest writes if the leader dies).'),
     C('What happens when the leader fails?', 'A follower is promoted (manually or by election), clients are pointed to it, and the old leader rejoins as a follower.'),
     C('Why is multi-leader replication tricky?', 'Two leaders can accept conflicting writes to the same row at the same moment, so you need a resolution rule (last write wins, merging, or sending each user to one home leader). It mainly pays off across datacentres or for offline clients.')],
    [diagram('leader-follower', 'Leader–follower write and read', 'one write, one read', S)],
    [('scale-from-zero', 'A primary database with read replicas.'),
     ('key-value-store', 'Each key is stored on N nodes along the hash ring.'),
     ('google-drive', 'File blocks are stored in several places, including other regions.'),
     ('youtube', 'Videos are copied across data centers and CDN edges.'),
     ('chat-system', 'Message storage keeps several copies of each partition.')],
))

# ---------------------------------------------------------------- sharding
S = Steps()
users = [17, 42, 1001, 2024, 77, 350]
shards = {f'shard {i}': [] for i in range(4)}
S.add('Sharding splits one big table across several databases. Here: shard = user_id % 4.', mp('users per shard', [(k, '—') for k in shards]))
for u in users:
    k = f'shard {u % 4}'
    shards[k].append(u)
    S.add(f'user {u}: {u} % 4 = {u % 4} → {k}.', mp('users per shard', [(s, ', '.join(map(str, v)) or '—') for s, v in shards.items()], {k: 'active'}))
S.add('Adding a 5th shard changes % 4 to % 5, which moves most users. Consistent hashing avoids that.',
      mp('users per shard', [(s, ', '.join(map(str, v)) or '—') for s, v in shards.items()]), text('with % 5', ', '.join(f'{u}→{u % 5}' for u in users)))
chapters.append(block(
    'sharding', 'Sharding (partitioning)', 'Split data across many databases by a key so each holds a slice.',
    [R('What it is', ['Each row goes to one of several databases (shards), chosen from a sharding key such as user_id.']),
     R('How it is used', bullets=['Hash the key (mod N, or a hash ring) or split by ranges.', 'Pick a key that spreads load evenly and keeps related data together.',
                                  'Queries that include the key hit one shard; others must ask all shards.']),
     R('Trade-offs', bullets=['Hot keys (a celebrity) overload one shard.', 'Joins and transactions across shards are hard.', 'Resharding moves data: plan for it.'])],
    [C('How do you choose a sharding key?', 'One that spreads reads and writes evenly and that most queries include, so they touch a single shard (often the user or tenant ID).', diagram='mod-shards'),
     C('Why does hash % N cause pain when you add a shard?', 'Changing N changes almost every key\'s shard, so most data has to move. Consistent hashing moves only about 1/N of it.', diagram='mod-shards'),
     C('What is a hot shard and what can you do about it?', 'One shard gets far more traffic (a celebrity, a popular product). Split that key further, add a cache in front, or give it its own shard.'),
     C('What gets harder once data is sharded?', 'Cross-shard joins, transactions, unique constraints and queries without the sharding key.'),
     C('How do you add shards without downtime?', 'Use consistent hashing or many small virtual shards mapped onto machines, so adding capacity means moving a few virtual shards: copy their data in the background, then switch reads and writes over.'),
     C('Range-based vs hash-based sharding?', 'Range keeps neighbouring keys together, so range scans are cheap, but the newest or most popular range runs hot. Hash spreads load evenly, but a range query has to ask every shard.')],
    [diagram('mod-shards', 'Placing users with user_id % 4', '6 users, 4 shards', S)],
    [('scale-from-zero', 'The database is split by user ID once one machine can\'t keep up.'),
     ('consistent-hashing', 'The hash ring decides which server owns which keys.'),
     ('key-value-store', 'Keys are partitioned over nodes with consistent hashing.'),
     ('chat-system', 'Messages are stored by channel or conversation ID.'),
     ('news-feed', 'Posts and feeds are spread across shards by user.'),
     ('unique-id-generator', 'Datacenter and machine bits split the ID space so machines never collide.')],
))

# ---------------------------------------------------------------- consistency
S = Steps()
reps = ['A', 'B', 'C']
S.add('N = 3 copies. A write needs W = 2 acknowledgements; a read asks R = 2 replicas. W + R > N, so every read overlaps the latest write.',
      arr(['v1', 'v1', 'v1'], label='replicas A B C'))
S.add('Write v2: A and B acknowledge (W = 2). C is slow and still has v1.', arr(['v2', 'v2', 'v1'], {0: 'good', 1: 'good', 2: 'bad'}, label='replicas A B C'))
S.add('Read with R = 2 from B and C: answers v2 and v1. The newer version wins, so the read returns v2.', arr(['v2', 'v2', 'v1'], {1: 'active', 2: 'active'}, label='replicas A B C'), text('read result', 'v2 (newest of v2, v1)'))
S.add('With W = 1 and R = 1 (W + R ≤ N) the read could hit C alone and return v1: faster, but only eventually consistent.', arr(['v2', 'v2', 'v1'], {2: 'bad'}, label='replicas A B C'))
chapters.append(block(
    'consistency', 'Consistency and quorums', 'How up to date reads are when data lives on several machines, and what it costs.',
    [R('What it is', ['When copies can disagree, a consistency model says what a read may return: strong (always the latest) or eventual (catches up later).']),
     R('Key ideas', bullets=['CAP: during a network partition you choose consistency or availability.', 'Quorums: with N copies, W + R > N makes reads overlap the latest write.',
                             'Conflicts from concurrent writes are resolved by last-write-wins or detected with version vectors.']),
     R('Trade-offs', bullets=['Stronger consistency means more coordination: higher latency, less availability.', 'Eventual consistency is fast and available but can show stale or conflicting data.'])],
    [C('State CAP in one sentence.', 'When the network splits, a distributed store must either refuse some requests (stay consistent) or answer them with possibly stale data (stay available).'),
     C('Why does W + R > N give strong-ish reads?', 'Any R replicas you read overlap at least one of the W that took the latest write, so the newest version is always among the answers.', diagram='quorum'),
     C('Which settings favour fast writes, and which fast reads?', 'W = 1, R = N for fast writes; W = N, R = 1 for fast reads. W = R = majority balances both.', diagram='quorum'),
     C('How are conflicting concurrent writes handled?', 'Last write wins (simple, can drop data) or version vectors that detect the conflict so the client or app merges.'),
     C('What does PACELC add to CAP?', 'Even when the network is healthy there is a trade-off: wait for replicas to agree (consistent, slower) or answer from the nearest copy (faster, possibly stale).'),
     C('What do read-your-writes and monotonic reads promise?', 'Read-your-writes: after you change something, you always see your change. Monotonic reads: data never appears to go back in time between your reads. Pinning a user to one replica, or reading from the leader for a short while after a write, gives both.')],
    [diagram('quorum', 'Quorum read and write', 'N = 3, W = 2, R = 2', S)],
    [('key-value-store', 'Tunable N, W, R; vector clocks for conflicts; gossip and repair.'),
     ('google-drive', 'Edits from two devices can conflict; the second one becomes a conflict copy.'),
     ('chat-system', 'Messages must appear in the same order for everyone in a channel.'),
     ('news-feed', 'Feeds are eventually consistent: a new post may take a moment to show.')],
))

# ---------------------------------------------------------------- rate limiting
S = Steps()
tokens = 4
S.add('Token bucket: capacity 4, refill 1 token per second. Each request takes a token; no token means HTTP 429.', arr(['●'] * tokens + ['○'] * (4 - tokens), label='bucket'), tokens=tokens)
for t, reqs in [(0, 3), (0, 2), (1, 1), (2, 0)]:
    if t and t > 0 and reqs == 0:
        tokens = min(4, tokens + 1)
        S.add(f'Second {t}: no requests, one token refilled.', arr(['●'] * tokens + ['○'] * (4 - tokens), label='bucket'), tokens=tokens)
        continue
    ok = min(tokens, reqs)
    tokens -= ok
    msg = f'{reqs} request{"s" if reqs != 1 else ""}: {ok} allowed' + (f', {reqs - ok} rejected (429)' if reqs > ok else '') + '.'
    S.add(msg, arr(['●'] * tokens + ['○'] * (4 - tokens), {i: 'bad' for i in range(tokens, 4)} if reqs > ok else None, label='bucket'), tokens=tokens)
    if t == 0 and reqs == 2:
        tokens = min(4, tokens + 1)
        S.add('Second 1: one token refilled.', arr(['●'] * tokens + ['○'] * (4 - tokens), label='bucket'), tokens=tokens)
chapters.append(block(
    'rate-limiting', 'Rate limiting', 'Cap how often a client can do something, to protect services and share capacity fairly.',
    [R('What it is', ['A check before the real work: has this client (user, IP, API key) used up its allowance for the current window?']),
     R('Algorithms', bullets=['Token bucket: allows bursts up to the bucket size, steady refill.', 'Fixed window counter: simple, but double bursts at window edges.',
                              'Sliding window log or counter: smoother, costs more memory or approximates.']),
     R('Trade-offs', bullets=['Counters must be shared across servers (an in-memory store with atomic increments).', 'Fail open (allow) or fail closed (reject) when the limiter itself is down.'])],
    [C('How does a token bucket allow bursts but cap the average?', 'The bucket holds up to its capacity, so a burst can spend saved tokens; refill speed sets the long-run rate.', diagram='token-bucket'),
     C('What is wrong with a fixed window counter?', 'A client can send the full limit at the end of one window and again at the start of the next: twice the rate across the boundary.'),
     C('Where does the limiter keep its counters in a multi-server setup?', 'In a shared in-memory store with atomic increment and expiry (for example Redis INCR + EXPIRE or a script), so every server sees the same count.'),
     C('What should a client see when it is limited?', 'HTTP 429 Too Many Requests, ideally with headers saying the limit, what remains and when to retry.')],
    [diagram('token-bucket', 'Token bucket', 'capacity 4, refill 1/s', S)],
    [('rate-limiter', 'The whole chapter: algorithms, where to run it, shared counters.'),
     ('notification-system', 'Limits how many notifications one user receives.'),
     ('web-crawler', 'Politeness: a cap on requests per host.'),
     ('url-shortener', 'Stops one client creating links in bulk.')],
))

# ---------------------------------------------------------------- unique IDs
S = Steps()
parts = [('timestamp', '41 bits'), ('datacenter', '5 bits'), ('machine', '5 bits'), ('sequence', '12 bits')]
S.add('A time-ordered ID packs where and when it was made into one 64-bit number, generated locally on each machine.', mp('one ID', parts))
S.add('Timestamp first, so IDs sort by creation time.', mp('one ID', parts, {'timestamp': 'active'}))
S.add('Datacenter and machine bits mean two machines can never produce the same ID.', mp('one ID', parts, {'datacenter': 'active', 'machine': 'active'}))
S.add('The sequence counts IDs made in the same millisecond on this machine: 4,096 per ms.', mp('one ID', parts, {'sequence': 'active'}))
chapters.append(block(
    'unique-ids', 'Unique IDs', 'Generate IDs across many machines without a central counter.',
    [R('Options', bullets=['Database auto-increment: simple, but one database and not shared across shards.', 'UUID: generated anywhere, but 128 bits; the usual v4 is random, not time-ordered (v7 adds a timestamp prefix, still 128 bits).',
                           'Ticket server: a central counter, a bottleneck and single point of failure.', 'Time-ordered (Snowflake-style): timestamp + machine + sequence, 64 bits, local.']),
     R('Trade-offs', bullets=['Time-ordered IDs depend on reasonably synced clocks.', 'Sequential IDs are guessable: don\'t use them alone where secrecy matters.'])],
    [C('Why not use UUIDs everywhere?', 'They are 128 bits, not numeric-friendly in some systems, and the usual v4 is random, so it doesn\'t sort by time and scatters index writes. UUIDv7 puts a timestamp first, which fixes the ordering but not the size.'),
     C('What does each part of a Snowflake-style ID guarantee?', 'Timestamp: ordering by time; datacenter + machine: no collisions between machines; sequence: many IDs per millisecond on one machine.', diagram='id-layout'),
     C('Why are time-sortable IDs handy?', 'Sorting by ID equals sorting by time (feeds, messages), and new rows append to the end of the index.'),
     C('What can a clock problem do to time-based IDs?', 'A clock moving backwards could repeat timestamps and create duplicates; generators refuse to issue IDs until time passes the last one.')],
    [diagram('id-layout', 'Inside a time-ordered ID', '64 bits', S)],
    [('unique-id-generator', 'The whole chapter: options compared, Snowflake in detail.'),
     ('url-shortener', 'A unique numeric ID is encoded in base62 to make the short code.'),
     ('chat-system', 'Message IDs that sort by time keep conversation order.'),
     ('news-feed', 'Post IDs sort by time, so feeds can be merged and paged by ID.')],
))

# ---------------------------------------------------------------- blob storage
S = Steps()
NODES = [node('c', 'Client', 70, 60, 'client', w=96), node('api', 'API server', 250, 60, w=104), node('blob', 'Blob store', 70, 200, 'db', w=104), node('meta', 'Metadata DB', 250, 200, 'db', w=112)]
play_flow(S, NODES, [H(1, 'c', 'api'), H(2, 'api', 'c', reply=True), H(3, 'c', 'blob'), H(4, 'api', 'meta')],
          None,
          'Big files go straight to an object store; the database only keeps small metadata.',
          ['The client asks the API to upload a 300 MB video.', 'The API returns a short-lived signed upload URL.',
           'The client uploads the bytes directly to the blob store, never through the API servers.', 'The API records the file\'s metadata (owner, size, location, status).'])
chapters.append(block(
    'blob-storage', 'Blob (object) storage', 'Store large files cheaply and durably, separate from the database.',
    [R('What it is', ['A store for big immutable objects (S3, GCS) addressed by key, with high durability through replication across machines and sites.']),
     R('How it is used', bullets=['Keep only metadata in the database; the bytes live in the blob store.', 'Upload and download directly with signed URLs, so API servers don\'t carry the bytes.',
                                  'Split huge files into chunks for resumable uploads and delta sync.']),
     R('Trade-offs', bullets=['Higher latency than a database row; put a CDN in front for popular files.', 'Objects are usually replaced whole, not edited in place.'])],
    [C('Why not store large files in the database?', 'It bloats the database, slows backups and replication, and costs far more per GB than object storage.'),
     C('Why use signed URLs for uploads?', 'The client sends bytes straight to the blob store, so API servers stay small and fast, while the signature limits who can upload what and for how long.', diagram='direct-upload'),
     C('How do you make huge uploads resumable?', 'Split the file into chunks, upload each separately and retry only failed chunks; the server assembles or tracks them.'),
     C('What goes in the metadata database for a file?', 'Owner, name, size, content hash, blob location, status (uploading, ready) and timestamps.', diagram='direct-upload')],
    [diagram('direct-upload', 'Direct upload with a signed URL', '300 MB video', S)],
    [('youtube', 'Raw uploads and every transcoded version live in blob storage.'),
     ('google-drive', 'Files are split into blocks stored in a blob store.'),
     ('web-crawler', 'Downloaded page content is kept in bulk storage.'),
     ('news-feed', 'Images and videos attached to posts.')],
))

# ---------------------------------------------------------------- indexes
S = Steps()
docs = {1: 'fast cars', 2: 'fast trains', 3: 'red cars'}
index = {}
S.add('An inverted index maps each word to the documents containing it, so a search reads one list instead of scanning everything.', mp('documents', list(docs.items())))
for d, t in docs.items():
    for w in t.split():
        index.setdefault(w, []).append(d)
    S.add(f'Index document {d} ("{t}").', mp('word → documents', [(w, ', '.join(map(str, v))) for w, v in sorted(index.items())], {w: 'active' for w in t.split()}))
S.add('Query "fast cars": intersect the lists for fast {1, 2} and cars {1, 3} → document 1.', mp('word → documents', [(w, ', '.join(map(str, v))) for w, v in sorted(index.items())], {'fast': 'active', 'cars': 'active'}), text('result', 'document 1'))
chapters.append(block(
    'indexes', 'Indexes and fast lookups', 'Structures that answer "where is it?" without scanning: inverted indexes, tries, Bloom filters.',
    [R('What it is', ['Extra data kept alongside the main data so lookups are fast: a database index, an inverted index for search, a trie for prefixes, a Bloom filter for "seen before?".']),
     R('How it is used', bullets=['Inverted index: word → documents, for full-text search.', 'Trie: prefix → completions, for autocomplete.',
                                  'Bloom filter: a small bit array that says "definitely not seen" or "probably seen".']),
     R('Trade-offs', bullets=['Every index costs memory and slows writes, since it must be updated too.', 'Bloom filters give false positives (never false negatives).'])],
    [C('What is an inverted index?', 'A map from each word to the list of documents containing it, so a search reads a few lists and intersects them.', diagram='inverted-index'),
     C('Why does a trie suit autocomplete?', 'All words sharing a prefix sit under one node, so you walk the prefix once and read cached top completions stored there.'),
     C('What does a Bloom filter answer, and what can go wrong?', 'Whether an item is definitely new or probably seen before, in very little memory. It can say "seen" for something new (a false positive), never the reverse.'),
     C('What is the cost of adding an index?', 'More storage, and every write must also update the index, so writes get slower.')],
    [diagram('inverted-index', 'Building an inverted index', '3 short documents', S)],
    [('search-autocomplete', 'A trie with top completions cached at each node.'),
     ('web-crawler', 'A seen-URL set and content fingerprints (Bloom filters, hashes) skip duplicates.'),
     ('key-value-store', 'Bloom filters skip disk files that can\'t contain a key.')],
))

# ---------------------------------------------------------------- real-time connections
S = Steps()
NODES = [node('c', 'Client', 80, 60, 'client', w=96), node('s', 'Server', 80, 200, w=104)]
play_flow(S, NODES, [H(1, 'c', 's'), H(2, 's', 's', note='hold until news'), H(3, 's', 'c', reply=True), H(4, 'c', 's')],
          None,
          'Long polling: the client asks, and the server holds the request open until it has something new.',
          ['The client asks "anything new?".', 'Nothing yet: the server keeps the request open (up to a timeout).', 'A message arrives: the server answers at once.',
           'The client immediately asks again. A WebSocket replaces this loop with one open two-way connection the server can push on.'])
chapters.append(block(
    'realtime', 'Real-time connections', 'Get updates to clients quickly: polling, long polling, WebSockets.',
    [R('Options', bullets=['Polling: ask every few seconds; simple, wasteful, adds delay.', 'Long polling: the server holds the request until there\'s news, then the client asks again.',
                           'WebSocket: one persistent two-way connection; the server pushes instantly.']),
     R('Trade-offs', bullets=['Persistent connections are stateful: each user is tied to one server, so you need discovery and reconnection logic.',
                              'Millions of open connections need servers tuned for many idle sockets.'])],
    [C('Polling vs long polling vs WebSocket?', 'Polling asks on a timer; long polling holds each request until there\'s news; a WebSocket keeps one two-way connection open so the server can push at any time.', diagram='long-poll'),
     C('Why is a WebSocket server harder to scale than a stateless web server?', 'Each connection lives on one server, so routing, failover and deploys must handle reconnecting users and finding which server holds whom.'),
     C('When is long polling good enough?', 'When updates are infrequent and you want plain HTTP (proxies, firewalls), such as change notifications for file sync.', diagram='long-poll'),
     C('How do you know a user is online over a persistent connection?', 'Heartbeats: the client pings every few seconds; if none arrive for a while, mark the user offline.')],
    [diagram('long-poll', 'Long polling', 'one update', S)],
    [('chat-system', 'WebSocket connections carry messages both ways; heartbeats track presence.'),
     ('google-drive', 'Long polling tells clients that files changed.'),
     ('notification-system', 'Mobile push relies on the platform\'s persistent connection (APNs, FCM).')],
))

import blocks_sdm
blocks_sdm.add_all(block, R, C, chapters)
import blocks_v2
blocks_v2.add_all(block, R, C, chapters)

ids = {b['slug'] for b in BLOCKS}
book = {c['slug'] for c in CATALOG if c['kind'] != 'block'}
for ch in chapters:
    for u in ch['usedIn']:
        assert u['chapter'] in book, u
write_catalog()
for ch in chapters:
    save_chapter(ch)
print(f'{len(chapters)} building blocks')
