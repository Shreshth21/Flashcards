import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { IconBack, IconCheck, IconDevice } from '../components/icons'
import { Card, Page } from '../components/ui'
import { categories, problemBySlug, problems } from '../content'
import { markSolvedBulk } from '../data/actions'
import { useCards, useSettings } from '../data/hooks'

/**
 * Script the user runs in the browser console on leetcode.com (logged in). It asks LeetCode,
 * from LeetCode's own page, whether each NeetCode 150 problem is accepted, then copies the
 * solved slugs to the clipboard. Nothing is sent anywhere else.
 */
export function buildScript(): string {
  const slugs = JSON.stringify(problems.map((p) => p.slug))
  return `(async () => {
  const slugs = ${slugs};
  const q = 'query($s:String!){question(titleSlug:$s){status}}';
  const solved = [];
  for (let i = 0; i < slugs.length; i++) {
    const r = await fetch('/graphql', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ query: q, variables: { s: slugs[i] } }) });
    const d = await r.json();
    if (d?.data?.question?.status === 'ac') solved.push(slugs[i]);
    if ((i + 1) % 25 === 0) console.log('Checked ' + (i + 1) + ' / ' + slugs.length);
  }
  const out = JSON.stringify({ flashcardsImport: 1, solved });
  try { copy(out); console.log('Copied ' + solved.length + ' solved problems to the clipboard. Paste them into the Flashcards import page.'); }
  catch { console.log('Copy this line and paste it into the Flashcards import page:'); console.log(out); }
})();`
}

/** Pull known problem slugs out of whatever was pasted (the script's JSON, or a plain list). */
export function parseImport(text: string): string[] {
  const found = new Set<string>()
  try {
    const data = JSON.parse(text)
    const list: unknown = Array.isArray(data) ? data : data?.solved
    if (Array.isArray(list)) for (const s of list) if (typeof s === 'string' && problemBySlug.has(s)) found.add(s)
  } catch {
    for (const token of text.toLowerCase().match(/[a-z0-9]+(?:-[a-z0-9]+)*/g) ?? []) if (problemBySlug.has(token)) found.add(token)
  }
  return problems.filter((p) => found.has(p.slug)).map((p) => p.slug)
}

const STEPS = [
  'On a laptop, open leetcode.com in Chrome (or Edge) and make sure you are logged in.',
  'Open the browser console: F12 on Windows/Linux, Cmd + Option + J on a Mac, then pick the Console tab.',
  'Copy the script with the Copy script button on this page and paste it into the console. If the browser blocks pasting, type allow pasting, press Enter, and paste again.',
  'Press Enter and wait about a minute while it checks all 150 problems. When it finishes it copies the result to your clipboard.',
  'Come back to this page, paste the result into the box, and click Mark as solved.',
]

