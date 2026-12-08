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
    {'slug': 'consistent-hashing', 'title': 'Consistent Hashing', 'number': 5, 'kind': 'concept'},
    {'slug': 'url-shortener', 'title': 'Design a URL Shortener', 'number': 8, 'kind': 'design'},
]


def write_catalog():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'catalog.json'), 'w') as f:
        json.dump({'deck': 'system-design', 'chapters': CATALOG}, f, indent=1, ensure_ascii=False)
        f.write('\n')


def save_chapter(ch):
    entry = next(c for c in CATALOG if c['slug'] == ch['slug'])
    assert ch['title'] == entry['title'] and ch['kind'] == entry['kind']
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


def flow(nodes, hops, current, marks=None, label=None, width=340, height=None):
    """Architecture flow with numbered hops (see FlowPanel). nodes: pixel centres; hops: [{'n','from','to','reply'?,'note'?,'side'?}]."""
    ns = [h['n'] for h in hops]
    assert ns == list(range(1, len(hops) + 1)), 'hops must be numbered 1..k in order'
    assert 0 <= current <= len(hops)
    if height is None:
        height = max(n['y'] + n.get('h', 40) / 2 for n in nodes) + (34 if any(h['from'] == h['to'] for h in hops) else 14)
    p = {'kind': 'flow', 'width': width, 'height': height, 'nodes': nodes, 'hops': hops, 'current': current}
    if marks: p['marks'] = marks
    if label: p['label'] = label
    return p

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
