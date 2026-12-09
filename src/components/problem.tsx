import { Fragment, useState } from 'react'
import { optimalApproach } from '../content'
import type { Approach, Problem, ProblemContent } from '../content/types'
import { saveSettings, setNote } from '../data/actions'
import { useSettings } from '../data/hooks'
import type { CodeView, SolveQuality } from '../data/types'
import ExampleDiagram from '../visual/ExampleDiagram'
import Player from '../visual/Player'
import { CodeBlock } from './code'
import { IconDown, IconExternal, IconPencil, IconWarn } from './icons'
import { PatternChip, Sheet } from './ui'
import { SectionLabel, Segmented } from './ui/legacy'

export function ProblemLinks({ p }: { p: Problem }) {
  return (
    <div className="flex flex-wrap gap-2">
      <a
        href={p.leetcodeUrl}
        target="_blank"
        rel="noreferrer"
        className="flex h-10 items-center gap-1.5 rounded-[10px] border border-line-2 px-3.5 text-[13px] font-semibold text-accent transition-colors hover:bg-surface-2"
      >
        <IconExternal size={16} /> Open in LeetCode
      </a>
      <a
        href={p.videoUrl}
        target="_blank"
        rel="noreferrer"
        className="flex h-10 items-center gap-1.5 rounded-[10px] border border-line-2 px-3.5 text-[13px] font-semibold text-ink-2 transition-colors hover:bg-surface-2"
      >
        NeetCode video
      </a>
    </div>
  )
}

