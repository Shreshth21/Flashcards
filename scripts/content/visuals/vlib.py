"""Helpers for building visual walkthroughs. Each visuals/*.py runs the optimal algorithm on a small
example and records a snapshot per step; save() writes it into the problem's content file."""
import json, os

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'content', 'neetcode150', 'problems')


def arr(items, pointers=None, rng=None, marks=None, bars=False, fill=None, label=None, indices=True):
    p = {'kind': 'array', 'items': list(items)}
    if label: p['label'] = label
    if bars: p['bars'] = True
    if fill is not None: p['fill'] = list(fill)
    if pointers: p['pointers'] = [{'name': k, 'index': v} for k, v in pointers.items() if v is not None]
    if rng is not None: p['range'] = list(rng)
    if marks: p['marks'] = {str(k): v for k, v in marks.items()}
    if not indices: p['indices'] = False
    return p


def mp(label, entries, marks=None):
    p = {'kind': 'map', 'label': label, 'entries': [[str(k), None if v is None else str(v)] for k, v in entries]}
    if marks: p['marks'] = {str(k): v for k, v in marks.items()}
    return p


def st(label, items, marks=None, horizontal=False):
    p = {'kind': 'stack', 'label': label, 'items': [str(x) for x in items]}
    if marks: p['marks'] = {str(k): v for k, v in marks.items()}
    if horizontal: p['horizontal'] = True
    return p


def lst(nodes, order=None, pointers=None, marks=None, label=None):
    """nodes: dict id -> (val, next_id or None)"""
    p = {'kind': 'list', 'nodes': [{'id': i, 'val': str(v), 'next': n} for i, (v, n) in nodes.items()]}
    if order: p['order'] = list(order)
    if label: p['label'] = label
    if pointers: p['pointers'] = [{'name': k, 'node': v} for k, v in pointers.items()]
    if marks: p['marks'] = dict(marks)
    return p


def chain(vals, prefix='n'):
    """Linked list nodes for vals: ids n0..nk."""
    ids = [f'{prefix}{i}' for i in range(len(vals))]
    return {ids[i]: (vals[i], ids[i + 1] if i + 1 < len(ids) else None) for i in range(len(ids))}


def tree_from_level(vals):
    """LeetCode level-order list -> dict id -> {val,left,right}, root id."""
    if not vals or vals[0] is None:
        return {}, None
    nodes = {}
    ids = []
    for i, v in enumerate(vals):
        if v is None:
            ids.append(None)
        else:
            ids.append(f't{i}')
            nodes[f't{i}'] = {'val': v, 'left': None, 'right': None}
    q = [ids[0]]
    i = 1
    while q and i < len(vals):
        cur = q.pop(0)
        for side in ('left', 'right'):
            if i < len(vals):
                if ids[i] is not None:
                    nodes[cur][side] = ids[i]
                    q.append(ids[i])
                i += 1
    return nodes, ids[0]


def tree(nodes, root, marks=None, notes=None, label=None):
    p = {'kind': 'tree', 'root': root,
         'nodes': [{'id': k, 'val': str(v['val']), 'left': v.get('left'), 'right': v.get('right'),
                    **({'children': v['children']} if 'children' in v else {})} for k, v in nodes.items()]}
    if marks: p['marks'] = dict(marks)
    if notes: p['notes'] = {k: str(v) for k, v in notes.items()}
    if label: p['label'] = label
    return p


def grid(cells, marks=None, label=None):
    p = {'kind': 'grid', 'cells': [list(r) for r in cells]}
    if marks: p['marks'] = {f'{r},{c}': m for (r, c), m in marks.items()}
    if label: p['label'] = label
    return p


def text(label, t):
    if isinstance(t, (list, tuple, dict)):
        t = json.dumps(t, ensure_ascii=False, separators=(',', ':'))
    return {'kind': 'text', 'label': label, 'text': str(t)}


class Steps:
    def __init__(self):
        self.steps = []

    def add(self, caption, *panels, **vars):
        s = {'caption': caption, 'panels': [p for p in panels if p]}
        v = {k: ('–' if val is None else val) for k, val in vars.items()}
        if v: s['vars'] = v
        self.steps.append(s)


def save(slug, input_desc, steps, approach=None):
    """Attach a walkthrough to one approach (by name; default: the optimal one)."""
    path = os.path.join(ROOT, slug + '.json')
    data = json.load(open(path))
    data.pop('visual', None)
    names = [a['name'] for a in data['approaches']]
    if approach is None:
        target = next(a for a in data['approaches'] if a.get('optimal'))
    else:
        assert approach in names, f'{slug}: no approach called {approach!r}; have {names}'
        target = data['approaches'][names.index(approach)]
    target['visual'] = {'input': input_desc, 'steps': steps.steps if isinstance(steps, Steps) else steps}
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print(f"{slug} [{target['name']}]: {len(target['visual']['steps'])} steps")


def graph(nodes, edges, marks=None, edge_marks=None, notes=None, directed=False, label=None):
    """nodes: dict id -> (label, x, y); edges: list of (from, to) or (from, to, weight)."""
    p = {'kind': 'graph', 'nodes': [{'id': str(k), 'label': str(v[0]), 'x': v[1], 'y': v[2]} for k, v in nodes.items()],
         'edges': [{'from': str(e[0]), 'to': str(e[1]), **({'w': e[2]} if len(e) > 2 else {})} for e in edges]}
    if directed: p['directed'] = True
    if marks: p['marks'] = {str(k): v for k, v in marks.items()}
    if edge_marks: p['edgeMarks'] = {f'{a}-{b}': v for (a, b), v in edge_marks.items()}
    if notes: p['notes'] = {str(k): str(v) for k, v in notes.items()}
    if label: p['label'] = label
    return p


def intervals(items, marks=None, cursor=None, label=None):
    p = {'kind': 'intervals', 'items': [{'start': a, 'end': b, **({'label': l} if l else {})} for a, b, *rest in items for l in [rest[0] if rest else None]]}
    if marks: p['marks'] = {str(k): v for k, v in marks.items()}
    if cursor is not None: p['cursor'] = cursor
    if label: p['label'] = label
    return p


def heap_tree(values, marks=None, label=None):
    """Draw an array-backed binary heap as a tree (index i has children 2i+1, 2i+2)."""
    nodes = {}
    for i, v in enumerate(values):
        nodes[f'h{i}'] = {'val': v, 'left': f'h{2*i+1}' if 2 * i + 1 < len(values) else None, 'right': f'h{2*i+2}' if 2 * i + 2 < len(values) else None}
    return tree(nodes, 'h0' if values else None, marks={f'h{i}': m for i, m in (marks or {}).items()}, label=label)
