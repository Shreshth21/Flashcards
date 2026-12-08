"""Chapter: Design a URL Shortener (design chapter: recap, concept cards, design card, diagrams)."""
import hashlib
import math
from sdlib import Steps, arr, boxes, diagram, mp, text, save_chapter, write_catalog

ALPHABET = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'


def base62(n):
    if n == 0:
        return '0'
    out = []
    while n:
        n, r = divmod(n, 62)
        out.append(ALPHABET[r])
    return ''.join(reversed(out))


# ---------------------------------------------------------------- back-of-envelope numbers (our own assumptions)
NEW_PER_DAY = 50_000_000
READ_RATIO = 10
YEARS = 5
writes_s = NEW_PER_DAY / 86_400
reads_s = writes_s * READ_RATIO
total = NEW_PER_DAY * 365 * YEARS
row_bytes = 500
storage_tb = total * row_bytes / 1e12
six, seven = 62 ** 6, 62 ** 7
assert six < total < seven
fmt_b = lambda x: f'{x / 1e9:.0f} billion' if x < 1e12 else f'{x / 1e12:.1f} trillion'

# ---------------------------------------------------------------- architecture (shared layout)
NODES = [
    {'id': 'client', 'label': 'Client', 'x': 1, 'y': 0, 'shape': 'client'},
    {'id': 'lb', 'label': 'Load balancer', 'x': 1, 'y': 1, 'shape': 'box'},
    {'id': 'web', 'label': 'Web servers', 'x': 1, 'y': 2, 'shape': 'box'},
    {'id': 'cache', 'label': 'Cache', 'x': 0, 'y': 3, 'shape': 'cache'},
    {'id': 'db', 'label': 'Database', 'x': 1, 'y': 3, 'shape': 'db'},
    {'id': 'idgen', 'label': 'ID generator', 'x': 2, 'y': 3, 'shape': 'box'},
]
E = lambda a, b, label=None, dashed=False: {k: v for k, v in {'from': a, 'to': b, 'label': label, 'dashed': dashed or None}.items() if v}


def arch(edges, marks=None, edge_marks=None, badges=None, nodes=None, label=None):
    return boxes(nodes or NODES, edges, marks, edge_marks, badges, label)


LONG = 'https://example.com/guides/system-design/url-shortener?ref=notes'
ID = 98_765_432_109
CODE = base62(ID)

# ---------------------------------------------------------------- diagram 1: create a short link
CREATE = [E('client', 'lb'), E('lb', 'web'), E('web', 'db'), E('web', 'idgen'), E('web', 'lb', dashed=True), E('lb', 'client', dashed=True)]
S1 = Steps()
done = {}
seq = []


def step(caption, edge, nodes_active, **v):
    seq.append(edge)
    em = {f'{a}-{b}': 'done' for a, b in seq[:-1]}
    em[f'{edge[0]}-{edge[1]}'] = 'active'
    badges = {f'{a}-{b}': str(i + 1) for i, (a, b) in enumerate(seq)}
    S1.add(caption, arch(CREATE, {n: 'active' for n in nodes_active}, em, badges, label='create a short link'), **v)


S1.add('Creating a short link: the request goes through the load balancer to any (stateless) web server.',
       arch(CREATE, label='create a short link'))
step('The client sends POST /api/links with the long URL in the body.', ('client', 'lb'), ['client'])
step('The load balancer forwards it to one of the web servers.', ('lb', 'web'), ['web'])
step('Optional dedupe: look up the long URL. If it was shortened before, return the existing code. Here it is new.', ('web', 'db'), ['db'], lookup='not found')
step(f'Ask the ID generator for a globally unique number: {ID:,}.', ('web', 'idgen'), ['idgen'], id=f'{ID:,}')
S1.add(f'Encode the ID in base62 (0-9, a-z, A-Z): {ID:,} → "{CODE}".', arch(CREATE, {'web': 'active'}, {f'{a}-{b}': 'done' for a, b in seq}, {f'{a}-{b}': str(i + 1) for i, (a, b) in enumerate(seq)}, label='create a short link'),
       text('encode', f'{ID} → {CODE}'), code=CODE)
seq.append(('web', 'db'))
S1.add(f'Store the row (id, code, long URL, created_at) in the database.', arch(CREATE, {'db': 'active'}, {f'{a}-{b}': ('active' if (a, b) == ('web', 'db') else 'done') for a, b in seq}, {'client-lb': '1', 'lb-web': '2', 'web-db': '3·6', 'web-idgen': '4'}, label='create a short link'),
       mp('links table', [('id', f'{ID}'), ('code', CODE), ('long_url', LONG[:34] + '…')]))
