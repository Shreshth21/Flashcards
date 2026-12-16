import { Fragment, useState } from 'react'
import { optimalApproach } from '../content'
import type { Approach, Problem, ProblemContent } from '../content/types'
import { saveSettings, setNote } from '../data/actions'
import { useSettings } from '../data/hooks'
import type { CodeView, SolveQuality } from '../data/types'
import { splitComplexity } from '../lib/complexity'
import ExampleDiagram from '../visual/ExampleDiagram'
import Player from '../visual/Player'
import { CodeBlock } from './code'
import { IconDown, IconExternal, IconPencil, IconWarn } from './icons'
import { Badge, Button, buttonClass, Card, Inset, ListRow, RowGroup, SectionLabel, Segmented, Sheet } from './ui'

export function ProblemLinks({ p }: { p: Problem }) {
  return (
    <div className="row-fit flex flex-wrap gap-2">
      <a href={p.leetcodeUrl} target="_blank" rel="noreferrer" className={buttonClass({ variant: 'secondary', size: 'sm' })}>
        <IconExternal size={16} /> Open in LeetCode
      </a>
      <a href={p.videoUrl} target="_blank" rel="noreferrer" className={buttonClass({ variant: 'secondary', size: 'sm' })}>
        NeetCode video
      </a>
    </div>
  )
}

export function Statement({ c }: { c: ProblemContent }) {
  return (
    <div className="flex flex-col gap-4">
      <p className="text-body text-text-2">{c.summary}</p>
      {c.examples.map((e, i) => (
        <Fragment key={i}>
        <Inset className="font-mono text-small text-text-2">
          <div className="break-words">
            <span className="text-text-muted">in&nbsp; </span>
            {e.input}
          </div>
          <div className="break-words">
            <span className="text-text-muted">out </span>
            {e.output}
          </div>
          {e.explanation && <div className="mt-1 font-sans text-small text-text-muted">{e.explanation}</div>}
        </Inset>
        {i === 0 && c.exampleDiagram && <ExampleDiagram diagram={c.exampleDiagram} />}
        </Fragment>
      ))}
      {c.constraints.length > 0 && (
        <div className="flex flex-col gap-1 text-small text-text-muted">
          <SectionLabel as="p">Constraints</SectionLabel>
          {c.constraints.map((k, i) => (
            <span key={i}>{k}</span>
          ))}
        </div>
      )}
    </div>
  )
}

export function Pattern({ c }: { c: ProblemContent }) {
  return (
    <div className="flex flex-col gap-2">
      <SectionLabel>Pattern</SectionLabel>
      <div className="flex flex-wrap gap-2">
        {c.pattern.names.map((n) => (
          <Badge key={n} tone="accent">
            {n}
          </Badge>
        ))}
      </div>
      <p className="text-body text-text-2">{c.pattern.insight}</p>
    </div>
  )
}

