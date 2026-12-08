"""Chapter 9: Design a Web Crawler (design chapter)."""
from sdlib import Steps, H, diagram, mp, node, play_flow, text, save_chapter, write_catalog

# ---------------------------------------------------------------- sizing (our own assumptions)
PAGES_MONTH = 1_500_000_000
PAGE_KB = 400
YEARS = 5
qps = PAGES_MONTH / (30 * 86_400)
month_tb = PAGES_MONTH * PAGE_KB * 1e3 / 1e12
total_pb = month_tb * 12 * YEARS / 1e3

# ---------------------------------------------------------------- diagram 1: the crawl loop
L, R = 70, 260
NODES = [node('frontier', 'URL frontier', L, 40), node('dl', 'Downloader', L, 140), node('dns', 'DNS resolver', R, 140),
         node('parser', 'Parser', L, 240), node('store', 'Content store', R, 240, 'db'), node('links', 'Link extractor', L, 340),
         node('seen', 'URL seen?', R, 340)]
BACK = [[316, 340], [330, 340], [330, 40], [126, 40]]
S1 = Steps()
play_flow(S1, NODES, [
    H(1, 'frontier', 'dl'), H(2, 'dl', 'dns'), H(3, 'dns', 'dl', reply=True), H(4, 'dl', 'parser'), H(5, 'parser', 'store'),
    H(6, 'parser', 'links'), H(7, 'links', 'seen'), H(8, 'seen', 'seen', note='dedupe'), H(9, 'seen', 'frontier', side=-1, points=BACK),
], 'crawl loop',
    'The crawl loop. Seed URLs (popular sites per country or topic) start in the URL frontier; everything else is found by following links.',
    ['The downloader takes the next URL from the frontier: https://news.example/today.',
     'It resolves the host name (DNS lookups are slow, so results are cached).',
     'The resolver returns the IP address.',
     'The page is fetched (after checking robots.txt) and handed to the parser.',
     'The parser validates the HTML and checks if this content was seen before (hash of the page). New content is saved.',
     'Links are extracted from the page and made absolute.',
     'Candidate links go to the URL filter and "seen" check.',
     'Drop blocked types, bad domains and URLs already crawled or queued (a hash set or Bloom filter).',
     'New URLs join the frontier, and the loop continues.'])
d_loop = diagram('crawl-loop', 'The crawl loop', 'one page through the system', S1)

# ---------------------------------------------------------------- diagram 2: frontier politeness + priority
S2 = Steps()
urls = [('wiki.example/a', 'high', 'wiki.example'), ('blog.example/x', 'low', 'blog.example'), ('wiki.example/b', 'high', 'wiki.example'),
        ('news.example/1', 'high', 'news.example'), ('blog.example/y', 'low', 'blog.example')]
front = {'high': [], 'low': []}
back = {}
S2.add('The frontier has two layers. Front queues hold URLs by priority; back queues hold URLs by host, so one host is never hammered.',
       mp('front queues (priority)', [('high', '—'), ('low', '—')]), mp('back queues (one host each)', [('—', '—')]))
for u, pr, host in urls:
    front[pr].append(u)
    S2.add(f'The prioritiser scores {u} as {pr} (PageRank, traffic, freshness) and puts it in the {pr} queue.',
           mp('front queues (priority)', [(k, ', '.join(v) or '—') for k, v in front.items()], {pr: 'active'}),
           mp('back queues (one host each)', [(k, ', '.join(v)) for k, v in back.items()] or [('—', '—')]))
for pr in ('high', 'high', 'high', 'low', 'low'):
    u = front[pr].pop(0)
    host = next(h for x, _, h in urls if x == u)
    back.setdefault(host, []).append(u)
S2.add('A selector pulls from front queues, favouring high priority, and routes each URL to its host\'s back queue.',
       mp('front queues (priority)', [(k, ', '.join(v) or '—') for k, v in front.items()]),
       mp('back queues (one host each)', [(k, ', '.join(v)) for k, v in back.items()], {k: 'active' for k in back}))
S2.add('Each worker owns one back queue and waits between requests to the same host (say 1 s). Many hosts are crawled in parallel, each politely.',
       mp('back queues (one host each)', [(k, ', '.join(v) + ' · 1 req/s') for k, v in back.items()], {k: 'good' for k in back}))
d_frontier = diagram('frontier', 'Inside the URL frontier', '5 URLs, 3 hosts', S2)

