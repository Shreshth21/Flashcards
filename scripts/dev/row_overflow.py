#!/usr/bin/env python3
"""
Dev check: a long label on any button that sits in a row must wrap inside the row, never push the
row past the screen. Opens the main screens at 320 px, finds every button-looking element whose
parent lays out as a row (Button / ButtonLink / Chip beside a title, in a header, a chips row or a
sheet footer), gives it a long label one at a time, and fails if the page or the row overflows.

    npm run build && npm run check:overflow           # serves dist/ with vite preview on :4319
    python3 scripts/dev/row_overflow.py --url http://localhost:5173   # against a running server

Needs Python Playwright and Chrome (CHROME=/usr/bin/google-chrome by default). Not part of CI.
"""
import argparse, os, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LONG = 'A much longer label than this button was ever designed to hold'

# (name, path, deck, action before measuring)
PAGES = [
    ('revise', '/', 'neetcode150', None),
    ('practice', '/practice', 'neetcode150', None),
    ('browse', '/browse', 'neetcode150', None),
    ('browse-patterns', '/browse?view=patterns', 'neetcode150', None),
    ('browse-sd', '/browse', 'system-design', None),
    ('browse-sd-blocks', '/browse?view=blocks', 'system-design', None),
    ('stats', '/stats', 'neetcode150', None),
    ('settings', '/settings', 'neetcode150', None),
    ('problem', '/p/two-sum', 'neetcode150', None),
    ('pattern', '/pattern/two-pointers', 'neetcode150', None),
    ('chapter', '/sd/consistent-hashing', 'system-design', None),
    ('chapter-cards', '/sd/consistent-hashing?tab=cards', 'system-design', None),
    ('drill-setup', '/practice/patterns', 'neetcode150', None),
    ('estimation-setup', '/practice/estimation', 'neetcode150', None),
    ('import', '/import', 'neetcode150', None),
    ('sheet-filters', '/browse', 'neetcode150', 'button[aria-label^="Filters"]'),
    ('sheet-confirm', '/browse', 'neetcode150', 'button:has-text("Mark all solved")'),
]

# Some progress, so rows that only show with data (misses, stats, solved headers) are on screen too.
SEED = r'''async () => {
  const open = () => new Promise((res, rej) => { const r = indexedDB.open('flashcards'); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error) })
  let db = await open()
  for (let i = 0; i < 20 && !db.objectStoreNames.contains('cards'); i++) { db.close(); await new Promise((r) => setTimeout(r, 250)); db = await open() }
  const now = Date.now(), DAY = 864e5
  const fsrs = (due, reps) => ({ due: now + due * DAY, stability: 3, difficulty: 5, elapsed_days: 2, scheduled_days: 3, learning_steps: 0, reps, lapses: 0, state: 2, last_review: now - DAY })
  const dsa = ['contains-duplicate', 'valid-anagram', 'two-sum', 'group-anagrams', 'top-k-frequent-elements', 'valid-palindrome', 'two-integer-sum-ii', '3sum', 'best-time-to-buy-and-sell-stock', 'valid-parentheses', 'binary-search', 'reverse-linked-list']
  const sd = ['consistent-hashing', 'consistent-hashing/c01', 'consistent-hashing/c02', 'consistent-hashing/c03']
  const cards = [
    ...dsa.map((slug, i) => ({ key: `neetcode150:${slug}`, deck: 'neetcode150', slug, solved: true, solvedAt: now - 10 * DAY, solveQuality: 'solo', fsrs: fsrs(i % 3 - 1, 2), lastRating: i % 4 ? 'good' : 'again', updatedAt: now - DAY })),
    ...sd.map((slug) => ({ key: `system-design:${slug}`, deck: 'system-design', slug, solved: true, solvedAt: now - 5 * DAY, fsrs: fsrs(-1, 1), lastRating: 'good', updatedAt: now - DAY })),
  ]
  const reviews = [...dsa, ...dsa].map((slug, i) => ({ id: `dev${i}`, deck: 'neetcode150', slug, rating: i % 4 ? 'good' : 'again', reviewedAt: now - (i % 6) * DAY, day: new Date(now - (i % 6) * DAY).toISOString().slice(0, 10), durationMs: 40000, sessionId: 'dev' }))
  const put = (store, rows) => new Promise((res, rej) => { const tx = db.transaction(store, 'readwrite'); rows.forEach((r) => tx.objectStore(store).put(r)); tx.oncomplete = res; tx.onerror = () => rej(tx.error) })
  await put('cards', cards)
  await put('reviews', reviews)
  db.close()
}'''

