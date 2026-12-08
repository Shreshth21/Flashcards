"""Chapter 13: Design a Search Autocomplete System (design chapter)."""
from sdlib import Steps, H, diagram, mp, node, play_flow, text, tree, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
DAU = 10_000_000
SEARCHES = 10
CHARS = 20
qps = DAU * SEARCHES * CHARS / 86_400
K = 3

# ---------------------------------------------------------------- trie with cached top-k
FREQ = {'car': 35, 'cart': 25, 'care': 20, 'cat': 40, 'cab': 12, 'dog': 30, 'door': 18}


def build():
    nodes = {'root': {'val': '·', 'children': []}}
    for w in FREQ:
        cur = 'root'
        for i in range(1, len(w) + 1):
            pre = w[:i]
            if pre not in nodes:
                nodes[pre] = {'val': w[i - 1], 'children': []}
                nodes[cur]['children'].append(pre)
            cur = pre
    for n in nodes.values():
        n['children'].sort()
    return nodes


NODES = build()
top = lambda pre: sorted(((f, w) for w, f in FREQ.items() if w.startswith(pre)), reverse=True)[:K]
fmt = lambda pre: ', '.join(w for _, w in top(pre))
S1 = Steps()
S1.add(f'A trie stores queries letter by letter. Each node also caches the top {K} most frequent queries that start with its prefix.',
       tree(NODES, 'root', label='trie'), mp('query frequency', sorted(FREQ.items(), key=lambda x: -x[1])))
S1.add(f'Node "c" caches its top {K}: {fmt("c")}.', tree(NODES, 'root', {'c': 'active'}, label='trie'), mp('cached at "c"', [(w, f) for f, w in top('c')]))
S1.add(f'User types "ca". Walk two steps from the root to node "ca": O(length of prefix).', tree(NODES, 'root', {'c': 'done', 'ca': 'active'}, label='trie'), text('prefix', 'ca'))
S1.add(f'Return the cached list straight away: {fmt("ca")}. No scanning of the subtree, so the answer is O(1) after the walk.',
       tree(NODES, 'root', {'c': 'done', 'ca': 'found'}, label='trie'), mp('cached at "ca"', [(w, f) for f, w in top('ca')]))
S1.add(f'User types "car": node "car" caches {fmt("car")}. The cost is the memory for the cached lists, and updating them when frequencies change.',
       tree(NODES, 'root', {'c': 'done', 'ca': 'done', 'car': 'found'}, label='trie'), mp('cached at "car"', [(w, f) for f, w in top('car')]))
d_trie = diagram('trie', 'Trie with cached top queries', f'top {K} per prefix', S1)

# ---------------------------------------------------------------- query flow
L, R = 70, 262
NQ = [node('client', 'Browser', L, 40, 'client'), node('lb', 'Load balancer', L, 150), node('api', 'Query servers', L, 260), node('cache', 'Trie cache', R, 260, 'cache')]
S2 = Steps()
play_flow(S2, NQ, [
    H(1, 'client', 'lb'), H(2, 'lb', 'api'), H(3, 'api', 'cache'), H(4, 'cache', 'api', reply=True), H(5, 'api', 'lb', reply=True), H(6, 'lb', 'client', reply=True),
], 'get suggestions',
    'Every keystroke asks for suggestions, so this path must answer in well under 100 ms.',
    ['The browser sends GET /suggest?q=ca (debounced, and cached in the browser for a while).', 'The load balancer picks a query server.',
     'The query server looks up the prefix in the in-memory trie cache (sharded by prefix).', f'It gets the cached top {K}: {fmt("ca")}.',
     'The response goes back with a cache header so the browser can reuse it.', 'Suggestions appear under the search box.'])
d_query = diagram('query', 'Getting suggestions', 'GET /suggest?q=ca', S2)

# ---------------------------------------------------------------- build pipeline
NB = [node('logs', 'Search logs', L, 40, 'db'), node('agg', 'Aggregators', L, 150), node('workers', 'Trie builders', L, 260),
      node('db', 'Trie DB', R, 260, 'db'), node('cache', 'Trie cache', R, 150, 'cache')]
S3 = Steps()
play_flow(S3, NB, [
    H(1, 'logs', 'agg'), H(2, 'agg', 'workers'), H(3, 'workers', 'workers', note='build trie'), H(4, 'workers', 'db'), H(5, 'db', 'cache'),
], 'rebuild weekly',
    'Suggestions do not need to update instantly. The trie is rebuilt offline from search logs, for example once a week.',
    ['Raw search logs (query, time) are append-only and huge.', 'Aggregators count queries per week: (query, frequency).',
     'Workers build a new trie and the top-k lists for every node.', 'The trie is saved to the trie database (serialised, or as prefix → top-k rows in a key-value store).',
     'A snapshot is loaded into the trie cache, replacing the old one.'])
d_build = diagram('build', 'Rebuilding the trie', 'logs → trie, weekly', S3)

