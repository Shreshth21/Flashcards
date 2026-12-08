"""Chapter 11: Design a News Feed System (design chapter)."""
from sdlib import Steps, H, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
DAU = 80_000_000
POSTS_PER_DAY = 0.3
FEED_LOADS = 12
FRIENDS = 300
FEED_LEN = 500
posts_s = DAU * POSTS_PER_DAY / 86_400
reads_s = DAU * FEED_LOADS / 86_400
fanout_s = posts_s * FRIENDS
cache_gb = DAU * FEED_LEN * 8 / 1e9

L, R = 70, 262

# ---------------------------------------------------------------- diagram 1: publishing a post (fan-out on write)
N1 = [node('client', 'Ana\'s phone', L, 40, 'client'), node('web', 'Web servers', L, 140), node('post', 'Post DB + cache', R, 140, 'db', w=120),
      node('fanout', 'Fan-out service', L, 250, w=120), node('graph', 'Friends graph', R, 250, 'db', w=120),
      node('queue', 'Queue', L, 360, 'cache'), node('workers', 'Fan-out workers', R, 360, w=120), node('feed', 'Feed cache', R, 470, 'cache')]
S1 = Steps()
play_flow(S1, N1, [
    H(1, 'client', 'web'), H(2, 'web', 'post'), H(3, 'web', 'fanout'), H(4, 'fanout', 'graph'), H(5, 'graph', 'fanout', reply=True),
    H(6, 'fanout', 'queue'), H(7, 'queue', 'workers'), H(8, 'workers', 'feed'), H(9, 'web', 'client', reply=True),
], 'publish a post',
    'Ana posts a photo. With fan-out on write, the post id is pushed into each friend\'s precomputed feed straight away.',
    ['POST /v1/me/feed {content} reaches a web server (after auth and rate limiting).',
     'The post is saved in the post database and cache.',
     'The web server hands the post id to the fan-out service.',
     'Fan-out asks the graph database for Ana\'s friends.',
     f'It gets back her {FRIENDS} friend ids (dropping muted friends per their settings).',
     'It puts (post id, friend ids) on a message queue.',
     'Workers pick up the job.',
     f'Each worker prepends the post id to each friend\'s feed list in the feed cache: {FRIENDS} small writes.',
     'Ana gets a success response without waiting for the fan-out to finish.'])
d_pub = diagram('publish', 'Publishing a post', 'fan-out on write', S1)

# ---------------------------------------------------------------- diagram 2: write vs read fan-out, and the celebrity problem
S2 = Steps()
feeds = {'ben': ['p7', 'p3'], 'cai': ['p5'], 'dev': ['p4', 'p1']}
show = lambda m=None: mp('feed cache (newest first)', [(k, ', '.join(v)) for k, v in feeds.items()], m)
S2.add('Fan-out on write: friends\' feeds are built at post time. Ben, Cai and Dev already have cached feeds.', show())
for f in feeds: feeds[f].insert(0, 'p9')
S2.add('Ana posts p9. It is pushed into all three feeds now, so reading a feed later is one fast cache read.', show({k: 'active' for k in feeds}))
S2.add('The catch: a celebrity with 10 million followers means 10 million writes per post (a hotkey storm), and much of that work is for users who never log in.',
       text('celebrity post', '1 post × 10,000,000 followers = 10M feed writes'))
S2.add('Fan-out on read: do nothing at post time; when a user opens the feed, pull recent posts from everyone they follow. Cheap writes, slow reads.',
       text('read time', 'feed = merge(recent posts of each followed account)'))
S2.add('Hybrid (the usual answer): push for normal accounts, pull for celebrities at read time, then merge the two lists.',
       mp('Ben opens the feed', [('pushed (cache)', 'p9, p7, p3'), ('pulled (celebrities)', 'c2, c1'), ('merged', 'p9, c2, p7, c1, p3')], {'merged': 'good'}))
d_fan = diagram('fanout', 'Fan-out on write vs read', 'Ana posts p9', S2)

# ---------------------------------------------------------------- diagram 3: reading the feed
N3 = [node('client', 'Ben\'s phone', L, 40, 'client'), node('web', 'Web servers', L, 140), node('feed', 'Feed service', L, 250),
      node('fcache', 'Feed cache', R, 250, 'cache'), node('content', 'Post + user cache', L, 360, 'cache', w=124)]
S3 = Steps()
play_flow(S3, N3, [
    H(1, 'client', 'web'), H(2, 'web', 'feed'), H(3, 'feed', 'fcache'), H(4, 'fcache', 'feed', reply=True), H(5, 'feed', 'content'),
    H(6, 'content', 'feed', reply=True), H(7, 'feed', 'web', reply=True), H(8, 'web', 'client', reply=True),
], 'read the feed',
    'Ben opens the app. The feed cache only stores post ids; the full posts and author details are filled in at read time.',
    ['GET /v1/me/feed reaches a web server.', 'It asks the feed service for Ben\'s feed.', 'The feed service reads Ben\'s list from the feed cache.',
     'It gets the newest post ids: p9, p7, p3, …', 'It fetches the posts and their authors (names, avatars) from the post and user caches.',
     'Posts, authors, like counts come back.', 'The feed service returns the assembled feed (as JSON).', 'Ben\'s phone renders the feed. Media loads from the CDN.'])
d_read = diagram('read', 'Reading the feed', 'GET /v1/me/feed', S3)