# Marks every button-looking element in a flex row, then for each one: long label, measure, restore.
PROBE = r'''(LONG) => {
  const vw = document.documentElement.clientWidth
  const isButton = (el) => /\brounded-(control|full)\b/.test(el.className) && /\bmin-h-(8|9|11|13)\b/.test(el.className)
  // The row a button sits in: the nearest ancestor (up to 3 levels, through slot wrappers) that lays
  // out its children side by side and holds something besides this button.
  const rowOf = (el) => {
    let child = el
    for (let p = el.parentElement, i = 0; p && i < 3; child = p, p = p.parentElement, i++) {
      const cs = getComputedStyle(p)
      const sideBySide = (cs.display.includes('flex') && cs.flexDirection.startsWith('row')) || cs.display.includes('grid')
      if (sideBySide && p.children.length > 1) return p
      if (sideBySide && cs.flexWrap === 'wrap') return p
    }
    return null
  }
  const visible = (el) => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden'
  const scope = document.querySelector('[role=dialog]') ?? document
  const targets = [...scope.querySelectorAll('button, a')].filter((el) => isButton(el) && rowOf(el) && visible(el))
  const label = (el) => [...el.childNodes].find((n) => n.nodeType === 3 && n.textContent.trim()) ?? [...el.querySelectorAll('span')].find((s) => s.children.length === 0 && s.textContent.trim())
  const fails = []
  let tried = 0
  for (const el of targets) {
    const node = label(el)
    if (!node) continue
    tried++
    const old = node.textContent
    node.textContent = LONG
    const row = rowOf(el)
    const r = el.getBoundingClientRect(), pr = row.getBoundingClientRect()
    const pageW = document.documentElement.scrollWidth
    const problems = []
    if (pageW > vw + 0.5) problems.push(`page ${pageW}px wide`)
    // A ghost button may bleed past the row by its own negative margin (-mr-3), never further.
    const cs = getComputedStyle(el)
    const bleedR = Math.max(0, -parseFloat(cs.marginRight)), bleedL = Math.max(0, -parseFloat(cs.marginLeft))
    if (r.right > pr.right + bleedR + 0.5 || r.left < pr.left - bleedL - 0.5) problems.push(`button ${Math.round(r.left)}..${Math.round(r.right)} outside row ${Math.round(pr.left)}..${Math.round(pr.right)}`)
    if (r.right > vw + 0.5) problems.push(`button ends at ${Math.round(r.right)} > ${vw}`)
    if (el.scrollWidth > el.clientWidth + 1) problems.push(`label overflows the button (${el.scrollWidth} > ${el.clientWidth})`)
    // The text beside the button keeps room: nothing in the row overlaps the button or is squeezed out.
    for (const sib of row.children) {
      if (sib.contains(el) || !visible(sib)) continue
      const sr = sib.getBoundingClientRect()
      const overlap = Math.min(sr.right, r.right) - Math.max(sr.left, r.left) > 0.5 && Math.min(sr.bottom, r.bottom) - Math.max(sr.top, r.top) > 0.5
      if (overlap) problems.push(`overlaps "${sib.textContent.trim().slice(0, 20)}"`)
      if (sib.textContent.trim() && sr.width < 1) problems.push(`"${sib.textContent.trim().slice(0, 20)}" squeezed to 0`)
      if (sib.scrollWidth > sib.clientWidth + 1 && getComputedStyle(sib).overflowX === 'visible' && sib.clientWidth > 0) problems.push(`"${sib.textContent.trim().slice(0, 20)}" overflows its box`)
    }
    if (problems.length) fails.push(`"${old.trim().slice(0, 40)}": ${problems.join('; ')}`)
    node.textContent = old
  }
  return { tried, fails }
}'''


def serve():
    port = 4319
    proc = subprocess.Popen(['npx', 'vite', 'preview', '--port', str(port), '--strictPort', '--bypass-lock'], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f'http://localhost:{port}'
    for _ in range(60):
        try:
            urllib.request.urlopen(url, timeout=1)
            return proc, url
        except Exception:
            time.sleep(0.5)
    proc.kill()
    sys.exit('vite preview did not start (run npm run build first)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url')
    ap.add_argument('--width', type=int, default=320)
    args = ap.parse_args()
    proc, url = (None, args.url) if args.url else serve()
    failed = 0
    total = 0
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
            ctx = b.new_context(viewport={'width': args.width, 'height': 740}, is_mobile=True, has_touch=True, service_workers='block')
            pg = ctx.new_page()
            pg.goto(url + '/settings')
            pg.wait_for_timeout(1000)
            pg.evaluate(SEED)
            for name, path, deck, action in PAGES:
                pg.goto(url + '/settings')
                pg.evaluate(f"localStorage.setItem('flashcards.deck', '{deck}')")
                pg.goto(url + path)
                pg.wait_for_timeout(1200)
                if action:
                    pg.locator(action).first.click()
                    pg.wait_for_timeout(500)
                res = pg.evaluate(PROBE, LONG)
                total += res['tried']
                status = 'ok' if not res['fails'] else 'FAIL'
                print(f'{status:4} {name}: {res["tried"]} row buttons')
                for f in res['fails']:
                    print(f'       {f}')
                failed += len(res['fails'])
            b.close()
    finally:
        if proc:
            proc.terminate()
    print(f'{total} row buttons checked at {args.width}px, {failed} overflow')
    sys.exit(1 if failed or total == 0 else 0)


if __name__ == '__main__':
    main()