S1.add(f'Respond 201 with the short URL: https://sho.rt/{CODE}.',
       arch(CREATE, {'client': 'found'}, {'web-lb': 'active', 'lb-client': 'active', 'client-lb': 'done', 'lb-web': 'done', 'web-db': 'done', 'web-idgen': 'done'}, {'client-lb': '1', 'lb-web': '2', 'web-db': '3·6', 'web-idgen': '4', 'web-lb': '7', 'lb-client': '7'}, label='create a short link'),
       short=f'sho.rt/{CODE}')
d_create = diagram('create-flow', 'Creating a short link', f'POST a long URL, ID {ID:,}', S1)

# ---------------------------------------------------------------- diagram 2: redirect
RNODES = NODES[:5] + [{'id': 'site', 'label': 'example.com', 'x': 0, 'y': 0, 'shape': 'client'}]
REDIR = [E('client', 'lb'), E('lb', 'web'), E('web', 'cache'), E('web', 'db'), E('cache', 'web', dashed=True), E('db', 'web', dashed=True), E('web', 'lb', dashed=True), E('lb', 'client', dashed=True), E('client', 'site')]
S2 = Steps()


def rd(caption, active_edges, done_edges, nodes_active, badges, **v):
    em = {f'{a}-{b}': 'done' for a, b in done_edges}
    em.update({f'{a}-{b}': 'active' for a, b in active_edges})
    S2.add(caption, boxes(RNODES, REDIR, {n: 'active' for n in nodes_active}, em, badges, label='follow a short link'), **v)


cache = {}
B = {}
rd(f'Someone opens https://sho.rt/{CODE}. Reads outnumber writes about {READ_RATIO}:1, so this path must be fast.', [], [], [], {})
B.update({'client-lb': '1', 'lb-web': '1'})
rd(f'GET /{CODE} reaches a web server through the load balancer.', [('client', 'lb'), ('lb', 'web')], [], ['web'], dict(B))
B['web-cache'] = '2'
rd(f'Check the cache first (code → long URL). First visit: cache miss.', [('web', 'cache')], [('client', 'lb'), ('lb', 'web')], ['cache'], dict(B), cache='miss')
B['web-db'] = '3'; B['db-web'] = '3'
rd('Fall back to the database: SELECT long_url WHERE code = ?. Found.', [('web', 'db'), ('db', 'web')], [('client', 'lb'), ('lb', 'web'), ('web', 'cache')], ['db'], dict(B))
cache[CODE] = LONG
B['cache-web'] = '4'
rd('Put the mapping in the cache so the next click skips the database.', [('web', 'cache')], [('client', 'lb'), ('lb', 'web'), ('web', 'db'), ('db', 'web')], ['cache'], dict(B), cache='filled')
B['web-lb'] = '5'; B['lb-client'] = '5'
rd('Reply 302 Found with a Location header set to the long URL (301 if you never need to see repeat clicks).', [('web', 'lb'), ('lb', 'client')], [('client', 'lb'), ('lb', 'web'), ('web', 'db'), ('db', 'web'), ('web', 'cache')], ['client'], dict(B), status=302)
B['client-site'] = '6'
rd('The browser follows the Location header to the real page.', [('client', 'site')], [('client', 'lb'), ('lb', 'web'), ('web', 'lb'), ('lb', 'client')], ['site'], dict(B))
rd('Next click on the same link: web server → cache hit → 302. The database is not touched.', [('client', 'lb'), ('lb', 'web'), ('web', 'cache'), ('cache', 'web'), ('web', 'lb'), ('lb', 'client')], [], ['cache'], {'client-lb': '1', 'lb-web': '1', 'web-cache': '2', 'cache-web': '2', 'web-lb': '3', 'lb-client': '3'}, cache='hit')
d_redirect = diagram('redirect-flow', 'Following a short link', f'GET /{CODE}', S2)

# ---------------------------------------------------------------- diagram 3: base62 encoding
S3 = Steps()
n = ID
digits = []
S3.add(f'Base62 uses 62 symbols: 0-9 (values 0–9), a-z (10–35), A-Z (36–61). Turn {ID:,} into a code by repeated division by 62.',
       text('alphabet', ALPHABET), text('n', f'{n:,}'))
while n:
    q, r = divmod(n, 62)
    digits.insert(0, ALPHABET[r])
    S3.add(f'{n:,} = 62 × {q:,} + {r}. Remainder {r} is "{ALPHABET[r]}"; it becomes the next character from the right.',
           text('n', f'{q:,}'), arr(list(digits), {0: 'active'}, label='code so far', indices=False), remainder=r)
    n = q
S3.add(f'Done: {ID:,} → "{CODE}" ({len(CODE)} characters). Decoding multiplies back: each character\'s value × 62^position.',
       arr(list(CODE), {i: 'found' for i in range(len(CODE))}, label='short code', indices=False), code=CODE)
