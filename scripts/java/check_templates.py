"""Compile every pattern template's Java skeleton (content/patterns/templates/*.json).

Each skeleton is wrapped in its own class next to the shared ListNode / TreeNode helpers,
so it must compile on its own. Run: python3 scripts/java/check_templates.py
"""
import glob, json, os, re, subprocess, sys, tempfile

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
HELPERS = os.path.join(os.path.dirname(__file__), 'H.java')
IMPORTS = 'import java.util.*;\nimport java.util.function.*;\n'


def main():
    files = sorted(glob.glob(os.path.join(ROOT, 'content', 'patterns', 'templates', '*.json')))
    with tempfile.TemporaryDirectory() as tmp:
        srcs = []
        h = open(HELPERS).read()
        open(os.path.join(tmp, 'H.java'), 'w').write(h)
        srcs.append(os.path.join(tmp, 'H.java'))
        for f in files:
            t = json.load(open(f))
            name = 'Tpl_' + re.sub(r'\W', '_', t['id'])
            body = t['java']
            # Nested helper classes (e.g. TrieNode) become static nested classes.
            body = re.sub(r'^class ', 'static class ', body, flags=re.M)
            src = f'{IMPORTS}\nclass {name} {{\n{body}\n}}\n'
            p = os.path.join(tmp, name + '.java')
            open(p, 'w').write(src)
            srcs.append(p)
        r = subprocess.run(['javac', '-nowarn', '-Xlint:none', '-encoding', 'UTF-8', '-d', tmp] + srcs, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout + r.stderr)
            sys.exit(1)
    print(f'{len(files)}/{len(files)} pattern skeletons compile.')


if __name__ == '__main__':
    main()
