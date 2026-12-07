"""Helpers for writing problem content files. Run batches with: python3 scripts/content/<batch>.py"""
import json, os, textwrap

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'content', 'neetcode150', 'problems')

def A(name, idea, time, space, pseudo, java, source='notes', optimal=False):
    a = {
        'name': name, 'idea': idea, 'time': time, 'space': space,
        'pseudocode': [l for l in textwrap.dedent(pseudo).strip('\n').split('\n')],
        'java': textwrap.dedent(java).strip('\n'),
        'source': source,
    }
    if optimal:
        a['optimal'] = True
    return a

def P(slug, tags, summary, examples, constraints, pattern, insight, approaches, pitfalls):
    assert sum(1 for a in approaches if a.get('optimal')) == 1, slug
    data = {
        'slug': slug, 'tags': tags, 'summary': ' '.join(summary.split()),
        'examples': [dict(zip(('input', 'output', 'explanation'), e)) for e in examples],
        'constraints': constraints,
        'pattern': {'names': pattern, 'insight': insight},
        'approaches': approaches, 'pitfalls': pitfalls,
    }
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, slug + '.json')
    # Keep a visual walkthrough generated separately (scripts/content/visuals).
    if os.path.exists(path):
        old = json.load(open(path))
        if 'visual' in old:
            data['visual'] = old['visual']
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


TESTS = os.path.join(os.path.dirname(__file__), '..', '..', 'content', 'neetcode150', 'tests')

def T(slug, tests):
    """Example tests run against every approach's Java (see scripts/java/run_tests.py)."""
    os.makedirs(TESTS, exist_ok=True)
    with open(os.path.join(TESTS, slug + '.json'), 'w') as f:
        json.dump([list(t) for t in tests], f, indent=1, ensure_ascii=False)
        f.write('\n')