export function CodeToggle({ a }: { a: Approach }) {
  const settings = useSettings()
  const [view, setView] = useState<CodeView | null>(null)
  const current = view ?? settings.codeView
  const change = (v: CodeView) => {
    setView(v)
    void saveSettings({ codeView: v })
  }
  return (
    <div className="flex flex-col gap-2">
      <Segmented
        label="Code view"
        value={current}
        onChange={change}
        options={[
          { value: 'pseudo', label: 'Pseudocode' },
          { value: 'java', label: 'Java' },
        ]}
      />
      {current === 'java' && a.codeBy && (
        <span className="text-small text-text-muted">{a.codeBy === 'you' ? 'Your code' : "Claude's code"}</span>
      )}
      <CodeBlock lang={current} code={current === 'pseudo' ? a.pseudocode.join('\n') : a.java} />
      {current === 'java' && a.fixes && a.fixes.length > 0 && (
        <div className="rounded-control bg-warning-soft px-3 py-2 text-small text-on-warning-soft">
          <span className="font-semibold">Fixed from your notes:</span>
          <ul className="mt-1 list-disc pl-4">
            {a.fixes.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

/**
 * An approach's code. Narrow (phones, tablets, side panes): the Pseudocode | Java toggle. Where the
 * page is wide enough (`@4xl`, laptop review): pseudocode and Java side by side, so the idea and
 * the real code read together.
 */
export function CodeSideBySide({ a }: { a: Approach }) {
  return (
    <>
      <div className="@4xl:hidden">
        <CodeToggle a={a} />
      </div>
      <div className="hidden min-w-0 gap-4 @4xl:grid @4xl:grid-cols-5">
        {/* Java gets the wider share: its lines are longer. */}
        <div className="col-span-2 flex min-w-0 flex-col gap-2">
          <SectionLabel as="p">Pseudocode</SectionLabel>
          <CodeBlock lang="pseudo" code={a.pseudocode.join('\n')} />
        </div>
        <div className="col-span-3 flex min-w-0 flex-col gap-2">
          <SectionLabel as="p">Java{a.codeBy ? ` · ${a.codeBy === 'you' ? 'your code' : "Claude's code"}` : ''}</SectionLabel>
          <CodeBlock lang="java" code={a.java} />
          {a.fixes && a.fixes.length > 0 && (
            <div className="rounded-control bg-warning-soft px-3 py-2 text-small text-on-warning-soft">
              <span className="font-semibold">Fixed from your notes:</span>
              <ul className="mt-1 list-disc pl-4">
                {a.fixes.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </>
  )
}

export function Complexity({ a }: { a: Approach }) {
  return (
    <div className="flex gap-2">
      {[
        ['Time', a.time],
        ['Space', a.space],
      ].map(([k, v]) => (
        <Inset key={k} className="flex flex-1 flex-col gap-1">
          <span className="text-small text-text-muted">{k}</span>
          <span className="font-mono text-body text-text">{v}</span>
        </Inset>
      ))}
    </div>
  )
}

export function EdgeCases({ c }: { c: ProblemContent }) {
  if (!c.edgeCases.length) return null
  return (
    <div className="flex flex-col gap-2">
      <SectionLabel>Edge cases to say out loud</SectionLabel>
      <ul className="flex flex-col gap-3">
        {c.edgeCases.map((e) => (
          <li key={e.name} className="flex flex-col gap-1">
            <span className="text-body font-semibold text-text">{e.name}</span>
            <code className="font-mono text-small text-text-2">{e.io}</code>
            <span className="text-small text-text-muted">{e.why}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}

export function Pitfalls({ c }: { c: ProblemContent }) {
  if (!c.pitfalls.length) return null
  return (
    <div className="flex flex-col gap-2">
      <SectionLabel>Pitfalls</SectionLabel>
      <ul className="flex list-disc flex-col gap-1 pl-5 text-body text-text-2">
        {c.pitfalls.map((p, i) => (
          <li key={i}>{p}</li>
        ))}
      </ul>
    </div>
  )
}

/** Parts up to this long ("O(n log n)") stay on one line; longer ones ("O(total chars · 26)") may wrap at their spaces. */
const KEEP_WHOLE = 12

/** A complexity that wraps between its parts ("insert O(L²), lookups O(L)") rather than inside a short O(…). */
function WrappingComplexity({ value }: { value: string }) {
  return splitComplexity(value).map((part, i) => (
    <Fragment key={i}>
      {i > 0 && ' '}
      <span className={part.length <= KEEP_WHOLE ? 'whitespace-nowrap' : undefined}>{part}</span>
    </Fragment>
  ))
}

export function ApproachTable({ c }: { c: ProblemContent }) {
  return (
    <div className="overflow-x-auto rounded-control border border-border">
      <table className="w-full border-collapse text-left text-small text-text">
        <thead className="bg-surface-2 text-text-muted">
          <tr>
            <th className="px-3 py-2 font-semibold">Approach</th>
            <th className="px-2 py-2 font-semibold">Time</th>
            <th className="px-3 py-2 font-semibold">Space</th>
          </tr>
        </thead>
        <tbody>
          {c.approaches.map((a) => (
            <tr key={a.name} className={`border-t border-border ${a.optimal ? 'bg-accent-soft/60' : ''}`}>
              <td className="px-3 py-2">
                {a.name}
                {a.optimal && <span className="ml-2 text-micro text-accent">best</span>}
              </td>
              <td className="px-2 py-2 font-mono">
                <WrappingComplexity value={a.time} />
              </td>
              <td className="px-3 py-2 font-mono">
                <WrappingComplexity value={a.space} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function ApproachList({
  c,
  initialOpen,
  withWalkthroughs = false,
}: {
  c: ProblemContent
  /** Which approach starts expanded (default: the optimal one; null for none). */
  initialOpen?: string | null
  /** Offer each approach's own walkthrough inside its row. */
  withWalkthroughs?: boolean
}) {
  const best = optimalApproach(c)
  const [open, setOpen] = useState<string | null>(initialOpen === undefined ? best.name : initialOpen)
  const [watching, setWatching] = useState<string | null>(null)
  return (
    <div className="flex flex-col gap-2">
      {c.approaches.map((a, i) => {
        const isOpen = open === a.name
        return (
          <Card key={a.name} as="div" flush>
            <button
              type="button"
              aria-expanded={isOpen}
              onClick={() => setOpen(isOpen ? null : a.name)}
              className="flex min-h-14 w-full items-center gap-3 rounded-card px-4 py-3 text-left transition-colors hover:bg-surface-2/60"
            >
              <span className="flex h-6 w-6 flex-none items-center justify-center rounded-full bg-surface-2 text-micro text-text-muted tabular-nums">
                {i + 1}
              </span>
              <span className="flex flex-1 flex-col gap-1">
                <span className="flex flex-wrap items-center gap-2 text-body font-semibold text-text">
                  {a.name}
                  {a.optimal && <Badge tone="accent">optimal</Badge>}
                  {a.source === 'added' && <Badge>added</Badge>}
                </span>
                <span className="text-small text-text-muted">
                  Time <span className="font-mono text-text-2">{a.time}</span> · Space <span className="font-mono text-text-2">{a.space}</span>
                </span>
              </span>
              <IconDown size={18} className={`text-text-muted transition-transform motion-reduce:transition-none ${isOpen ? 'rotate-180' : ''}`} />
            </button>
            {isOpen && (
              <div className="flex flex-col gap-3 px-4 pb-4">
                <p className="text-body text-text-2">{a.idea}</p>
                <CodeToggle a={a} />
                {withWalkthroughs && a.visual && (
                  <>
                    <Button variant="secondary" block onClick={() => setWatching(watching === a.name ? null : a.name)} aria-expanded={watching === a.name}>
                      {watching === a.name ? 'Hide walkthrough' : 'Watch this one run'}
                    </Button>
                    {watching === a.name && <Player visual={a.visual} title={`Walkthrough · ${a.name}`} />}
                  </>
                )}
              </div>
            )}
          </Card>
        )
      })}
    </div>
  )
}

export function NoteEditor({
  slug,
  note,
  deck,
  label = 'My gotcha',
  placeholder = 'e.g. width is r − l, not r − l + 1',
  empty = 'Add a gotcha: a mistake to remember for next time',
}: {
  slug: string
  note?: string
  deck?: string
  label?: string
  placeholder?: string
  empty?: string
}) {
  const [editing, setEditing] = useState(false)
  const [text, setText] = useState(note ?? '')
  if (editing)
    return (
      <div className="flex flex-col gap-2 rounded-control bg-warning-soft p-3">
        <label htmlFor={`note-${slug}`} className="text-small font-semibold text-warning">
          {label}
        </label>
        <textarea
          id={`note-${slug}`}
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={3}
          autoFocus
          placeholder={placeholder}
          className="w-full resize-none rounded-control border border-border-strong bg-inset p-3 text-body text-text outline-none placeholder:text-text-muted focus:border-accent"
        />
        <div className="flex justify-end gap-2">
          <Button variant="ghost" muted size="sm" onClick={() => setEditing(false)}>
            Cancel
          </Button>
          <Button
            size="sm"
            onClick={async () => {
              await setNote(slug, text, Date.now(), deck)
              setEditing(false)
            }}
          >
            Save
          </Button>
        </div>
      </div>
    )
  return (
    <button
      type="button"
      onClick={() => {
        setText(note ?? '')
        setEditing(true)
      }}
      className="flex w-full items-start gap-2 rounded-control bg-warning-soft p-3 text-left text-small text-on-warning-soft"
    >
      {note ? <IconWarn size={16} className="mt-0.5 flex-none text-warning" /> : <IconPencil size={16} className="mt-0.5 flex-none text-warning" />}
      <span className="flex-1 whitespace-pre-line">{note ? <><b>{label}:</b> {note}</> : empty}</span>
    </button>
  )
}

export function SolveSheet({
  open,
  onClose,
  onPick,
  title,
}: {
  open: boolean
  onClose: () => void
  onPick: (q: SolveQuality) => void
  title: string
}) {
  const options: { q: SolveQuality; label: string; hint: string }[] = [
    { q: 'solo', label: 'Solved it alone', hint: 'First review in a few days' },
    { q: 'hint', label: 'Needed a hint', hint: 'First review tomorrow-ish' },
    { q: 'watched', label: 'Watched the solution', hint: 'First review tomorrow, starts as hard' },
  ]
  return (
    <Sheet open={open} onClose={onClose} title={title}>
      <div className="flex flex-col gap-4 pb-2">
        <RowGroup>
          {options.map((o) => (
            <ListRow key={o.q} title={o.label} subtitle={o.hint} onClick={() => onPick(o.q)} />
          ))}
        </RowGroup>
        <Button variant="secondary" block onClick={onClose}>
          Cancel
        </Button>
      </div>
    </Sheet>
  )
}