chapter = {
    'slug': 'search-autocomplete', 'title': 'Design a Search Autocomplete System', 'kind': 'design',
    'blurb': 'Return the top matching queries for every keystroke in milliseconds: a trie with cached top-k, rebuilt offline from logs.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': [f'As a user types, show the top {K}–5 most popular queries that start with the prefix. Fast (under ~100 ms), relevant, sorted by popularity.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{DAU // 1_000_000}M daily users × {SEARCHES} searches × ~{CHARS} characters, one request per keystroke ≈ {qps:,.0f} requests/s (peak ≈ {2 * qps:,.0f}).']},
        {'heading': 'The core design',
         'bullets': ['A trie of queries; each node caches the top-k queries for its prefix, and prefix length is capped (say 50), so lookups are O(1).',
                     'Query service: in-memory trie cache, sharded by prefix; browser caching; debounced requests.',
                     'Data gathering: logs → aggregators → workers rebuild the trie (weekly) → trie DB → cache.']},
        {'heading': 'Extras', 'bullets': ['Filter out unsafe suggestions before returning them.', 'Trending queries need a faster, streaming update path.', 'Multiple languages: store Unicode; per-country tries.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Why a trie for autocomplete?',
         'a': 'A trie stores strings by shared prefixes, so finding everything that starts with "ca" is a walk of two nodes rather than a scan of all queries.', 'diagram': 'trie'},
        {'id': 'c02', 'q': 'Without optimisation, what does finding the top-k for a prefix cost?',
         'a': 'Walk to the prefix node (O(p)), traverse its whole subtree to collect queries (O(c)), and sort them (O(c log c)). Too slow for every keystroke.'},
        {'id': 'c03', 'q': 'Which two tricks make the lookup O(1)?',
         'a': 'Cap the prefix length (users rarely type long queries), and cache the top-k queries at every node, trading memory for speed.', 'diagram': 'trie'},
        {'id': 'c04', 'q': 'Why rebuild the trie offline instead of updating it on every search?',
         'a': 'Updating top-k lists along the path for every query at this scale is very expensive, and suggestions do not need second-level freshness. Weekly (or daily) rebuilds from aggregated logs are enough.', 'diagram': 'build'},
        {'id': 'c05', 'q': 'Describe the data gathering pipeline.',
         'a': 'Search logs → aggregators (count per query per period) → workers build the trie and top-k lists → trie DB → load into the in-memory trie cache.', 'diagram': 'build'},
        {'id': 'c06', 'q': 'How can the trie be stored in a database?',
         'a': 'Either serialise the whole trie into a document store, or store each prefix as a key with its top-k list as the value in a key-value store.'},
        {'id': 'c07', 'q': 'How do you reduce request load from the browser?',
         'a': 'Debounce keystrokes, use AJAX requests, and cache responses in the browser with a cache-control header (results change slowly).', 'diagram': 'query'},
        {'id': 'c08', 'q': 'How do you shard the trie when it outgrows one machine?',
         'a': 'By prefix. Naively by first letter, which is uneven (many words start with "s"). Better: analyse historical distribution and use a shard map that merges rare prefixes and splits common ones.'},
        {'id': 'c09', 'q': 'How do you remove a harmful suggestion quickly?',
         'a': 'A filter layer in front of the trie cache drops blocklisted suggestions immediately; the entry is removed from the trie at the next rebuild.'},
        {'id': 'c10', 'q': 'How would you support trending (real-time) queries?',
         'a': 'Weekly rebuilds are too slow. Add a streaming path (counting recent queries) and weight recent activity more, and shard to reduce rebuild time.'},
    ],
    'design': {
        'prompt': 'Design search autocomplete (typeahead) for a large search engine.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What does it return, how fast, how often?',
             'bullets': [f'Top {K}–5 suggestions by popularity for a prefix; lowercase English letters (for now).', 'Under ~100 ms; highly available; scalable.',
                         f'≈ {qps:,.0f} requests/s on average, ≈ {2 * qps:,.0f} at peak.']},
            {'title': 'API and data model', 'prompt': 'Endpoints and storage.',
             'bullets': ['GET /suggest?q=prefix → [queries].', 'Aggregated table: (query, week, frequency).', 'Trie with top-k at each node; stored as prefix → top-k in a key-value store.']},
            {'title': 'High-level design', 'prompt': 'Two services.',
             'bullets': ['Query service: load balancer → query servers → in-memory trie cache.', 'Data gathering: logs → aggregators → workers → trie DB → trie cache (weekly).'], 'diagram': 'query'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Speed and freshness.',
             'bullets': ['Cap prefix length and cache top-k per node: O(1) lookups.', 'Browser caching and debouncing.', 'Shard by prefix using a distribution-aware shard map.',
                         'Filter layer for unsafe results; streaming path for trends.'], 'diagram': 'trie'},
        ],
    },
    'diagrams': [d_trie, d_query, d_build],
}

write_catalog()
save_chapter(chapter)