S3.add(f'Seven characters cover 62^7 ≈ {fmt_b(seven)} IDs; six would only cover ≈ {fmt_b(six)}.',
       mp('code length → capacity', [(k, fmt_b(62 ** k)) for k in (5, 6, 7, 8)], {7: 'good'}))
d_base62 = diagram('base62', 'Base62-encoding an ID', f'ID {ID:,}', S3)

# ---------------------------------------------------------------- diagram 4: hash + collision check
S4 = Steps()
h1 = hashlib.md5(LONG.encode()).hexdigest()
c1 = h1[:7]
salted = LONG + '#1'
h2 = hashlib.md5(salted.encode()).hexdigest()
c2 = h2[:7]
S4.add('The other way to get a code: hash the long URL and keep a short prefix of the hash.',
       text('long URL', LONG))
S4.add(f'MD5 gives 32 hex characters. Keep the first 7: "{c1}".',
       text('md5(long URL)', h1), arr(list(c1), {i: 'active' for i in range(7)}, label='candidate code', indices=False))
S4.add(f'Short prefixes can collide. Suppose the store already has "{c1}" for a different URL (staged for this example).',
       mp('links table (existing rows)', [(c1, 'https://other.example/…'), ('7f3k2Qa', 'https://…')], {c1: 'bad'}), arr(list(c1), {i: 'bad' for i in range(7)}, label='candidate code', indices=False))
S4.add(f'Append a fixed suffix and hash again: md5(long URL + "#1") → "{c2}".',
       text('md5(long URL + "#1")', h2), arr(list(c2), {i: 'active' for i in range(7)}, label='candidate code', indices=False))
S4.add(f'"{c2}" is free: store it. Every write costs at least one lookup; a Bloom filter can answer "definitely not taken" without touching the database.',
       mp('links table', [(c1, 'https://other.example/…'), (c2, LONG[:30] + '…')], {c2: 'good'}), arr(list(c2), {i: 'found' for i in range(7)}, label='code', indices=False))
d_hash = diagram('hash-collision', 'Hash, truncate, resolve collisions', 'md5 of a long URL', S4)

