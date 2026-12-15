"""Compile every Java approach in the content and run it against the problem's tests.

Tests live in content/neetcode150/tests/<slug>.json as [[javaExpr, expected], ...].
  * javaExpr is an expression using C (the solution class), or a block of statements that returns a value.
  * expected is compared with H.s(result); a leading "~" ignores order at every level (H.ss),
    a leading "≈" ignores only the order of top-level elements (H.so), e.g. a list of points.
  * an optional third element "big" marks a huge input (e.g. n = −2³¹): only slower, non-optimal approaches
    may time out on it.
Approach code is either the body of a solution class (methods) or a full `class X {...}` (design problems),
which is renamed to C. Usage: python3 scripts/java/run_tests.py [slug ...]
"""
import glob, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', 'content', 'neetcode150')
IMPORTS = 'import java.util.*;\nimport java.util.stream.*;\nimport java.util.function.*;\nimport java.math.BigInteger;\nimport static java.lang.Math.*;\n'

def _parse(s, i=0):
    """Parse H.s-style text ([a,[b,c]]) into nested lists of atom strings."""
    if s[i] == '[':
        out = []; i += 1
        if s[i] == ']': return out, i + 1
        while True:
            v, i = _parse(s, i); out.append(v)
            if s[i] == ',': i += 1; continue
            return out, i + 1
    j = i
    depth = 0
    while j < len(s) and s[j] not in ',]': j += 1
    return s[i:j], j

def _show(v, deep, top=True):
    if isinstance(v, str): return v
    parts = [_show(x, deep, False) if deep else _show(x, False, False) for x in v]
    if deep or top: parts.sort()
    return '[' + ','.join(parts) + ']'

def canon(exp, deep):
    try:
        v, _ = _parse(exp)
        return _show(v, deep)
    except Exception:
        return exp

def class_name(code):
    m = re.match(r'^\s*(?:public\s+)?class\s+(\w+)', code)
    return m.group(1) if m else None

def top_classes(code):
    """Names of top-level classes (declared at column 0)."""
    return re.findall(r'(?m)^(?:public\s+)?class\s+(\w+)', code)

