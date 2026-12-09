"""Helpers for the System Design deck: chapter files, catalog, and diagram panels.

Diagrams are built by running the idea in Python (hash rings, base62, request flows),
so every number in a caption comes from the same code that draws the picture.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'content', 'system-design')

# Chapters in book order. More chapters slot in here as they are written.
CATALOG = [
    {'slug': 'rate-limiter', 'title': 'Design a Rate Limiter', 'number': 4, 'kind': 'design'},
    {'slug': 'consistent-hashing', 'title': 'Consistent Hashing', 'number': 5, 'kind': 'concept'},
    {'slug': 'key-value-store', 'title': 'Design a Key-Value Store', 'number': 6, 'kind': 'design'},
    {'slug': 'unique-id-generator', 'title': 'Design a Unique ID Generator in Distributed Systems', 'number': 7, 'kind': 'design'},
    {'slug': 'url-shortener', 'title': 'Design a URL Shortener', 'number': 8, 'kind': 'design'},
    {'slug': 'web-crawler', 'title': 'Design a Web Crawler', 'number': 9, 'kind': 'design'},
    {'slug': 'notification-system', 'title': 'Design a Notification System', 'number': 10, 'kind': 'design'},
    {'slug': 'news-feed', 'title': 'Design a News Feed System', 'number': 11, 'kind': 'design'},
    {'slug': 'chat-system', 'title': 'Design a Chat System', 'number': 12, 'kind': 'design'},
    {'slug': 'search-autocomplete', 'title': 'Design a Search Autocomplete System', 'number': 13, 'kind': 'design'},
    {'slug': 'youtube', 'title': 'Design YouTube', 'number': 14, 'kind': 'design'},
    {'slug': 'google-drive', 'title': 'Design Google Drive', 'number': 15, 'kind': 'design'},
    {'slug': 'estimation', 'title': 'Back-of-the-envelope Estimation', 'number': 2, 'kind': 'concept'},
    {'slug': 'interview-framework', 'title': 'A Framework for System Design Interviews', 'number': 3, 'kind': 'concept'},
    {'slug': 'scale-from-zero', 'title': 'Scale From Zero to Millions of Users', 'number': 1, 'kind': 'concept'},
    # Volume 2 (ch16_… to ch28_…).
    {'slug': 'proximity-service', 'title': 'Design a Proximity Service', 'number': 16, 'kind': 'design'},
    {'slug': 'nearby-friends', 'title': 'Design Nearby Friends', 'number': 17, 'kind': 'design'},
    {'slug': 'google-maps', 'title': 'Design Google Maps', 'number': 18, 'kind': 'design'},
    {'slug': 'message-queue', 'title': 'Design a Distributed Message Queue', 'number': 19, 'kind': 'design'},
    {'slug': 'metrics-monitoring', 'title': 'Design a Metrics Monitoring and Alerting System', 'number': 20, 'kind': 'design'},
    {'slug': 'ad-click-aggregation', 'title': 'Design Ad Click Event Aggregation', 'number': 21, 'kind': 'design'},
    {'slug': 'hotel-reservation', 'title': 'Design a Hotel Reservation System', 'number': 22, 'kind': 'design'},
    {'slug': 'email-service', 'title': 'Design a Distributed Email Service', 'number': 23, 'kind': 'design'},
    {'slug': 'object-storage', 'title': 'Design S3-like Object Storage', 'number': 24, 'kind': 'design'},
    {'slug': 'leaderboard', 'title': 'Design a Real-time Gaming Leaderboard', 'number': 25, 'kind': 'design'},
    {'slug': 'payment-system', 'title': 'Design a Payment System', 'number': 26, 'kind': 'design'},
    {'slug': 'digital-wallet', 'title': 'Design a Digital Wallet', 'number': 27, 'kind': 'design'},
    {'slug': 'stock-exchange', 'title': 'Design a Stock Exchange', 'number': 28, 'kind': 'design'},
    # Building blocks (blocks.py): stored like chapters, numbered from 101.
    {'slug': 'block-caching', 'title': 'Caching', 'number': 101, 'kind': 'block'},
    {'slug': 'block-cdn', 'title': 'Content delivery network (CDN)', 'number': 102, 'kind': 'block'},
    {'slug': 'block-load-balancing', 'title': 'Load balancing', 'number': 103, 'kind': 'block'},
    {'slug': 'block-message-queues', 'title': 'Message queues', 'number': 104, 'kind': 'block'},
    {'slug': 'block-replication', 'title': 'Replication', 'number': 105, 'kind': 'block'},
    {'slug': 'block-sharding', 'title': 'Sharding (partitioning)', 'number': 106, 'kind': 'block'},
    {'slug': 'block-consistency', 'title': 'Consistency and quorums', 'number': 107, 'kind': 'block'},
    {'slug': 'block-rate-limiting', 'title': 'Rate limiting', 'number': 108, 'kind': 'block'},
    {'slug': 'block-unique-ids', 'title': 'Unique IDs', 'number': 109, 'kind': 'block'},
    {'slug': 'block-blob-storage', 'title': 'Blob (object) storage', 'number': 110, 'kind': 'block'},
    {'slug': 'block-indexes', 'title': 'Indexes and fast lookups', 'number': 111, 'kind': 'block'},
    {'slug': 'block-realtime', 'title': 'Real-time connections', 'number': 112, 'kind': 'block'},
    {'slug': 'block-circuit-breaker', 'title': 'Circuit breaker', 'number': 113, 'kind': 'block'},
    {'slug': 'block-bloom-filter', 'title': 'Bloom filter', 'number': 114, 'kind': 'block'},
    {'slug': 'block-distributed-lock', 'title': 'Distributed lock', 'number': 115, 'kind': 'block'},
    {'slug': 'block-leader-election', 'title': 'Leader election', 'number': 116, 'kind': 'block'},
    {'slug': 'block-write-ahead-log', 'title': 'Write-ahead log', 'number': 117, 'kind': 'block'},
    {'slug': 'block-raft', 'title': 'Raft consensus', 'number': 118, 'kind': 'block'},
    {'slug': 'block-search', 'title': 'Full-text search', 'number': 119, 'kind': 'block'},
    {'slug': 'block-tracing', 'title': 'Distributed tracing', 'number': 120, 'kind': 'block'},
    {'slug': 'block-authorization', 'title': 'Authorization', 'number': 121, 'kind': 'block'},
    # Building blocks for Volume 2 (blocks_v2.py).
    {'slug': 'block-geospatial', 'title': 'Geospatial indexes', 'number': 122, 'kind': 'block'},
    {'slug': 'block-time-series', 'title': 'Time-series databases', 'number': 123, 'kind': 'block'},
    {'slug': 'block-stream-processing', 'title': 'Stream processing', 'number': 124, 'kind': 'block'},
    {'slug': 'block-idempotency', 'title': 'Idempotency', 'number': 125, 'kind': 'block'},
    {'slug': 'block-ledger', 'title': 'Double-entry ledger', 'number': 126, 'kind': 'block'},
    {'slug': 'block-event-sourcing', 'title': 'Event sourcing', 'number': 127, 'kind': 'block'},
]
# Each book chapter is listed under its volume in Browse.
for _c in CATALOG:
    if _c['kind'] != 'block':
        _c['group'] = 'Volume 2' if _c['number'] > 15 else 'Volume 1'


def write_catalog():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'catalog.json'), 'w') as f:
        json.dump({'deck': 'system-design', 'chapters': sorted(CATALOG, key=lambda c: c['number'])}, f, indent=1, ensure_ascii=False)
        f.write('\n')


def save_chapter(ch):
    from ask_first import as_json  # questions to ask before designing, kept in one file
    if as_json(ch['slug']):
        ch['askFirst'] = as_json(ch['slug'])
    entry = next(c for c in CATALOG if c['slug'] == ch['slug'])
    assert ch['title'] == entry['title'] and ch['kind'] == entry['kind']
    for c in ch['cards']:
        if isinstance(c.get('followUp'), tuple):
            c['followUp'] = {'q': c['followUp'][0], 'a': c['followUp'][1]}
    ids = [c['id'] for c in ch['cards']]
    assert len(ids) == len(set(ids)), 'duplicate card ids'
    diag = {d['id'] for d in ch['diagrams']}
    for c in ch['cards']:
        assert c.get('diagram') in (None, *diag), c
    for s in (ch.get('design') or {}).get('stages', []):
        assert s.get('diagram') in (None, *diag), s
    os.makedirs(os.path.join(OUT, 'chapters'), exist_ok=True)
    with open(os.path.join(OUT, 'chapters', ch['slug'] + '.json'), 'w') as f:
        json.dump(ch, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f"{ch['slug']}: {len(ch['cards'])} cards, {len(ch['diagrams'])} diagrams" + (', design card' if ch.get('design') else ''))


class Steps:
    def __init__(self):
        self.steps = []

    def add(self, caption, *panels, **vars):
        step = {'caption': caption, 'panels': list(panels)}
        if vars:
            step['vars'] = vars
        self.steps.append(step)

    def visual(self, input_):
        return {'input': input_, 'steps': self.steps}


def diagram(id_, title, input_, steps):
    return {'id': id_, 'title': title, 'visual': steps.visual(input_)}


# ---------------------------------------------------------------- panels

def ring(points, arcs=None, marks=None, notes=None, label=None):
    """Hash ring. points: [{'id','label','pos' (0-359, clockwise from top),'type':'server'|'key','color':int}]."""
    p = {'kind': 'ring', 'points': points}
    if arcs: p['arcs'] = arcs
    if marks: p['marks'] = marks
    if notes: p['notes'] = notes
    if label: p['label'] = label
    return p


def _rect(n, pad=0):
    w, h = n.get('w', 104), n.get('h', 40)
    return (n['x'] - w / 2 - pad, n['y'] - h / 2 - pad, n['x'] + w / 2 + pad, n['y'] + h / 2 + pad)


def _seg_hits_rect(x1, y1, x2, y2, r):
    """True if the segment passes through the rectangle (sampled)."""
    for i in range(1, 60):
        t = i / 60
        x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        if r[0] < x < r[2] and r[1] < y < r[3]:
            return True
    return False


def chip_rows(hops):
    rows = {}
    for h in hops:
        if h['from'] == h['to']:
            rows[h['from']] = rows.get(h['from'], 0) + 1
    return rows


def check_flow(nodes, hops, width, height):
    """Layout guard: boxes inside the canvas, no overlapping boxes or chips, no arrow through an unrelated box."""
    by = {n['id']: n for n in nodes}
    rows = chip_rows(hops)
    boxes = {}
    for n in nodes:
        x0, y0, x1, y1 = _rect(n)
        assert x0 >= 2 and x1 <= width - 2 and y0 >= 2 and y1 <= height - 2, ('box outside canvas', n['id'])
        boxes[n['id']] = (x0, y0, x1, y1 + (rows.get(n['id'], 0) * 23 + 4 if rows.get(n['id']) else 0))
        assert y1 + rows.get(n['id'], 0) * 23 <= height, ('chips below canvas', n['id'])
    ids = list(boxes)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ra, rb = boxes[a], boxes[b]
            assert ra[2] + 8 <= rb[0] or rb[2] + 8 <= ra[0] or ra[3] + 8 <= rb[1] or rb[3] + 8 <= ra[1], ('boxes too close', a, b)
    pairs = {}
    for h in hops:
        if h['from'] != h['to'] and not h.get('points') and h['n'] > 0:
            pairs.setdefault(tuple(sorted((h['from'], h['to']))), []).append(h)
    for (a, b), hs in pairs.items():
        A, B = by[a], by[b]
        if A['y'] == B['y']:
            room = 8 * len(hs) + 24
            assert A['y'] - room >= 0 and A['y'] + room <= height, ('no room for badges beside', a, b)
    # Chips sit under their box: no arrow may run through them.
    chip_boxes = {}
    for h in hops:
        if h['from'] == h['to'] and h['n'] > 0:
            nd = by[h['from']]
            x0, _, _, y1 = _rect(nd)
            k = sum(1 for g in hops if g['from'] == g['to'] == h['from'] and g['n'] < h['n'])
            w = len(f"{h['n']} · {h.get('note', '')}") * 6.4 + 16
            assert x0 + w <= width - 2, ('chip too wide', h)
            chip_boxes[h['n']] = (x0, y1 + 7 + k * 23, x0 + w, y1 + 26 + k * 23)
    for h in hops:
        if h['from'] == h['to']:
            continue
        pts0 = h.get('points') or [(by[h['from']]['x'], by[h['from']]['y']), (by[h['to']]['x'], by[h['to']]['y'])]
        for (ax, ay), (bx, byy) in zip(pts0, pts0[1:]):
            for n, r in chip_boxes.items():
                assert not _seg_hits_rect(ax, ay, bx, byy, r), ('arrow crosses chip', h, n)
    for h in hops:
        if h['from'] == h['to']:
            continue
        pts = h.get('points') or [(by[h['from']]['x'], by[h['from']]['y']), (by[h['to']]['x'], by[h['to']]['y'])]
        for (ax, ay), (bx, byy) in zip(pts, pts[1:]):
            for k, r in boxes.items():
                if k in (h['from'], h['to']):
                    continue
                assert not _seg_hits_rect(ax, ay, bx, byy, (r[0] - 2, r[1] - 2, r[2] + 2, r[3] + 2)), ('arrow crosses box', h, k)
        if not h.get('points'):
            A, B = by[h['from']], by[h['to']]
            gap = abs(B['x'] - A['x']) - (A.get('w', 104) + B.get('w', 104)) / 2 if A['y'] == B['y'] else abs(B['y'] - A['y']) - (A.get('h', 40) + B.get('h', 40)) / 2 - rows.get(h['from'] if A['y'] < B['y'] else h['to'], 0) * 23
            if A['x'] == B['x'] or A['y'] == B['y']:
                assert gap >= 38, ('arrow too short', h, gap)


def flow(nodes, hops, current, marks=None, label=None, width=340, height=None, links=None):
    """Architecture flow with numbered hops (see FlowPanel). nodes: pixel centres; hops: [{'n','from','to','reply'?,'note'?,'side'?}]."""
    ns = [h['n'] for h in hops]
    assert ns == list(range(1, len(hops) + 1)), 'hops must be numbered 1..k in order'
    assert 0 <= current <= len(hops)
    if height is None:
        rows = chip_rows(hops)
        height = max(n['y'] + n.get('h', 40) / 2 + (rows.get(n['id'], 0) * 23 + 8 if rows.get(n['id']) else 0) for n in nodes) + 14
    by = {n['id']: n for n in nodes}
    pairs = {}
    for h in hops:
        if h['from'] != h['to'] and not h.get('points'):
            pairs.setdefault(tuple(sorted((h['from'], h['to']))), []).append(h)
    for (a, b), hs in pairs.items():
        if by[a]['y'] == by[b]['y']:
            height = max(height, by[a]['y'] + 8 * len(hs) + 26)
    check_flow(nodes, hops + [dict(l, n=0) for l in (links or [])], width, height)
    p = {'kind': 'flow', 'width': width, 'height': height, 'nodes': nodes, 'hops': hops, 'current': current}
    if links: p['links'] = links
    if marks: p['marks'] = marks
    if label: p['label'] = label
    return p


def H(n, a, b, reply=False, note=None, side=None, points=None):
    """One numbered hop. a == b with note → a numbered chip for work inside that box."""
    h = {'n': n, 'from': a, 'to': b}
    if points: h['points'] = points
    if reply: h['reply'] = True
    if note: h['note'] = note
    if side: h['side'] = side
    return h


def node(id_, label, x, y, shape='box', w=112, h=None):
    n = {'id': id_, 'label': label, 'x': x, 'y': y, 'w': w, 'shape': shape}
    if h: n['h'] = h
    elif shape == 'db': n['h'] = 44
    return n


def play_flow(steps, nodes, hops, label, intro, captions, extras=None, marks=None, width=340):
    """Step 0 is the intro; step n shows hop n and its caption 'n · …'."""
    assert len(captions) == len(hops), (len(captions), len(hops))
    steps.add(intro, flow(nodes, hops, 0, marks, label, width))
    for n, cap in enumerate(captions, 1):
        panels, v = (extras or {}).get(n, ([], {}))
        steps.add(f'{n} · {cap}', flow(nodes, hops, n, marks, label, width), *panels, **v)


def mp(label, entries, marks=None):
    p = {'kind': 'map', 'label': label, 'entries': [[str(k), None if v is None else str(v)] for k, v in entries]}
    if marks: p['marks'] = {str(k): v for k, v in marks.items()}
    return p


def text(label, t):
    return {'kind': 'text', 'label': label, 'text': t if isinstance(t, str) else json.dumps(t)}


def arr(items, marks=None, label=None, pointers=None, indices=True):
    p = {'kind': 'array', 'items': items}
    if marks: p['marks'] = {str(k): v for k, v in marks.items()}
    if label: p['label'] = label
    if pointers: p['pointers'] = [{'name': k, 'index': v} for k, v in pointers.items()]
    if not indices: p['indices'] = False
    return p


def table(label, rows, marks=None):
    """Compact two-column table (a map panel)."""
    return mp(label, rows, marks)


# Re-export the DSA panel helpers (same panel format) for algorithm diagrams.
import sys as _sys
_sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'visuals'))
from vlib import grid, tree_from_level, tree, graph, st, intervals, lst, chain  # noqa: E402,F401


def arch(nodes, links, marks=None, label=None, width=340):
    """Static architecture picture: boxes and plain connections, no numbered hops."""
    return flow(nodes, [], 0, marks, label, width, links=links)


def L_(a, b, dashed=False, points=None):
    l = {'from': a, 'to': b}
    if dashed: l['dashed'] = True
    if points: l['points'] = points
    return l