# ---------------------------------------------------------------- chapter
chapter = {
    'slug': 'url-shortener',
    'title': 'Design a URL Shortener',
    'kind': 'design',
    'blurb': 'Turn long links into 7-character codes and redirect millions of clicks a day quickly.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem',
         'body': ['Map a long URL to a short code, and send anyone who opens the code to the original page. Two operations: create (rare) and redirect (very frequent).']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{NEW_PER_DAY // 1_000_000} million new links a day ≈ {writes_s:,.0f} writes/s; {READ_RATIO}× as many clicks ≈ {reads_s:,.0f} reads/s.',
                     f'Kept for {YEARS} years: ≈ {fmt_b(total)} links, ≈ {storage_tb:.0f} TB at ~{row_bytes} bytes each.',
                     f'Base62 with 7 characters gives {fmt_b(seven)} codes, enough; 6 characters ({fmt_b(six)}) is not.']},
        {'heading': 'The core design',
         'bullets': ['Stateless web servers behind a load balancer; a table of (id, code, long_url, created_at).',
                     'Create: get a unique ID, base62-encode it into the code, store the row.',
                     'Redirect: look up the code (cache first, then database) and answer with a 301 or 302 plus a Location header.']},
        {'heading': 'Key decisions',
         'bullets': ['Code generation: hash + truncate (needs collision checks) vs base62 of a unique ID (no collisions, but needs a distributed ID generator and codes are guessable).',
                     '301 vs 302: permanent redirects let browsers skip you next time (less load); temporary ones keep every click visible (analytics, editable targets).',
                     'Reads dominate: cache hot codes (LRU) and add read replicas.']},
        {'heading': 'Beyond the basics',
         'bullets': ['Rate-limit creation per user/IP to stop abuse; scan target URLs for malware.',
                     'Custom aliases and expiry dates; shard the table by code when it outgrows one machine.',
                     'Click analytics through an async event stream, not on the redirect path.']},
    ],
    'cards': [
        {'id': 'c01', 'q': '301 or 302 for the redirect? What does each give you?',
         'a': '301 (permanent) lets browsers and proxies cache the redirect, so repeat clicks skip your servers. 302 (temporary) sends every click through you.',
         'bullets': ['Pick 301 to minimise load.', 'Pick 302 if you need click analytics or want to change where a link points later.'],
         'diagram': 'redirect-flow'},
        {'id': 'c02', 'q': 'How long should the short code be?',
         'a': 'Long enough that 62^length covers every link you will ever store. Estimate the total, then pick the length.',
         'bullets': [f'With our numbers: {fmt_b(total)} links → 6 characters ({fmt_b(six)}) is too few, 7 ({fmt_b(seven)}) is plenty.'],
         'diagram': 'base62'},
        {'id': 'c03', 'q': 'How does "hash and truncate" generate codes, and what is its weak spot?',
         'a': 'Hash the long URL (MD5, SHA-1, CRC32…) and keep the first 7 characters. Different URLs can share a prefix, so every new code must be checked for collisions.',
         'bullets': ['On a collision, append a fixed string and hash again until the code is free.', 'Each write needs a lookup; a Bloom filter makes "is this taken?" cheap.'],
         'diagram': 'hash-collision'},
        {'id': 'c04', 'q': 'How does "base62 of a unique ID" work, and what are its trade-offs?',
         'a': 'Get a unique number for each new link and write it in base 62 (0-9, a-z, A-Z). Unique IDs mean no collisions and no lookup on write.',
         'bullets': ['Needs a distributed unique ID generator.', 'Codes grow with the ID and are sequential, so they can be guessed and enumerated.'],
         'diagram': 'base62'},
        {'id': 'c05', 'q': 'How can many servers hand out unique IDs without colliding?',
         'a': 'Options, roughly from simplest to most scalable: one database auto-increment (single point of failure), multiple databases with different offsets, a ticket server that hands out blocks of IDs, or Snowflake-style IDs (timestamp + machine id + sequence).',
         'bullets': ['UUIDs are unique without coordination but far too long for a short code.']},
        {'id': 'c06', 'q': 'Walk through what happens when someone opens a short link.',
         'a': 'Load balancer → web server → look up the code in the cache, then the database on a miss → respond 301/302 with a Location header → the browser follows it.',
         'bullets': ['Fill the cache on a miss, so popular links stop hitting the database.', 'Unknown code → 404.'],
         'diagram': 'redirect-flow'},
        {'id': 'c07', 'q': 'What should you cache, and why does it work so well here?',
         'a': 'The code → long URL mapping. Traffic is read-heavy and skewed: a small share of links gets most of the clicks, so an LRU cache absorbs most reads.',
         'bullets': ['Mappings never change (unless you allow edits), so there is almost no invalidation work.']},
        {'id': 'c08', 'q': 'What does the data model look like?',
         'a': 'One table: id (primary key), code (unique index), long_url, created_at; optionally expires_at and user_id.',
         'bullets': ['If you dedupe, add an index on a hash of long_url.', 'At scale, shard by code (or id), since every redirect looks up by code.']},
        {'id': 'c09', 'q': 'Should shortening the same long URL twice return the same code?',
         'a': 'It is a product choice. Dedupe saves storage but needs a lookup by long URL on every write. Separate codes allow per-user links and per-link analytics.'},
    ],
    'design': {
        'prompt': 'Design a URL shortener like bit.ly or TinyURL.',
        'stages': [
            {'title': 'Requirements and scale',
             'prompt': 'What does it need to do, and how big is it?',
             'bullets': ['Functional: create a short link for a long URL; redirect a short link to its long URL. Maybe: custom aliases, expiry, click counts.',
                         'Non-functional: redirects are fast and always available; codes are short; a code never points at the wrong URL.',
                         f'Numbers: {NEW_PER_DAY // 1_000_000}M new links/day ≈ {writes_s:,.0f} writes/s, {READ_RATIO}:1 reads ≈ {reads_s:,.0f} reads/s.',
                         f'{YEARS} years ≈ {fmt_b(total)} links ≈ {storage_tb:.0f} TB → 7 base62 characters.']},
            {'title': 'API and data model',
             'prompt': 'Which endpoints, and what do you store?',
             'bullets': ['POST /api/links {longUrl, alias?, expiresAt?} → 201 {shortUrl}.',
                         'GET /{code} → 301/302 with Location: longUrl, or 404.',
                         'links(id PK, code UNIQUE, long_url, created_at, expires_at?, user_id?).',
                         'A key-value store also fits: the redirect is a single lookup by code.']},
            {'title': 'High-level design',
             'prompt': 'Sketch the boxes and both request paths.',
             'bullets': ['Clients → load balancer → stateless web servers.',
                         'Create: ID generator → base62 → write to the database.',
                         'Redirect: cache → database on a miss → 301/302.'],
             'diagram': 'create-flow'},
            {'title': 'Deep dives and trade-offs',
             'prompt': 'Where does it get hard, and what would you choose?',
             'bullets': ['Codes: base62 of a unique ID (no collisions, guessable) vs hash + truncate (collision checks, Bloom filter).',
                         'Unique IDs at scale: ticket server handing out ranges, or Snowflake-style IDs.',
                         '301 for less load vs 302 for analytics.',
                         'Read path: LRU cache for hot links, read replicas, then shard by code.',
                         'Abuse: rate-limit creation, block malicious targets; push click events to a queue for analytics.'],
             'diagram': 'redirect-flow'},
        ],
    },
    'diagrams': [d_create, d_redirect, d_base62, d_hash],
}

write_catalog()
save_chapter(chapter)
