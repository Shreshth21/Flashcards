import { useState, type ReactNode } from 'react'
import type { AskFirst, ChapterContent, CheatRow, CodeFile, ConceptCard, DesignCard, Diagram, RecapSection } from '../content/sd'
import { companyLabel } from '../content/tech'
import { cardTagTone } from '../lib/tone'
import { diagramOf } from '../content/sd'
import Player from '../visual/Player'
import { IconEye } from './icons'
import { CodeBlock } from './code'
import { Badge, Button, Card, CardHeader, Inset, Kbd, ListRow, RowGroup, SectionLabel, Segmented } from './ui'

function Bullets({ items }: { items: string[] }) {
  return (
    <ul className="flex list-none flex-col gap-1">
      {items.map((b) => (
        <li key={b} className="flex gap-3 text-body text-text-2">
          <span className="mt-2 h-1.5 w-1.5 flex-none rounded-full bg-accent" />
          <span>{b}</span>
        </li>
      ))}
    </ul>
  )
}

export function Recap({ sections, minutes, title = 'Recap' }: { sections: RecapSection[]; minutes: number; title?: string }) {
  return (
    <Card as="article" className="flex flex-col gap-5">
      <CardHeader title={title} right={`${minutes} min read`} />
      {sections.map((s) => (
        <section key={s.heading} className="flex flex-col gap-2">
          <SectionLabel>{s.heading}</SectionLabel>
          {s.body?.map((p) => (
            <p key={p} className="text-body text-text">
              {p}
            </p>
          ))}
          {s.bullets && <Bullets items={s.bullets} />}
        </section>
      ))}
    </Card>
  )
}

/** The answer side of a concept card. */
/** Answer, bullets, and the optional follow-up (revealed on tap in review, shown open in the card list). */
export function ConceptAnswer({ card, followUp = 'reveal' }: { card: ConceptCard; followUp?: 'reveal' | 'open' }) {
  return (
    <div className="flex flex-col gap-3">
      <p className="text-body text-text">{card.a}</p>
      {card.bullets && <Bullets items={card.bullets} />}
      {card.code && <CodeBlock code={card.code.code} lang={card.code.lang} />}
      {card.followUp && <FollowUp key={card.id} q={card.followUp.q} a={card.followUp.a} open={followUp === 'open'} />}
    </div>
  )
}

function FollowUp({ q, a, open }: { q: string; a: string; open: boolean }) {
  const [shown, setShown] = useState(open)
  return (
    <Inset className="mt-1 flex flex-col gap-1">
      <SectionLabel as="p">Follow-up</SectionLabel>
      <p className="text-body font-semibold text-text">{q}</p>
      {shown ? (
        <p className="text-body text-text-2">{a}</p>
      ) : (
        <Button variant="ghost" size="sm" onClick={() => setShown(true)} className="-ml-3 self-start">
          <IconEye size={16} /> Show follow-up answer
        </Button>
      )}
    </Inset>
  )
}

/** Every concept card in a chapter, each with its own reveal (self-test while reading). */
export function CardList({ content, onDiagram }: { content: ChapterContent; onDiagram?: (id: string) => void }) {
  const cards = content.cards
  const [open, setOpen] = useState<Set<string>>(new Set())
  const all = open.size === cards.length
  return (
    <section className="flex flex-col gap-3">
      <div className="row-fit flex items-center justify-between">
        <h2 className="min-w-1/3 flex-1 text-heading text-text">Cards · {cards.length}</h2>
        <Button variant="ghost" size="sm" onClick={() => setOpen(all ? new Set() : new Set(cards.map((c) => c.id)))} className="-mr-3">
          {all ? 'Hide all answers' : 'Show all answers'}
        </Button>
      </div>
      {cards.map((c, i) => {
        const shown = open.has(c.id)
        const d = diagramOf(content, c.diagram)
        return (
          <Card key={c.id} as="div" className="flex flex-col gap-3">
            <div className="flex gap-3">
              <span className="text-small text-text-muted tabular-nums">{i + 1}</span>
              <div className="flex flex-1 flex-col gap-2">
                <p className="text-body font-semibold text-text">{c.q}</p>
                <CardTags tags={c.tags} companies={c.companies} />
              </div>
            </div>
            {shown ? (
              <div className="flex flex-col gap-2 border-t border-border pt-3">
                <ConceptAnswer card={c} followUp="open" />
                {d && onDiagram && (
                  <Button variant="ghost" size="sm" onClick={() => onDiagram(d.id)} className="-ml-3 self-start">
                    See diagram: {d.title}
                  </Button>
                )}
              </div>
            ) : (
              <Button variant="secondary" size="sm" onClick={() => setOpen(new Set([...open, c.id]))} className="self-start">
                <IconEye size={16} /> Show answer
              </Button>
            )}
          </Card>
        )
      })}
    </section>
  )
}