def main():
    only = set(sys.argv[1:])
    files = sorted(glob.glob(os.path.join(ROOT, 'problems', '*.json')))
    jobs = []  # (slug, approach name, class id)
    missing_tests = []
    with tempfile.TemporaryDirectory() as tmp:
        srcs = [os.path.join(HERE, 'H.java')]
        k = 0
        for f in files:
            data = json.load(open(f)); slug = data['slug']
            if only and slug not in only: continue
            tpath = os.path.join(ROOT, 'tests', slug + '.json')
            if not os.path.exists(tpath):
                missing_tests.append(slug); continue
            tests = json.load(open(tpath))
            # The design class is the top-level class every approach declares (e.g. TimeMap).
            tops_all = [set(top_classes(a['java'])) for a in data['approaches'] if class_name(a['java'])]
            common = set.intersection(*tops_all) if tops_all else set()
            design = next(iter(common)) if len(common) == 1 else None
            for a in data['approaches']:
                k += 1; cid = f'C{k}'
                code = a['java']
                name = class_name(code)
                if name:
                    # design problem: the design class becomes cid; helper top-level classes get unique names.
                    tops = top_classes(code)
                    main_cls = design if design in tops else tops[-1]
                    body = code
                    for t in tops:
                        body = re.sub(rf'\b{t}\b', cid if t == main_cls else f'{t}_{cid}', body)
                    sol = body
                else:
                    sol = f'class {cid} {{\n{code}\n}}'
                methods = []
                for i, (expr, exp, *_) in enumerate(tests):
                    e = re.sub(r'\bC\b', cid, expr)
                    block = e if ';' in e.strip().rstrip(';') or e.strip().startswith('{') else f'return {e};'
                    if not block.strip().startswith('{'): block = '{ ' + block + ' }'
                    methods.append(f'  static Object t{i}() throws Exception {block}')
                runner = (f'class T{k} {{\n' + '\n'.join(methods) +
                          f'\n  static Object[] run() throws Exception {{ return new Object[]{{' + ','.join(f'(Callable<Object>) T{k}::t{i}' for i in range(len(tests))) + '}; }\n}\n')
                runner = re.sub(r'(?<![\w.])(ll|tr|a|sa|cg|li|ls|lls|rl|graph|find)\(', r'H.\1(', runner)
                src = IMPORTS + 'import java.util.concurrent.Callable;\n' + sol + '\n' + runner
                path = os.path.join(tmp, f'F{k}.java')
                open(path, 'w').write(src)
                srcs.append(path)
                jobs.append((slug, a['name'], k, tests, a['time'], a.get('optimal', False)))
        # Runner
        lines = ['import java.util.*;', 'import java.util.concurrent.*;', 'public class Main { public static void main(String[] x) throws Exception {',
                 'ExecutorService ex = Executors.newCachedThreadPool(r -> { Thread t = new Thread(r); t.setDaemon(true); return t; });']
        for slug, name, k, tests, tm, _ in jobs:
            lines.append(f'try {{ Object[] cs = T{k}.run(); for (int i = 0; i < cs.length; i++) {{ final Callable<Object> c = (Callable<Object>) cs[i]; String out; '
                         f'try {{ Future<Object> f = ex.submit(c); Object r = f.get(3, TimeUnit.SECONDS); out = H.s(r) + "\\u0001" + H.ss(r) + "\\u0001" + H.so(r); }} '
                         f'catch (TimeoutException e) {{ out = "TIMEOUT\\u0001TIMEOUT\\u0001TIMEOUT"; }} catch (ExecutionException e) {{ out = "EXC " + e.getCause() + "\\u0001"; }} '
                         f'System.out.println("{k}\\u0002" + i + "\\u0002" + out.replace("\\n", " ")); }} }} catch (Throwable e) {{ System.out.println("{k}\\u0002-1\\u0002ERR " + e); }}')
        lines.append('System.exit(0); } }')
        main_path = os.path.join(tmp, 'Main.java'); open(main_path, 'w').write('\n'.join(lines)); srcs.append(main_path)
        out_dir = os.path.join(tmp, 'out'); os.makedirs(out_dir)
        r = subprocess.run(['javac', '-nowarn', '-Xlint:none', '-encoding', 'UTF-8', '-d', out_dir] + srcs, capture_output=True, text=True)
        if r.returncode != 0:
            err = '\n'.join(l for l in r.stderr.splitlines() if 'Picked up' not in l)
            # map file names to problems
            for slug, name, k, *_ in jobs:
                err = err.replace(f'F{k}.java', f'[{slug} / {name}]')
            print(err[:6000]); print('COMPILE FAILED'); sys.exit(1)
        r = subprocess.run(['java', '-Xss64m', '-cp', out_dir, 'Main'], capture_output=True, text=True, timeout=600)
        results = {}
        for line in r.stdout.splitlines():
            parts = line.split('\u0002')
            if len(parts) == 3: results[(int(parts[0]), int(parts[1]))] = parts[2]
        fails = 0; total = 0; slow = 0
        for slug, name, k, tests, tm, opt in jobs:
            if (k, -1) in results:
                fails += 1; print(f'FAIL {slug} / {name}: {results[(k, -1)]}'); continue
            for i, (expr, exp, *flags) in enumerate(tests):
                total += 1
                got = results.get((k, i), 'NO RESULT\u0001')
                plain, unordered, outer = (got.split('\u0001') + ['', ''])[:3]
                ok = (unordered == canon(exp[1:], True)) if exp.startswith('~') else (outer == canon(exp[1:], False)) if exp.startswith('≈') else (plain == exp)
                if not ok and plain == 'TIMEOUT' and (re.search(r'[ⁿᵃᵏᵈ]|\^|!', tm) or ('big' in flags and not opt)):
                    slow += 1; continue
                if not ok:
                    fails += 1
                    print(f'FAIL {slug} / {name} / test {i}: expected {exp} got {plain}')
        print(f'{total - fails - slow}/{total} test runs passed across {len(jobs)} approaches' + (f' ({slow} big inputs too slow for brute-force approaches, as expected).' if slow else '.'))
        if missing_tests: print('No tests yet for:', ', '.join(missing_tests))
        sys.exit(1 if fails else 0)

main()
