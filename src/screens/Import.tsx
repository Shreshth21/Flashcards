import { useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { IconCheck, IconDevice } from '../components/icons'
import { Badge, Button, Card, CardHeader, Page, PageHeader } from '../components/ui'
import { categories, problemBySlug } from '../content'
import { markSolvedBulk } from '../data/actions'
import { useCards, useSettings } from '../data/hooks'
import { buildScript, parseImport } from '../data/leetcodeImport'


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
  const navigate = useNavigate()
  const [text, setText] = useState('')
  const [copied, setCopied] = useState(false)
  const [done, setDone] = useState<number | null>(null)
  const [busy, setBusy] = useState(false)
  const script = useMemo(() => buildScript(), [])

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
    await markSolvedBulk(fresh, Date.now(), 'import')
    setBusy(false)
    setDone(fresh.length)
    setText('')
  }

  return (
    <Page width="medium">
      <PageHeader mode="detail" title="Import from LeetCode" onBack={() => navigate('/settings')} backLabel="Back to Settings" />

      <p className="text-body text-text-2">
        Marks every NeetCode 150 problem you've already solved on LeetCode. A small script checks your account from LeetCode's own page, so your
        login never leaves LeetCode. Problems you've solved outside the NeetCode 150 are ignored.
      </p>

      <div className="flex items-start gap-3 rounded-card bg-warning-soft p-4 text-body text-on-warning-soft md:hidden">
        <IconDevice size={20} className="mt-0.5 flex-none text-warning" />
        <span>
          <b>You need a laptop for this.</b> Phone browsers don't have a console to run the script. Open this page on a laptop (Settings → Import
          from LeetCode), or use <b>Mark all solved</b> on each category in Browse for now.
        </span>
      </div>

      <Card className="flex flex-col gap-3">
        <CardHeader title="How it works" />
        <ol className="flex list-none flex-col gap-3">
          {STEPS.map((s, i) => (
            <li key={i} className="flex gap-3 text-body text-text-2">
              <span className="flex h-6 w-6 flex-none items-center justify-center rounded-full bg-accent-soft text-micro text-on-accent-soft tabular-nums">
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
            <h2 className="text-heading text-text">Script</h2>
            <Button size="sm" onClick={copyScript}>
              {copied ? (
                <>
                  <IconCheck size={16} strokeWidth={2.6} /> Copied
                </>
              ) : (
                'Copy script'
              )}
            </Button>
          </div>
          <pre className="code-block max-h-40 rounded-control border border-border bg-inset p-3 font-mono text-small text-text-muted">
            {script}
          </pre>
        </Card>

        <Card className="flex flex-col gap-3">
          <label htmlFor="import-paste" className="text-heading text-text">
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
            className="w-full resize-y rounded-control border border-border-strong bg-inset p-3 font-mono text-small text-text outline-none placeholder:text-text-muted focus:border-accent"
          />

          {done !== null && (
            <p role="status" className="flex items-center gap-2 text-body text-success">
              <IconCheck size={16} strokeWidth={2.6} />
              {done === 0 ? 'Everything was already marked as solved.' : `Marked ${done} problem${done === 1 ? '' : 's'} as solved.`}{' '}
              <Link to="/" className="font-semibold text-accent hover:underline">
                Go to Today
              </Link>
            </p>
          )}

          {text.trim() && found.length === 0 && (
            <p className="text-body text-danger">No NeetCode 150 problems found in that text. Paste exactly what the script copied.</p>
          )}

          {found.length > 0 && (
            <div className="flex flex-col gap-3">
              <p className="text-body text-text-2">
                Found <b className="text-text">{found.length}</b> solved NeetCode problems
                {fresh.length < found.length && <> ({found.length - fresh.length} already marked)</>}.
                {fresh.length > 0 && (
                  <>
                    {' '}
                    Their first reviews will be spread over about <b className="text-text">{days} day{days === 1 ? '' : 's'}</b> at {settings.cardsPerDay} cards a day.
                  </>
                )}
              </p>
              <div className="flex flex-wrap gap-2">
                {byCat.map(({ c, n }) => (
                  <Badge key={c.id}>
                    {c.name} {n}/{c.count}
                  </Badge>
                ))}
              </div>
              <Button block onClick={apply} disabled={busy || fresh.length === 0}>
                {busy ? 'Marking…' : fresh.length === 0 ? 'Nothing new to mark' : `Mark ${fresh.length} as solved`}
              </Button>
            </div>
          )}
        </Card>
      </div>
    </Page>
  )
}