/** Diagram player with a picker when a chapter has several. */
export function Diagrams({ diagrams, selected, onSelect }: { diagrams: Diagram[]; selected?: string; onSelect?: (id: string) => void }) {
  const [own, setOwn] = useState(diagrams[0]?.id)
  const id = selected ?? own
  const cur = diagrams.find((d) => d.id === id) ?? diagrams[0]
  if (!cur) return null
  const pick = (v: string) => (onSelect ? onSelect(v) : setOwn(v))
  const picker =
    diagrams.length > 1 ? (
      <Segmented label="Diagram" value={cur.id} onChange={pick} options={diagrams.map((d) => ({ value: d.id, label: d.title }))} wrap columns={2} />
    ) : null
  return <Player key={cur.id} visual={cur.visual} picker={picker} title={diagrams.length > 1 ? 'Diagrams' : cur.title} />
}

/**
 * A design card's stages. `revealed` stages show their content; the next one shows its prompt
 * ("say it before you look") and a reveal button.
 */
export function DesignStages({
  content,
  design,
  revealed,
  onReveal,
  footer,
}: {
  content: ChapterContent
  design: DesignCard
  revealed: number
  onReveal: () => void
  footer?: ReactNode
}) {
  return (
    <div className="flex flex-col gap-3">
      {design.stages.map((s, i) => {
        if (i > revealed) return null
        const shown = i < revealed
        const d = diagramOf(content, s.diagram)
        return (
          // The id lets a laptop review scroll a stage into view as it is revealed.
          <div key={s.title} id={`reveal-${i + 1}`} className="scroll-mt-8">
          <Card className="flex flex-col gap-3">
            <div className="flex items-baseline gap-3">
              <span className="text-small text-text-muted tabular-nums">
                {i + 1}/{design.stages.length}
              </span>
              <h3 className="flex-1 text-heading text-text">{s.title}</h3>
            </div>
            {!shown ? (
              <>
                <p className="text-body text-text-muted">{s.prompt} Say it in your head, then reveal.</p>
                <Button block onClick={onReveal}>
                  <IconEye size={18} /> Reveal
                  <Kbd tone="onAccent">Space</Kbd>
                </Button>
              </>
            ) : (
              <>
                {s.body?.map((p) => (
                  <p key={p} className="text-body text-text">
                    {p}
                  </p>
                ))}
                {s.bullets && <Bullets items={s.bullets} />}
                {d && <Player key={d.id} visual={d.visual} title={d.title} />}
              </>
            )}
          </Card>
          </div>
        )
      })}
      {revealed >= design.stages.length && footer}
    </div>
  )
}

/** "Ask first" questions, each with why it changes the design. Used on the page and on the review card. */
export function AskFirstList({ items }: { items: AskFirst[] }) {
  return (
    <ol className="flex list-none flex-col divide-y divide-border">
      {items.map((a) => (
        <li key={a.q} className="flex flex-col gap-1 py-3 first:pt-0 last:pb-0">
          <p className="text-body font-semibold text-text">{a.q}</p>
          <p className="text-small text-text-muted">
            <span className="font-semibold text-on-accent-soft">Why: </span>
            {a.why}
          </p>
        </li>
      ))}
    </ol>
  )
}

/** The "Ask first" card at the top of a design chapter or an LLD problem. */
export function AskFirstCard({ items }: { items: AskFirst[] }) {
  return (
    <Card as="section" className="flex flex-col gap-3">
      <CardHeader title="Ask first" right={`${items.length} questions`} />
      <AskFirstList items={items} />
    </Card>
  )
}