chapter = {
    'slug': 'news-feed', 'title': 'Design a News Feed System', 'kind': 'design',
    'blurb': 'Publish posts and build each user\'s feed fast: fan-out on write vs read, caches of ids, and the celebrity problem.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['Users publish posts; each user sees a feed of their friends\' posts, newest first. Two flows: feed publishing and feed building.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DAU // 1_000_000}M daily users; {POSTS_PER_DAY} posts and {FEED_LOADS} feed loads each per day.',
                     f'≈ {posts_s:,.0f} posts/s and ≈ {reads_s:,.0f} feed reads/s; with ~{FRIENDS} friends, fan-out ≈ {fanout_s:,.0f} feed writes/s.',
                     f'Caching {FEED_LEN} post ids (8 bytes) per user ≈ {cache_gb:,.0f} GB of feed cache.']},
        {'heading': 'The core design',
         'bullets': ['Publish: save the post → fan-out service gets friend ids from a graph DB → queue → workers push the post id into each friend\'s feed cache.',
                     'Read: feed service reads ids from the feed cache, hydrates posts and users from their caches.']},
        {'heading': 'Key decision', 'bullets': ['Fan-out on write: fast reads, wasted work for inactive users, painful for celebrities.', 'Fan-out on read: cheap writes, slow reads.', 'Hybrid: push for most accounts, pull celebrities\' posts at read time.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'What are the two main flows in a news feed system?',
         'a': 'Feed publishing (a user posts; the post is stored and spread to friends\' feeds) and news feed building (a user opens the feed; posts are gathered newest first).', 'diagram': 'publish'},
        {'id': 'c02', 'q': 'Fan-out on write: how does it work, and what are its pros and cons?',
         'a': 'At post time, push the post id into every friend\'s cached feed. Pros: feeds are precomputed, so reads are fast. Cons: celebrities with millions of followers cause huge write bursts, and inactive users\' feeds waste work.', 'diagram': 'fanout'},
        {'id': 'c03', 'q': 'Fan-out on read: how does it work, and what are its pros and cons?',
         'a': 'Nothing happens at post time; when a feed is opened, recent posts from everyone followed are pulled and merged. Pros: no wasted work, no celebrity storms. Cons: reads are slow.', 'diagram': 'fanout'},
        {'id': 'c04', 'q': 'What is the hybrid approach?',
         'a': 'Push posts of normal accounts on write; for celebrities (and very active accounts), pull their recent posts at read time and merge them into the feed.', 'diagram': 'fanout'},
        {'id': 'c05', 'q': 'Why store only post ids in the feed cache?',
         'a': 'Ids are tiny, so millions of feeds fit in memory. Full posts and author data live in their own caches and are filled in at read time, so edits show up everywhere.', 'diagram': 'read'},
        {'id': 'c06', 'q': 'Where do the friend lists come from, and why a queue in the fan-out?',
         'a': 'A graph database (or follow table) stores relationships. The queue lets fan-out workers process the many feed writes asynchronously, so the poster does not wait.', 'diagram': 'publish'},
        {'id': 'c07', 'q': 'Which caches does a feed system use?',
         'a': 'News feed (post ids per user), content (posts, hot posts separately), social graph (followers/following), action (likes, replies), counters (like and follower counts).'},
        {'id': 'c08', 'q': 'How do you keep the feed cache from growing forever?',
         'a': 'Keep only the latest few hundred ids per user; older items come from the database on the rare deep scroll.'},
        {'id': 'c09', 'q': 'What is the read path for a feed?',
         'a': 'Web server → feed service → feed cache for ids → post and user caches to hydrate → return JSON; media is served by a CDN.', 'diagram': 'read'},
        {'id': 'c10', 'q': 'What protects the publish API?',
         'a': 'Authentication (only the user can post as themselves) and rate limiting (to stop spam and floods).'},
    ],
    'design': {
        'prompt': 'Design a news feed like Facebook\'s or LinkedIn\'s.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'Which features, how many users?',
             'bullets': ['Publish posts (text, images, video); see friends\' posts, newest first; mobile and web.', f'Up to ~{FRIENDS * 15:,} friends; {DAU // 1_000_000}M DAU.',
                         f'≈ {posts_s:,.0f} posts/s, ≈ {reads_s:,.0f} feed reads/s, ≈ {fanout_s:,.0f} feed writes/s with fan-out on write.']},
            {'title': 'API and data model', 'prompt': 'Endpoints and storage.',
             'bullets': ['POST /v1/me/feed {content, auth_token}; GET /v1/me/feed?cursor=…', 'posts (id, author, content, created_at); follows (follower, followee) in a graph DB.',
                         f'feed cache: user_id → list of latest {FEED_LEN} post ids.']},
            {'title': 'High-level design', 'prompt': 'Both flows.',
             'bullets': ['Publish: web → post service (DB + cache) → fan-out service → graph DB → queue → workers → feed cache.', 'Read: web → feed service → feed cache → post/user caches.'], 'diagram': 'publish'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where does it break?',
             'bullets': ['Hybrid fan-out for celebrities.', 'Cache tiers (feed, content, graph, action, counters).', 'Scale: stateless web tier, sharded databases, read replicas, queues to absorb bursts.',
                         'Ranking beyond newest first (later): score posts at read time.'], 'diagram': 'fanout'},
        ],
    },
    'diagrams': [d_pub, d_fan, d_read],
}

write_catalog()
save_chapter(chapter)
