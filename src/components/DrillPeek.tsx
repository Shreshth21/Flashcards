import { Link } from 'react-router-dom'
import { DifficultyBadge, Sheet } from './ui'
import { problemBySlug, useProblemContent } from '../content'
import { patternName, useTemplate } from '../content/patterns'

export type Peek = { kind: 'pattern'; id: string } | { kind: 'problem'; slug: string } | null

/**
 * A quick look at a pattern or problem from inside a drill, in a sheet over the drill,
 * so the session stays exactly where it was. "Open full page" leaves the drill; the
 * session is saved, so Back resumes it.
 */
export function DrillPeek({ peek, onClose }: { peek: Peek; onClose: () => void }) {
  if (!peek) return null
  return peek.kind === 'pattern' ? <PatternPeek id={peek.id} onClose={onClose} /> : <ProblemPeek slug={peek.slug} onClose={onClose} />
}

function List({ label, items }: { label: string; items: string[] }) {
  if (!items.length) return null
  return (
    <div className="flex flex-col gap-1.5">
      <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">{label}</span>
      <ul className="m-0 flex list-disc flex-col gap-1 pl-5 text-sm leading-relaxed text-ink-2">
        {items.map((x) => (
          <li key={x}>{x}</li>
        ))}
      </ul>
    </div>
  )
}

function PatternPeek({ id, onClose }: { id: string; onClose: () => void }) {
  const t = useTemplate(id)
  return (
    <Sheet open onClose={onClose} title={patternName(id)}>
      <div className="flex max-h-[60dvh] flex-col gap-4 overflow-y-auto pb-4">
        {t === undefined ? (
          <p className="m-0 text-sm text-muted">Loading…</p>
        ) : t === null ? (
          <p className="m-0 text-sm text-muted">No template for this pattern.</p>
        ) : (
          <>
            <List label="When to use it" items={t.when} />
            <List label="Signals in the question" items={t.signals} />
            <List label="Traps" items={t.traps} />
            {t.complexity && <p className="m-0 font-mono text-xs text-muted">{t.complexity}</p>}
          </>
        )}
      </div>
      <Footer to={`/pattern/${id}`} onClose={onClose} />
    </Sheet>
  )
}

function ProblemPeek({ slug, onClose }: { slug: string; onClose: () => void }) {
  const p = problemBySlug.get(slug)
  const c = useProblemContent(slug)
  if (!p) return null
  return (
    <Sheet open onClose={onClose} title={p.title}>
      <div className="flex max-h-[60dvh] flex-col gap-3 overflow-y-auto pb-4">
        <div className="flex items-center gap-2">
          <DifficultyBadge d={p.difficulty} />
          <span className="text-xs text-muted">#{p.id}</span>
        </div>
        {c ? (
          <>
            <p className="m-0 text-sm leading-relaxed text-ink-2">{c.summary}</p>
            <div className="flex flex-col gap-1">
              <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Key insight</span>
              <p className="m-0 text-sm leading-relaxed text-ink-2">{c.pattern.insight}</p>
            </div>
          </>
        ) : (
          <p className="m-0 text-sm text-muted">Loading…</p>
        )}
      </div>
      <Footer to={`/p/${slug}`} onClose={onClose} />
    </Sheet>
  )
}

function Footer({ to, onClose }: { to: string; onClose: () => void }) {
  return (
    <div className="flex gap-2 border-t border-line py-3">
      <button type="button" onClick={onClose} className="h-11 flex-1 rounded-xl bg-accent text-sm font-bold text-bg">
        Back to drill
      </button>
      <Link to={to} className="flex h-11 flex-1 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent">
        Open full page
      </Link>
    </div>
  )
}