/**
 * A worked solution's files: the key ones pinned as rows with what each is for, the open file in
 * the code viewer, and the rest grouped by folder. Picking a file opens it in place.
 */
export function CodeFiles({ code }: { code: NonNullable<ChapterContent['code']> }) {
  // A one-file sketch needs no file lists: they would only repeat the file shown below them.
  const single = code.files.length === 1
  const key = single ? [] : code.files.filter((f) => f.key)
  const [open, setOpen] = useState((key[0] ?? code.files[0])?.path)
  const file = code.files.find((f) => f.path === open)
  const folders = single ? [] : [...new Set(code.files.map((f) => (f.path.includes('/') ? f.path.slice(0, f.path.lastIndexOf('/')) : '')))]
  const pick = (path: string) => {
    setOpen(path)
    document.getElementById('code-open')?.scrollIntoView({ block: 'start', behavior: 'smooth' })
  }
  const row = (f: CodeFile, about?: string) => (
    <ListRow
      key={f.path}
      onClick={() => pick(f.path)}
      current={f.path === open}
      title={<span className="font-mono text-small break-all">{f.path.split('/').pop()}</span>}
      subtitle={about}
    />
  )
  return (
    <div className="flex flex-col gap-4">
      {key.length > 0 && (
        <RowGroup label="Key files">{key.map((f) => row(f, f.about))}</RowGroup>
      )}
      {file && (
        <section id="code-open" className="flex scroll-mt-4 flex-col gap-2">
          <div className="flex items-baseline justify-between gap-3">
            <h3 className="min-w-0 font-mono text-small font-semibold break-all text-text">{file.path}</h3>
            <span className="flex-none text-small text-text-muted">{code.language}</span>
          </div>
          {single && file.about && <p className="text-small text-text-muted">{file.about}</p>}
          <CodeBlock code={file.code} lang="java" />
        </section>
      )}
      {folders.map((dir) => (
        <RowGroup key={dir || 'root'} label={dir ? `${dir}/` : 'Top level'}>
          {code.files.filter((f) => (f.path.includes('/') ? f.path.slice(0, f.path.lastIndexOf('/')) : '') === dir).map((f) => row(f))}
        </RowGroup>
      ))}
      {code.run && (
        <Inset className="flex flex-col gap-1">
          <SectionLabel as="p">Run it</SectionLabel>
          <p className="font-mono text-small break-all text-text-2">{code.run}</p>
        </Inset>
      )}
    </div>
  )
}

/** A chapter-deck card's kind as a badge: the same look on the Revise stack and the review card. */
export function CardKindBadge({ kind }: { kind: 'concept' | 'design' | 'ask' }) {
  return <Badge tone={kind === 'design' ? 'warning' : kind === 'ask' ? 'success' : 'accent'}>{kind === 'design' ? 'Design' : kind === 'ask' ? 'Ask first' : 'Concept'}</Badge>
}

/** A Tech card's chips: its Java version, then the kinds of company that ask it. Nothing when it has none. */
export function CardTags({ tags, companies }: { tags?: string[]; companies?: string[] }) {
  if (!tags?.length && !companies?.length) return null
  return (
    <div className="flex flex-wrap gap-1">
      {tags?.map((t) => (
        <Badge key={t} tone={cardTagTone('version')}>
          {t}
        </Badge>
      ))}
      {companies?.map((c) => (
        <Badge key={c} tone={cardTagTone('company')}>
          {companyLabel(c)}
        </Badge>
      ))}
    </div>
  )
}

/** A Tech topic's cheat sheet: one term per row and the one thing to remember about it. */
export function CheatSheet({ rows }: { rows: CheatRow[] }) {
  return (
    <Card as="section" className="flex flex-col gap-3">
      <CardHeader title="Cheat sheet" right={`${rows.length} lines`} />
      <dl className="flex flex-col divide-y divide-border">
        {rows.map((r) => (
          <div key={r.k} className="flex flex-col gap-1 py-2 first:pt-0 last:pb-0 @xl:flex-row @xl:gap-4">
            <dt className="text-body font-semibold text-text @xl:w-2/5 @xl:flex-none">{r.k}</dt>
            <dd className="text-body text-text-2">{r.v}</dd>
          </div>
        ))}
      </dl>
    </Card>
  )
}