chapter = {
    'slug': 'web-crawler', 'title': 'Design a Web Crawler', 'kind': 'design',
    'blurb': 'Download billions of pages a month politely: a frontier that prioritises, a fetch pipeline, and dedupe at every step.',
    'readMinutes': 3,
    'recap': [
        {'heading': 'The problem', 'body': ['Start from seed URLs, download pages, extract links, and repeat, for search indexing, archiving or monitoring. Handle huge scale while being polite to sites and robust to bad content.']},
        {'heading': 'Sizing it (our assumptions)',
         'bullets': [f'{PAGES_MONTH / 1e9:.1f} billion pages a month ≈ {qps:,.0f} pages/s (peak ≈ {2 * qps:,.0f}).',
                     f'~{PAGE_KB} KB per page → ≈ {month_tb:,.0f} TB a month, ≈ {total_pb:.0f} PB over {YEARS} years.']},
        {'heading': 'The core design',
         'bullets': ['URL frontier → downloader (with DNS cache, robots.txt) → parser → content-seen check → store.', 'Link extractor → URL filter → URL-seen check → back to the frontier.',
                     'Crawl breadth-first, but with priority and per-host politeness queues.']},
        {'heading': 'Hard parts', 'bullets': ['Politeness: one connection per host, delays between requests.', 'Freshness: recrawl important or changing pages more often.',
                                               'Traps and junk: infinite URL spaces, duplicates (~30% of the web), spam.', 'Scale: distribute across many servers and regions; keep most of the frontier on disk.']},
    ],
    'cards': [
        {'id': 'c01', 'q': 'Describe the basic crawl loop.',
         'a': 'Take a URL from the frontier → resolve DNS → download → parse and dedupe content → store → extract links → filter and drop seen URLs → add new ones to the frontier.', 'diagram': 'crawl-loop'},
        {'id': 'c02', 'q': 'BFS or DFS for crawling, and what is wrong with plain BFS?',
         'a': 'BFS (a FIFO frontier), since the web graph is very deep. Plain BFS hammers one host with many links to itself (impolite) and treats all pages as equally important.', 'diagram': 'frontier'},
        {'id': 'c03', 'q': 'How does the frontier stay polite?',
         'a': 'Back queues are keyed by host: each queue holds URLs for one host and is served by one worker with a delay between downloads.', 'diagram': 'frontier'},
        {'id': 'c04', 'q': 'How does the frontier handle priority?',
         'a': 'A prioritiser scores URLs (page importance, traffic, update rate) and puts them in front queues by priority; a selector pulls more often from higher-priority queues.', 'diagram': 'frontier'},
        {'id': 'c05', 'q': 'How do you avoid storing the same content twice?',
         'a': 'Hash each page (or a fingerprint for near-duplicates) and check it against the hashes of stored pages before saving.', 'diagram': 'crawl-loop'},
        {'id': 'c06', 'q': 'How do you avoid crawling the same URL twice?',
         'a': 'Keep a "URL seen" set of normalised URLs (hash set or Bloom filter) covering both crawled and queued URLs; check before adding to the frontier.'},
        {'id': 'c07', 'q': 'What is robots.txt and how should a crawler use it?',
         'a': 'A file at each site root listing paths crawlers may not fetch. Download it before crawling the site, cache it, and respect it.'},
        {'id': 'c08', 'q': 'What speeds up the downloader?',
         'a': 'Many crawl servers and threads in parallel, a DNS cache (lookups are slow and often synchronous), crawling from servers close to the target hosts, and short timeouts.'},
        {'id': 'c09', 'q': 'What is a spider trap, and how do you defend against it?',
         'a': 'A site that generates endless URLs (calendars, deep path loops). Cap URL length and depth per site, and blocklist or manually filter known traps.'},
        {'id': 'c10', 'q': 'How do you keep the index fresh?',
         'a': 'Recrawl pages based on importance and how often they change; prioritise those in the frontier rather than recrawling everything uniformly.'},
    ],
    'design': {
        'prompt': 'Design a web crawler for a search engine.',
        'stages': [
            {'title': 'Requirements and scale', 'prompt': 'What does it crawl, and how much?',
             'bullets': ['HTML only (for now); crawl new and updated pages; store pages for 5 years; skip duplicates.', 'Scalable, robust to bad HTML and traps, polite, extensible to new content types.',
                         f'{PAGES_MONTH / 1e9:.1f}B pages/month ≈ {qps:,.0f}/s; ~{month_tb:,.0f} TB/month; ~{total_pb:.0f} PB in {YEARS} years.']},
            {'title': 'API and data model', 'prompt': 'What is stored?',
             'bullets': ['Frontier: queues of URLs (mostly on disk, buffers in memory).', 'URL seen: set of normalised URL hashes.', 'Content store: page bodies (disk/object store), page hash index for dedupe.']},
            {'title': 'High-level design', 'prompt': 'Walk one URL through the system.',
             'bullets': ['Seeds → frontier → downloader (DNS cache, robots cache) → parser → content seen? → store.', 'Link extractor → URL filter → URL seen? → frontier.'], 'diagram': 'crawl-loop'},
            {'title': 'Deep dives and trade-offs', 'prompt': 'Where is the difficulty?',
             'bullets': ['Frontier with priority front queues and per-host back queues.', 'Distributed crawl: partition hosts across servers (consistent hashing); geo-close crawlers.',
                         'Robustness: timeouts, retries, save crawl state to resume after failure.', 'Traps, spam and near-duplicates; freshness scheduling.'], 'diagram': 'frontier'},
        ],
    },
    'diagrams': [d_loop, d_frontier],
}

write_catalog()
save_chapter(chapter)