export function Statement({ c }: { c: ProblemContent }) {
  return (
    <div className="flex flex-col gap-4">
      <p className="text-[15px] leading-relaxed text-ink-2">{c.summary}</p>
      {c.examples.map((e, i) => (
        <Fragment key={i}>
        <div className="rounded-xl border border-line bg-bg px-3.5 py-3 font-mono text-[13px] leading-relaxed text-ink-2">
          <div className="break-words">
            <span className="text-muted">in&nbsp; </span>
            {e.input}
          </div>
          <div className="break-words">
            <span className="text-muted">out </span>
            {e.output}
          </div>
          {e.explanation && <div className="mt-1 font-sans text-xs text-muted">{e.explanation}</div>}
        </div>
        {i === 0 && c.exampleDiagram && <ExampleDiagram diagram={c.exampleDiagram} />}
        </Fragment>
      ))}
      {c.constraints.length > 0 && (
        <div className="flex flex-col gap-1 text-[13px] text-muted">
          <span className="font-semibold text-ink-2">Constraints</span>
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
      <div className="flex flex-wrap gap-1.5">
        {c.pattern.names.map((n) => (
          <PatternChip key={n}>{n}</PatternChip>
        ))}
      </div>
      <p className="text-sm leading-relaxed text-ink-2">{c.pattern.insight}</p>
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
        <span className="text-xs text-muted">{a.codeBy === 'you' ? 'Your code' : "Claude's code"}</span>
      )}
      <CodeBlock lang={current} code={current === 'pseudo' ? a.pseudocode.join('\n') : a.java} />
      {current === 'java' && a.fixes && a.fixes.length > 0 && (
        <div className="rounded-xl border border-medium/30 bg-medium/10 px-3 py-2 text-xs leading-relaxed text-medium">
          <span className="font-semibold">Fixed from your notes:</span>
          <ul className="m-0 mt-1 list-disc pl-4">
            {a.fixes.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

export function Complexity({ a }: { a: Approach }) {
  return (
    <div className="flex gap-2">
      {[
        ['Time', a.time],
        ['Space', a.space],
      ].map(([k, v]) => (
        <div key={k} className="flex flex-1 flex-col gap-0.5 rounded-xl border border-line bg-bg px-3 py-2.5">
          <span className="text-[11px] text-muted">{k}</span>
          <span className="font-mono text-[15px]">{v}</span>
        </div>
      ))}
    </div>
  )
}

export function Pitfalls({ c }: { c: ProblemContent }) {
  if (!c.pitfalls.length) return null
  return (
    <div className="flex flex-col gap-2">
      <SectionLabel>Pitfalls</SectionLabel>
      <ul className="m-0 flex list-disc flex-col gap-1 pl-5 text-sm leading-relaxed text-ink-2">
        {c.pitfalls.map((p, i) => (
          <li key={i}>{p}</li>
        ))}
      </ul>
    </div>
  )
}

export function ApproachTable({ c }: { c: ProblemContent }) {
  return (
    <div className="overflow-hidden rounded-xl border border-line">
      <table className="w-full border-collapse text-left text-[13px]">
        <thead className="bg-surface-2 text-xs text-muted">
          <tr>
            <th className="px-3 py-2 font-medium">Approach</th>
            <th className="px-2 py-2 font-medium">Time</th>
            <th className="px-3 py-2 font-medium">Space</th>
          </tr>
        </thead>
        <tbody>
          {c.approaches.map((a) => (
            <tr key={a.name} className={`border-t border-line ${a.optimal ? 'bg-accent-soft/60' : ''}`}>
              <td className="px-3 py-2">
                {a.name}
                {a.optimal && <span className="ml-1.5 text-[11px] font-semibold text-accent">best</span>}
              </td>
              <td className="px-2 py-2 font-mono text-xs whitespace-nowrap">{a.time}</td>
              <td className="px-3 py-2 font-mono text-xs whitespace-nowrap">{a.space}</td>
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
          <div key={a.name} className="rounded-2xl border border-line bg-surface">
            <button
              type="button"
              aria-expanded={isOpen}
              onClick={() => setOpen(isOpen ? null : a.name)}
              className="flex min-h-14 w-full items-center gap-3 rounded-2xl px-4 py-3 text-left transition-colors hover:bg-surface-2/60"
            >
              <span className="flex h-6 w-6 flex-none items-center justify-center rounded-full bg-surface-2 font-mono text-xs text-muted">
                {i + 1}
              </span>
              <span className="flex flex-1 flex-col">
                <span className="flex items-center gap-2 text-[15px] font-semibold">
                  {a.name}
                  {a.optimal && <span className="rounded-md bg-accent-soft px-1.5 py-0.5 text-[11px] text-accent">optimal</span>}
                  {a.source === 'added' && <span className="rounded-md bg-surface-2 px-1.5 py-0.5 text-[11px] text-muted">added</span>}
                </span>
                <span className="font-mono text-xs text-muted">
                  {a.time} · {a.space}
                </span>
              </span>
              <IconDown size={18} className={`text-muted transition-transform ${isOpen ? 'rotate-180' : ''}`} />
            </button>
            {isOpen && (
              <div className="flex flex-col gap-3 px-4 pb-4">
                <p className="m-0 text-sm leading-relaxed text-ink-2">{a.idea}</p>
                <CodeToggle a={a} />
                {withWalkthroughs && a.visual && (
                  <>
                    <button
                      type="button"
                      onClick={() => setWatching(watching === a.name ? null : a.name)}
                      aria-expanded={watching === a.name}
                      className="flex h-10 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent transition-colors hover:bg-surface-2"
                    >
                      {watching === a.name ? 'Hide walkthrough' : 'Watch this one run'}
                    </button>
                    {watching === a.name && <Player visual={a.visual} title={`Walkthrough · ${a.name}`} />}
                  </>
                )}
              </div>
            )}
          </div>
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
      <div className="flex flex-col gap-2 rounded-xl bg-[#2A2113] p-3">
        <label htmlFor={`note-${slug}`} className="text-xs font-semibold text-medium">
          {label}
        </label>
        <textarea
          id={`note-${slug}`}
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={3}
          autoFocus
          placeholder={placeholder}
          className="w-full resize-none rounded-lg border border-line-2 bg-bg p-2.5 text-sm text-ink outline-none"
        />
        <div className="flex justify-end gap-2">
          <button type="button" onClick={() => setEditing(false)} className="h-10 rounded-lg px-3 text-sm text-muted">
            Cancel
          </button>
          <button
            type="button"
            onClick={async () => {
              await setNote(slug, text, Date.now(), deck)
              setEditing(false)
            }}
            className="h-10 rounded-lg bg-medium px-4 text-sm font-semibold text-bg"
          >
            Save
          </button>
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
      className="flex w-full items-start gap-2.5 rounded-xl bg-[#2A2113] px-3 py-2.5 text-left text-[13px] leading-snug text-[#F3D9A8]"
    >
      {note ? <IconWarn size={16} className="mt-0.5 flex-none text-medium" /> : <IconPencil size={16} className="mt-0.5 flex-none text-medium" />}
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
      <div className="flex flex-col gap-2">
        {options.map((o) => (
          <button
            key={o.q}
            type="button"
            onClick={() => onPick(o.q)}
            className="flex min-h-14 flex-col items-start justify-center rounded-2xl border border-line-2 bg-bg px-4 py-2 text-left"
          >
            <span className="text-[15px] font-semibold">{o.label}</span>
            <span className="text-xs text-muted">{o.hint}</span>
          </button>
        ))}
        <button
          type="button"
          onClick={onClose}
          className="mt-3 h-12 rounded-xl border border-line-2 bg-surface-2 text-[15px] font-semibold text-ink hover:bg-line-2"
        >
          Cancel
        </button>
      </div>
    </Sheet>
  )
}
