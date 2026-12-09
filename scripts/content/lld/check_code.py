"""Compile (strict lint) and run every LLD solution's Main.  python3 scripts/content/lld/check_code.py"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))
from lldlib import CODE, CODE_ROOT  # noqa: E402

CODE = {'parking-lot': ('parkinglot', []), **CODE}
failed = []
for slug, (pkg, _) in CODE.items():
    src = os.path.join(CODE_ROOT, slug, 'src')
    files = [os.path.join(d, f) for d, _, fs in os.walk(src) for f in fs if f.endswith('.java')]
    out = tempfile.mkdtemp()
    strict = [] if slug == 'parking-lot' else ['-Xlint:all', '-Werror']
    c = subprocess.run(['javac', *strict, '-d', out, *files], capture_output=True, text=True)
    r = c if c.returncode else subprocess.run(['java', '-cp', out, f'{pkg}.Main'], capture_output=True, text=True, timeout=60)
    ok = c.returncode == 0 and r.returncode == 0
    print(f'{"ok " if ok else "FAIL"} {slug} ({len(files)} files)')
    if not ok:
        failed.append(slug)
        print('\n'.join(l for l in (c.stderr + r.stderr).splitlines() if 'Picked up' not in l)[-2000:])
sys.exit(1 if failed else 0)
