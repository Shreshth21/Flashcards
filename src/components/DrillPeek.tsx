import { Badge, Button, ButtonLink, SectionLabel, Sheet } from './ui'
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
    <div className="flex flex-col gap-2">
      <SectionLabel as="p">{label}</SectionLabel>
      <ul className="flex list-disc flex-col gap-1 pl-5 text-body text-text-2">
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
      <div className="flex max-h-sheet-body flex-col gap-4 overflow-y-auto pb-4">
        {t === undefined ? (
          <p className="text-body text-text-muted">Loading…</p>
        ) : t === null ? (
          <p className="text-body text-text-muted">No template for this pattern.</p>
        ) : (
          <>
            <List label="When to use it" items={t.when} />
            <List label="Signals in the question" items={t.signals} />
            <List label="Traps" items={t.traps} />
            {t.complexity && <p className="font-mono text-small text-text-muted">{t.complexity}</p>}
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
      <div className="flex max-h-sheet-body flex-col gap-3 overflow-y-auto pb-4">
        <div className="flex items-center gap-2">
          <Badge difficulty={p.difficulty} />
          <span className="text-small text-text-muted">#{p.id}</span>
        </div>
        {c ? (
          <>
            <p className="text-body text-text-2">{c.summary}</p>
            <div className="flex flex-col gap-1">
              <SectionLabel as="p">Key insight</SectionLabel>
              <p className="text-body text-text-2">{c.pattern.insight}</p>
            </div>
          </>
        ) : (
          <p className="text-body text-text-muted">Loading…</p>
        )}
      </div>
      <Footer to={`/p/${slug}`} onClose={onClose} />
    </Sheet>
  )
}

function Footer({ to, onClose }: { to: string; onClose: () => void }) {
  return (
    <div className="grid grid-cols-2 gap-2 border-t border-border py-3">
      <Button block onClick={onClose}>
        Back to drill
      </Button>
      <ButtonLink to={to} variant="secondary" block>
        Open full page
      </ButtonLink>
    </div>
  )
}
