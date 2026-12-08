"""Chapter 4: Design a Rate Limiter (design chapter)."""
from sdlib import Steps, H, arr, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
CLIENTS = 40_000_000       # distinct API keys / users seen per day
PEAK_RPS = 500_000         # requests per second at peak across all APIs
KEY_BYTES = 120            # counter key + value + overhead in Redis
mem_gb = CLIENTS * KEY_BYTES / 1e9
redis_ops = PEAK_RPS * 2   # read + increment per request

# ---------------------------------------------------------------- flows
NODES = [node('client', 'Client', 70, 40, 'client'), node('rl', 'Rate limiter', 70, 150),
         node('redis', 'Redis counters', 250, 150, 'cache', w=124), node('api', 'API servers', 70, 270)]
S1 = Steps()
play_flow(S1, NODES, [
    H(1, 'client', 'rl'), H(2, 'rl', 'redis'), H(3, 'redis', 'redis', note='count 7 of 10'), H(4, 'redis', 'rl', reply=True),
    H(5, 'rl', 'api'), H(6, 'api', 'rl', reply=True), H(7, 'rl', 'client', reply=True),
], 'request under the limit',
    'The rate limiter sits in front of the API (often inside the API gateway). Counters live in a shared Redis so every limiter instance sees the same numbers.',
    ['The client calls POST /v1/messages with its API key.',
     'The limiter finds the rule for this key and endpoint (10 per minute) and asks Redis to increment the key\'s counter for the current window.',
     'Redis increments atomically: this is request 7 of 10 in the window.',
     'Redis returns the new count.',
     'Under the limit, so the request goes on to the API servers.',
     'The API answers normally.',
     'The limiter adds headers (X-Ratelimit-Remaining: 3) and passes the response back.'])
d_ok = diagram('allowed', 'A request under the limit', '10 requests per minute, request 7', S1)

S2 = Steps()
play_flow(S2, NODES, [
    H(1, 'client', 'rl'), H(2, 'rl', 'redis'), H(3, 'redis', 'redis', note='count 11 of 10'), H(4, 'redis', 'rl', reply=True),
    H(5, 'rl', 'client', reply=True),
], 'request over the limit',
    'Same client, same minute, after 10 requests have already gone through.',
    ['The 11th request of the minute arrives.',
     'The limiter increments the counter again.',
     'The count is now 11: over the limit of 10.',
     'Redis returns 11.',
     'The limiter answers 429 Too Many Requests with Retry-After. The API servers never see the request (it can also be queued instead of dropped).'],
    marks={'api': 'muted'})
d_block = diagram('blocked', 'A request over the limit', '10 requests per minute, request 11', S2)

# ---------------------------------------------------------------- token bucket simulation
CAP, RATE = 4, 2.0            # 4 tokens max, refill 2 tokens per second
times = [0.0, 0.1, 0.2, 0.3, 0.4, 0.6, 1.0, 1.1, 1.2]
S3 = Steps()
tokens, last = float(CAP), 0.0
bucket = lambda t: arr(['●' if i < int(t + 1e-9) else '○' for i in range(CAP)], {i: 'good' for i in range(int(t + 1e-9))}, label='bucket', indices=False)
S3.add(f'Token bucket: holds up to {CAP} tokens and refills {RATE:g} per second. Each request takes one token; no token, no entry. It starts full.',
       bucket(tokens), tokens=CAP)
for t in times:
    tokens = min(CAP, tokens + (t - last) * RATE)
    last = t
    if tokens >= 1:
        tokens -= 1
        S3.add(f't = {t:.1f}s: a token is available, the request passes. {int(tokens + 1e-9)} left.', bucket(tokens), time=f'{t:.1f}s', result='allowed')
    else:
        S3.add(f't = {t:.1f}s: the bucket is empty, the request is rejected (429).', bucket(tokens), time=f'{t:.1f}s', result='rejected')
S3.add('The full bucket let a burst of 4 through at once; after that, traffic is held to the refill rate. Two settings to tune: bucket size and refill rate.',
       bucket(tokens))