export default function Import() {
  const cards = useCards()
  const settings = useSettings()
  const [text, setText] = useState('')
  const [copied, setCopied] = useState(false)
  const [done, setDone] = useState<number | null>(null)
  const [busy, setBusy] = useState(false)
  const script = useMemo(buildScript, [])

  const found = useMemo(() => parseImport(text), [text])
  const fresh = found.filter((s) => !cards?.get(s)?.solved)
  const days = Math.max(1, Math.ceil(fresh.length / Math.max(1, settings.cardsPerDay)))
  const byCat = categories
    .map((c) => ({ c, n: found.filter((s) => problemBySlug.get(s)?.category === c.id).length }))
    .filter((x) => x.n > 0)

  const copyScript = async () => {
    try {
      await navigator.clipboard.writeText(script)
      setCopied(true)
      setTimeout(() => setCopied(false), 2500)
    } catch {
      setCopied(false)
    }
  }

  const apply = async () => {
    setBusy(true)
    await markSolvedBulk(fresh)
    setBusy(false)
    setDone(fresh.length)
    setText('')
  }

  return (
    <Page width="medium" className="gap-4">
      <div className="flex items-center gap-3">
        <Link to="/settings" aria-label="Back to Settings" className="flex h-11 w-11 items-center justify-center rounded-full bg-surface text-ink-2 hover:bg-surface-2">
          <IconBack size={20} />
        </Link>
        <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">Import from LeetCode</h1>
      </div>

      <p className="m-0 text-[15px] leading-relaxed text-ink-2">
        Marks every NeetCode 150 problem you've already solved on LeetCode. A small script checks your account from LeetCode's own page, so your
        login never leaves LeetCode. Problems you've solved outside the NeetCode 150 are ignored.
      </p>

      <div className="flex items-start gap-3 rounded-2xl border border-[#4A3A1A] bg-[#2A2113] p-4 text-sm leading-relaxed text-[#F3D9A8] md:hidden">
        <IconDevice size={20} className="mt-0.5 flex-none text-medium" />
        <span>
          <b>You need a laptop for this.</b> Phone browsers don't have a console to run the script. Open this page on a laptop (Settings → Import
          from LeetCode), or use <b>Mark all solved</b> on each category in Browse for now.
        </span>
      </div>

      <Card className="flex flex-col gap-3">
        <h2 className="m-0 text-[17px] font-semibold">How it works</h2>
        <ol className="m-0 flex list-none flex-col gap-3 p-0">
          {STEPS.map((s, i) => (
            <li key={i} className="flex gap-3 text-sm leading-relaxed text-ink-2">
              <span className="flex h-6 w-6 flex-none items-center justify-center rounded-full bg-accent-soft font-mono text-xs font-semibold text-accent">
                {i + 1}
              </span>
              <span>{s}</span>
            </li>
          ))}
        </ol>
      </Card>

      <div className="hidden flex-col gap-4 md:flex">
        <Card className="flex flex-col gap-3">
          <div className="flex items-center justify-between gap-3">
            <h2 className="m-0 text-[17px] font-semibold">Script</h2>
            <button
              type="button"
              onClick={copyScript}
              className="flex h-10 items-center gap-2 rounded-xl bg-accent px-4 text-sm font-semibold text-bg transition hover:brightness-110"
            >
              {copied ? (
                <>
                  <IconCheck size={16} strokeWidth={2.6} /> Copied
                </>
              ) : (
                'Copy script'
              )}
            </button>
          </div>
          <pre className="code-block m-0 max-h-40 rounded-xl border border-line bg-bg px-3.5 py-3 font-mono text-xs leading-relaxed text-muted">
            {script}
          </pre>
        </Card>

        <Card className="flex flex-col gap-3">
          <label htmlFor="import-paste" className="text-[17px] font-semibold">
            Paste the result
          </label>
          <textarea
            id="import-paste"
            value={text}
            onChange={(e) => {
              setText(e.target.value)
              setDone(null)
            }}
            rows={4}
            placeholder='{"flashcardsImport":1,"solved":["contains-duplicate","valid-anagram", …]}'
            className="w-full resize-y rounded-xl border border-line-2 bg-bg p-3 font-mono text-xs text-ink outline-none focus:border-accent"
          />

          {done !== null && (
            <p role="status" className="m-0 flex items-center gap-2 text-sm text-easy">
              <IconCheck size={16} strokeWidth={2.6} />
              {done === 0 ? 'Everything was already marked as solved.' : `Marked ${done} problem${done === 1 ? '' : 's'} as solved.`}{' '}
              <Link to="/" className="font-semibold text-accent hover:underline">
                Go to Today
              </Link>
            </p>
          )}

          {text.trim() && found.length === 0 && (
            <p className="m-0 text-sm text-hard">No NeetCode 150 problems found in that text. Paste exactly what the script copied.</p>
          )}

          {found.length > 0 && (
            <div className="flex flex-col gap-3">
              <p className="m-0 text-sm text-ink-2">
                Found <b className="text-ink">{found.length}</b> solved NeetCode problems
                {fresh.length < found.length && <> ({found.length - fresh.length} already marked)</>}.
                {fresh.length > 0 && (
                  <>
                    {' '}
                    Their first reviews will be spread over about <b className="text-ink">{days} day{days === 1 ? '' : 's'}</b> at {settings.cardsPerDay} cards a day.
                  </>
                )}
              </p>
              <div className="flex flex-wrap gap-1.5">
                {byCat.map(({ c, n }) => (
                  <span key={c.id} className="rounded-full bg-surface-2 px-2.5 py-1 text-xs text-ink-2">
                    {c.name} {n}/{c.count}
                  </span>
                ))}
              </div>
              <button
                type="button"
                onClick={apply}
                disabled={busy || fresh.length === 0}
                className="h-12 rounded-xl bg-accent font-semibold text-bg transition hover:brightness-110 disabled:opacity-40"
              >
                {busy ? 'Marking…' : fresh.length === 0 ? 'Nothing new to mark' : `Mark ${fresh.length} as solved`}
              </button>
            </div>
          )}
        </Card>
      </div>
    </Page>
  )
}
