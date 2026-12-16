"""
Helpers for the Tech deck (Java and Spring to DevOps, networks, operating systems and AI): building cards and
topics, checking them, and writing content/tech/catalog.json and content/tech/chapters/<slug>.json.

Each topic ("chapter") has:
  - an overview: the whole topic at one glance (stored as the recap),
  - a cheat sheet: one line per term,
  - cards: a short question, a crisp answer, optional bullets and a small snippet when the code is the point.

Every card carries the kinds of company that ask it most (co='PFS': Product, Fintech/banks, Service) and,
where it matters, the Java version (v='Java 8' | 'Java 17+' | 'Java 21').
"""
import json
import os
import re
import textwrap

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'content', 'tech')

GROUPS = ['Java', 'Spring', 'SQL', 'DBMS', 'JavaScript', 'React', 'Next.js', 'Postgres', 'MongoDB', 'Microservices', 'Redis', 'DevOps', 'Networks', 'Operating systems', 'AI']
COMPANY = {'P': 'product', 'F': 'fintech', 'S': 'service'}
VERSIONS = {'Java 8', 'Java 17+', 'Java 21'}
LANGS = {'java', 'sql', 'ts'}


def card(q, a, *, b=None, code=None, lang='java', v=None, co=None, fu=None):
    """One Q → A card. `code` is dedented; `co` overrides the topic's default company types."""
    c = {'q': q, 'a': a}
    if b:
        c['bullets'] = list(b)
    if code:
        c['code'] = {'lang': lang, 'code': textwrap.dedent(code).strip('\n')}
    if v:
        c['tags'] = [v] if isinstance(v, str) else list(v)
    if co:
        c['co'] = co
    if fu:
        c['followUp'] = {'q': fu[0], 'a': fu[1]}
    return c


def topic(slug, title, group, blurb, co, overview, cheat, cards, lessons=None):
    """A topic. `lessons` is [(title, url)]: where to learn it in full. `overview` is [(heading, [bullets])]; `cheat` is [(term, line)]; `co` the default company types."""
    return {'slug': slug, 'title': title, 'group': group, 'blurb': blurb, 'co': co, 'overview': overview, 'cheat': cheat, 'cards': cards, 'lessons': lessons or []}


def _words(t):
    return len(re.findall(r'\w+', t))


def build(topics):
    """Check every topic and write the catalog and one JSON file per topic."""
    os.makedirs(os.path.join(OUT, 'chapters'), exist_ok=True)
    slugs = [t['slug'] for t in topics]
    assert len(slugs) == len(set(slugs)), 'duplicate topic slugs'
    # Stale files from renamed topics would still load: start clean.
    for f in os.listdir(os.path.join(OUT, 'chapters')):
        if f.endswith('.json') and f[:-5] not in slugs:
            os.remove(os.path.join(OUT, 'chapters', f))
    catalog = []
    total = 0
    for n, t in enumerate(topics, 1):
        assert t['group'] in GROUPS, t['slug']
        cards = []
        seen = set()
        for i, c in enumerate(t['cards'], 1):
            assert c['q'] not in seen, f"{t['slug']}: duplicate question {c['q']}"
            seen.add(c['q'])
            co = c.pop('co', None) or t['co']
            assert co and set(co) <= set(COMPANY), (t['slug'], c['q'], co)
            out = {'id': f'c{i:02d}', 'q': c['q'], 'a': c['a']}
            for k in ('bullets', 'code', 'tags', 'followUp'):
                if k in c:
                    out[k] = c[k]
            for tag in out.get('tags', []):
                assert tag in VERSIONS, (t['slug'], tag)
            if 'code' in out:
                assert out['code']['lang'] in LANGS
                assert len(out['code']['code'].splitlines()) <= 24, f"{t['slug']}: snippet too long: {c['q']}"
            out['companies'] = [COMPANY[k] for k in 'PFS' if k in co]
            cards.append(out)
        recap = [{'heading': h, 'bullets': list(b)} for h, b in t['overview']]
        cheat = [{'k': k, 'v': v} for k, v in t['cheat']]
        words = sum(_words(x) for _, b in t['overview'] for x in b) + sum(_words(k) + _words(v) for k, v in t['cheat'])
        data = {
            'slug': t['slug'],
            'title': t['title'],
            'kind': 'concept',
            'group': t['group'],
            'blurb': t['blurb'],
            'readMinutes': max(2, round(words / 180)),
            'recap': recap,
            'cheat': cheat,
            'cards': cards,
            'diagrams': [],
        }
        if t['lessons']:
            data['lessons'] = [{'title': a, 'url': u} for a, u in t['lessons']]
        with open(os.path.join(OUT, 'chapters', t['slug'] + '.json'), 'w') as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
            f.write('\n')
        catalog.append({'slug': t['slug'], 'title': t['title'], 'number': n, 'kind': 'concept', 'group': t['group']})
        total += len(cards)
        print(f"{t['group']:9} {t['slug']:26} {len(cards):3} cards, {len(cheat):2} cheat lines")
    with open(os.path.join(OUT, 'catalog.json'), 'w') as f:
        json.dump({'deck': 'tech', 'chapters': catalog}, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f'{len(topics)} topics, {total} cards')


def sf(*args, **kw):
    """A card asked at both service companies and fintech/banks (in a topic that defaults to one of them)."""
    return card(*args, co='SF', **kw)