d_bucket = diagram('token-bucket', 'Token bucket', f'{CAP} tokens, refill {RATE:g}/s', S3)

# ---------------------------------------------------------------- fixed window edge burst vs sliding window counter
LIMIT = 10
S4 = Steps()
S4.add(f'Fixed window: count requests per calendar minute, limit {LIMIT}. Simple, one counter per key.',
       mp('counts', [('12:00 – 12:01', 0), ('12:01 – 12:02', 0)]))
S4.add(f'{LIMIT} requests arrive at 12:00:58. All allowed: the 12:00 minute is now full.',
       mp('counts', [('12:00 – 12:01', LIMIT), ('12:01 – 12:02', 0)], {'12:00 – 12:01': 'active'}))
S4.add(f'At 12:01:00 the counter resets, and another {LIMIT} arrive. All allowed again.',
       mp('counts', [('12:00 – 12:01', LIMIT), ('12:01 – 12:02', LIMIT)], {'12:01 – 12:02': 'active'}))
S4.add(f'That is {2 * LIMIT} requests in about 2 seconds, double the intended rate. Bursts at window edges are the flaw.',
       mp('counts', [('12:00 – 12:01', LIMIT), ('12:01 – 12:02', LIMIT)], {'12:00 – 12:01': 'bad', '12:01 – 12:02': 'bad'}))
prev, cur, pos = 8, 4, 0.4
est = cur + prev * (1 - pos)
S4.add(f'Sliding window counter fixes it cheaply: estimate = current + previous × the share of the previous window still inside the last minute.',
       text('formula', 'current + previous × (1 − position in window)'))
S4.add(f'Example: previous minute had {prev}, this minute has {cur} so far, and we are {pos:.0%} into it: {cur} + {prev} × {1 - pos:.1f} = {est:.1f} < {LIMIT}, so allow.',
       mp('counts', [('previous minute', prev), ('current minute', cur), ('estimate', f'{est:.1f}')], {'estimate': 'good'}), estimate=f'{est:.1f}')
d_window = diagram('windows', 'Fixed vs sliding window', f'limit {LIMIT} per minute', S4)

