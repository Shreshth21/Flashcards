"""Compile every Java snippet in the content files (syntax + types). Usage: python3 scripts/check-java.py"""
import json, glob, os, subprocess, tempfile, re

HEADER = 'import java.util.*;\nimport java.math.BigInteger;\n'
DEFS = '''
class ListNode { int val; ListNode next; ListNode() {} ListNode(int v) { val = v; } ListNode(int v, ListNode n) { val = v; next = n; } }
class TreeNode { int val; TreeNode left, right; TreeNode() {} TreeNode(int v) { val = v; } }
class Node { int val; Node next, random; Node(int v) { val = v; } }
'''
root = os.path.join(os.path.dirname(__file__), '..', 'content', 'neetcode150', 'problems')
failures = 0
with tempfile.TemporaryDirectory() as tmp:
    open(os.path.join(tmp, 'Defs.java'), 'w').write(DEFS)
    for f in sorted(glob.glob(os.path.join(root, '*.json'))):
        data = json.load(open(f))
        for i, a in enumerate(data['approaches']):
            code = a['java']
            name = f"S{abs(hash(data['slug'] + str(i))) % 10**9}"
            if re.match(r'^\s*class\s', code):
                m = re.match(r'^\s*class\s+(\w+)', code)
                body = code.replace(f'class {m.group(1)}', f'class {name}', 1)
                body = re.sub(rf'\b{m.group(1)}\s*\(', f'{name}(', body)
                src = HEADER + body
            else:
                src = HEADER + f'class {name} {{\n{code}\n}}\n'
            d = os.path.join(tmp, name)
            os.makedirs(d)
            open(os.path.join(d, f'{name}.java'), 'w').write(src)
            r = subprocess.run(['javac', '-d', d, '-cp', tmp, os.path.join(d, f'{name}.java'), os.path.join(tmp, 'Defs.java')], capture_output=True, text=True)
            if r.returncode != 0:
                failures += 1
                print(f"FAIL {data['slug']} / {a['name']}\n{r.stderr[:1200]}")
print('failures:', failures)
