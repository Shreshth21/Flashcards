"""Helpers for writing problem content files. Run batches with: python3 scripts/content/<batch>.py"""
import json, os, textwrap

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'content', 'neetcode150', 'problems')

def A(name, idea, time, space, pseudo, java, source='notes', optimal=False, codeBy=None, fixes=None):
    a = {
        'name': name, 'idea': idea, 'time': time, 'space': space,
        'pseudocode': [l for l in textwrap.dedent(pseudo).strip('\n').split('\n')],
        'java': textwrap.dedent(java).strip('\n'),
        'source': source,
    }
    if optimal:
        a['optimal'] = True
    if codeBy:
        a['codeBy'] = codeBy
    if fixes:
        a['fixes'] = fixes
    return a


def apply_your_code(slug, approaches):
    """Swap in Shreshth's own Java from your_code.py and label who wrote each approach's code."""
    from your_code import YOURS, NOTES_LISTED
    mine = YOURS.get(slug, {})
    names = {a['name'] for a in approaches}
    unknown = set(mine) - names
    assert not unknown, f'{slug}: your_code.py names no approach called {sorted(unknown)}'
    for a in approaches:
        if a['name'] in NOTES_LISTED.get(slug, []):
            a['source'] = 'notes'
        y = mine.get(a['name'])
        if y:
            a['java'] = textwrap.dedent(y['java']).strip('\n')
            a['codeBy'] = 'you'
            a['source'] = 'notes'  # your own code counts as yours, even if the app added the approach first
            if y.get('fixes'):
                a['fixes'] = list(y['fixes'])
        else:
            a.setdefault('codeBy', 'claude')

def edge_cases(slug):
    """Edge cases from edges.py (name, io, why); their tests are added to the slug's tests by T."""
    from edges import EDGES
    cases = EDGES.get(slug, [])
    assert len(cases) <= 4, f'{slug}: at most 4 edge cases'
    return [{'name': e['name'], 'io': e['io'], 'why': e['why']} for e in cases]

def P(slug, tags, summary, examples, constraints, pattern, insight, approaches, pitfalls):
    assert sum(1 for a in approaches if a.get('optimal')) == 1, slug
    apply_your_code(slug, approaches)
    data = {
        'slug': slug, 'tags': tags, 'summary': ' '.join(summary.split()),
        'examples': [dict(zip(('input', 'output', 'explanation'), e)) for e in examples],
        'constraints': constraints,
        'pattern': {'names': pattern, 'insight': insight},
        'approaches': approaches, 'pitfalls': pitfalls,
        'edgeCases': edge_cases(slug),
    }
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, slug + '.json')
    # Keep walkthroughs generated separately (visuals live on approaches, matched by name).
    if os.path.exists(path):
        old = json.load(open(path))
        kept = {a['name']: a['visual'] for a in old.get('approaches', []) if 'visual' in a}
        if 'visual' in old:  # legacy: problem-level walkthrough of the optimal approach
            opt = next(a['name'] for a in approaches if a.get('optimal'))
            kept.setdefault(opt, old['visual'])
        for a in approaches:
            if a['name'] in kept:
                a['visual'] = kept[a['name']]
        # Example diagrams under the statement (scripts/content/visuals/examples.py).
        if 'exampleDiagram' in old:
            data['exampleDiagram'] = old['exampleDiagram']
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


TESTS = os.path.join(os.path.dirname(__file__), '..', '..', 'content', 'neetcode150', 'tests')

def T(slug, tests):
    """Example tests run against every approach's Java (see scripts/java/run_tests.py)."""
    from edges import EDGES
    tests = list(tests) + [t for e in EDGES.get(slug, []) for t in e['tests']]
    os.makedirs(TESTS, exist_ok=True)
    with open(os.path.join(TESTS, slug + '.json'), 'w') as f:
        json.dump([list(t) for t in tests], f, indent=1, ensure_ascii=False)
        f.write('\n')