chapter = {
    'slug': 'rate-limiter', 'title': 'Design a Rate Limiter', 'kind': 'design',
    'blurb': 'Cap how many requests a client can make in a time window, across many servers, with almost no added latency.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['Limit requests per client (user, API key or IP) per time window, to stop abuse, protect downstream services and control cost. Rejected requests get HTTP 429.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{PEAK_RPS:,} requests/s at peak → about {redis_ops:,} counter operations/s.',
                     f'{CLIENTS // 1_000_000}M active keys × ~{KEY_BYTES} bytes ≈ {mem_gb:.0f} GB of counters: fits in memory on a small Redis cluster.']},
        {'heading': 'The core design',
         'bullets': ['A limiter in front of the API servers (middleware or the API gateway).',
                     'Rules (limits per endpoint and client type) are loaded from config and cached in each limiter.',
                     'Counters live in a shared in-memory store (Redis) with expiring keys, updated atomically.']},
        {'heading': 'Algorithms',
         'bullets': ['Token bucket: allows bursts up to the bucket size, then the refill rate. The common default.',
                     'Leaking bucket: a queue drained at a fixed rate, so output is smooth.',
                     'Fixed window counter: simplest, but bursts at window edges.',
                     'Sliding window log: exact, but stores a timestamp per request.',
                     'Sliding window counter: a cheap approximation of the log.']},
        {'heading': 'Hard parts', 'bullets': ['Races between check and increment: use atomic operations or Lua scripts.', 'Many limiter instances: one shared store, or sync between data centres.', 'Fail open or closed when the store is down.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Where can a rate limiter live, and which is usually best?',
         'a': 'In the client (easy to bypass), in each server, or as middleware/API gateway in front of the servers. Server-side middleware or the gateway is usual: you control it and it protects everything behind it.', 'diagram': 'allowed'},
        {'id': 'c02', 'q': 'How does the token bucket algorithm work?',
         'a': 'A bucket holds up to N tokens and refills at R tokens per second. Each request takes a token; with none left, it is rejected.',
         'bullets': ['Allows short bursts (up to N), then limits to R.', 'Two parameters; tuning them well takes care.'], 'diagram': 'token-bucket'},
        {'id': 'c03', 'q': 'How does a leaking bucket differ from a token bucket?',
         'a': 'Requests join a fixed-size queue that is processed at a constant rate; when the queue is full, new requests are dropped. Output is smooth, but bursts fill the queue with old requests.'},
        {'id': 'c04', 'q': 'What is wrong with a fixed window counter?',
         'a': 'Traffic just before and just after a window boundary both count against separate windows, so up to twice the limit can pass in a short span.', 'diagram': 'windows'},
        {'id': 'c05', 'q': 'Sliding window log vs sliding window counter?',
         'a': 'The log keeps every request timestamp and counts those in the last window: exact, but memory-hungry. The counter blends the current and previous window counts by overlap: approximate, but needs just two numbers.', 'diagram': 'windows'},
        {'id': 'c06', 'q': 'Why store counters in Redis rather than a database or local memory?',
         'a': 'It is in-memory and fast, supports atomic INCR and key expiry, and is shared by every limiter instance. Local memory gives each server its own count; a database is too slow for every request.', 'diagram': 'allowed'},
        {'id': 'c07', 'q': 'What race condition can break a distributed rate limiter, and how do you fix it?',
         'a': 'Two requests read the same counter, both see "under the limit", and both increment, so the limit is exceeded. Make check-and-increment atomic: a Lua script in Redis, or atomic sorted-set operations.'},
        {'id': 'c08', 'q': 'What should a rejected client receive?',
         'a': 'HTTP 429 Too Many Requests, plus headers such as remaining quota, the limit, and Retry-After so well-behaved clients back off.', 'diagram': 'blocked'},
        {'id': 'c09', 'q': 'Hard vs soft rate limiting?',
         'a': 'Hard: never exceed the limit. Soft: allow a short overshoot. Soft limits are friendlier to bursts and easier to implement across many nodes.'},
        {'id': 'c10', 'q': 'What should happen if the counter store goes down?',
         'a': 'Decide up front: fail open (let traffic through, risking overload) or fail closed (reject, risking an outage). Many systems fail open and fall back to coarse local limits.'},
    ],
    'design': {
        'prompt': 'Design a server-side rate limiter for a public API.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What must it do, and how much traffic?',
             'bullets': ['Limit by user, API key or IP, with different rules per endpoint.', 'Works across many servers and data centres; adds very little latency.', 'Tell clients clearly when they are throttled; keep working if the limiter itself has trouble.',
                         f'{PEAK_RPS:,} req/s peak → ~{redis_ops:,} counter ops/s; {CLIENTS // 1_000_000}M keys ≈ {mem_gb:.0f} GB in memory.']},
            {'title': 'API and data model', 'prompt': 'What does it store, and what do clients see?',
             'bullets': ['Rules in config: domain, key (user/IP/API key), limit, window (e.g. messages: 10 per minute).', 'Counter key: rate:{client}:{endpoint}:{window start} → count, with TTL = window.',
                         'Responses: 429 with X-Ratelimit-Limit, -Remaining, Retry-After.']},
            {'title': 'High-level design', 'prompt': 'Where does it sit, and what happens per request?',
             'bullets': ['Clients → rate-limiter middleware (or API gateway) → API servers.', 'Rules loaded from a config store into each limiter\'s memory.', 'Per request: atomic increment in Redis → allow, or 429 / queue.'],
             'diagram': 'allowed'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Which algorithm, and how does it hold up at scale?',
             'bullets': ['Algorithm: token bucket for burst-friendly limits; sliding window counter for smooth, cheap accuracy.', 'Races: Lua scripts or atomic ops make check-and-increment one step.',
                         'Multi-DC: route clients to the nearest limiter, sync counters asynchronously (eventual consistency).', 'Failure: fail open with local fallback limits; monitor rejection rates to tune rules.'],
             'diagram': 'token-bucket'},
        ],
    },
    'diagrams': [d_ok, d_block, d_bucket, d_window],
}

write_catalog()
save_chapter(chapter)
