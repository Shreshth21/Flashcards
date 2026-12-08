import { useState, type ReactNode } from 'react'
import type { ChapterContent, ConceptCard, DesignCard, Diagram, RecapSection } from '../content/sd'
import { diagramOf } from '../content/sd'
import Player from '../visual/Player'
import { IconEye } from './icons'


function Bullets({ items }: { items: string[] }) {
  return (
    <ul className="m-0 flex list-none flex-col gap-1.5 p-0">
      {items.map((b) => (
        <li key={b} className="flex gap-2.5 text-[14px] leading-relaxed text-ink-2">
          <span className="mt-[9px] h-1.5 w-1.5 flex-none rounded-full bg-accent" />
          <span>{b}</span>
        </li>
      ))}
    </ul>
  )
}

export function Recap({ sections, minutes }: { sections: RecapSection[]; minutes: number }) {
  return (
    <article className="flex flex-col gap-5 rounded-[22px] border border-line bg-surface p-5 lg:p-6">
      <div className="flex items-baseline justify-between">
        <h2 className="m-0 text-[17px] font-semibold">Recap</h2>
        <span className="text-xs text-muted">{minutes} min read</span>
      </div>
      {sections.map((s) => (
        <section key={s.heading} className="flex flex-col gap-2">
          <h3 className="m-0 text-xs font-semibold tracking-[0.06em] text-muted uppercase">{s.heading}</h3>
          {s.body?.map((p) => (
            <p key={p} className="m-0 text-[15px] leading-relaxed text-ink">
              {p}
            </p>
          ))}
          {s.bullets && <Bullets items={s.bullets} />}
        </section>
      ))}
    </article>
  )
}

/** The answer side of a concept card. */
/** Answer, bullets, and the optional follow-up (revealed on tap in review, shown open in the card list). */
export function ConceptAnswer({ card, followUp = 'reveal' }: { card: ConceptCard; followUp?: 'reveal' | 'open' }) {
  return (
    <div className="flex flex-col gap-2.5">
      <p className="m-0 text-[15px] leading-relaxed text-ink">{card.a}</p>
      {card.bullets && <Bullets items={card.bullets} />}
      {card.followUp && <FollowUp key={card.id} q={card.followUp.q} a={card.followUp.a} open={followUp === 'open'} />}
    </div>
  )
}

function FollowUp({ q, a, open }: { q: string; a: string; open: boolean }) {
  const [shown, setShown] = useState(open)
  return (
    <div className="mt-1 flex flex-col gap-1.5 rounded-xl border border-line bg-bg px-3.5 py-3">
      <span className="text-[11px] font-semibold tracking-[0.06em] text-muted uppercase">Follow-up</span>
      <p className="m-0 text-[14px] leading-snug font-semibold text-ink">{q}</p>
      {shown ? (
        <p className="m-0 text-[14px] leading-relaxed text-ink-2">{a}</p>
      ) : (
        <button
          type="button"
          onClick={() => setShown(true)}
          className="flex h-10 items-center gap-1.5 self-start text-[13px] font-semibold text-accent"
        >
          <IconEye size={15} /> Show follow-up answer
        </button>
      )}
    </div>
  )
}

/** Every concept card in a chapter, each with its own reveal (self-test while reading). */
export function CardList({ content, onDiagram }: { content: ChapterContent; onDiagram?: (id: string) => void }) {
  const cards = content.cards
  const [open, setOpen] = useState<Set<string>>(new Set())
  const all = open.size === cards.length
  return (
    <section className="flex flex-col gap-2.5">
      <div className="flex items-center justify-between">
        <h2 className="m-0 text-[17px] font-semibold">Cards · {cards.length}</h2>
        <button type="button" onClick={() => setOpen(all ? new Set() : new Set(cards.map((c) => c.id)))} className="h-10 px-1 text-[13px] font-semibold text-accent">
          {all ? 'Hide all answers' : 'Show all answers'}
        </button>
      </div>
      {cards.map((c, i) => {
        const shown = open.has(c.id)
        const d = diagramOf(content, c.diagram)
        return (
          <div key={c.id} className="flex flex-col gap-3 rounded-[18px] border border-line bg-surface p-4">
            <div className="flex gap-3">
              <span className="mt-0.5 font-mono text-xs text-muted">{String(i + 1).padStart(2, '0')}</span>
              <p className="m-0 flex-1 text-[15px] leading-snug font-semibold">{c.q}</p>
            </div>
            {shown ? (
              <div className="flex flex-col gap-2 border-t border-line pt-3">
                <ConceptAnswer card={c} followUp="open" />
                {d && onDiagram && (
                  <button type="button" onClick={() => onDiagram(d.id)} className="self-start text-[13px] font-semibold text-accent">
                    See diagram: {d.title} →
                  </button>
                )}
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setOpen(new Set([...open, c.id]))}
                className="flex h-10 items-center justify-center gap-1.5 self-start rounded-lg border border-line-2 px-3 text-[13px] font-semibold text-accent"
              >
                <IconEye size={15} /> Show answer
              </button>
            )}
          </div>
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
      <div role="radiogroup" aria-label="Diagram" className="grid grid-cols-2 gap-1 rounded-[10px] border border-line bg-bg p-[3px]">
        {diagrams.map((d) => (
          <button
            key={d.id}
            type="button"
            role="radio"
            aria-checked={d.id === cur.id}
            onClick={() => pick(d.id)}
            className={`min-h-9 rounded-lg px-2 py-1.5 text-[12.5px] leading-tight font-semibold transition-colors ${d.id === cur.id ? 'bg-line-2 text-ink' : 'text-muted hover:text-ink'}`}
          >
            {d.title}
          </button>
        ))}
      </div>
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
          <section key={s.title} className={`flex flex-col gap-3 rounded-[18px] border p-4 ${shown ? 'border-line bg-surface' : 'border-dashed border-line-2 bg-surface'}`}>
            <div className="flex items-baseline gap-2.5">
              <span className="font-mono text-xs text-muted">{i + 1}/{design.stages.length}</span>
              <h3 className="m-0 flex-1 text-[15px] font-semibold">{s.title}</h3>
            </div>
            {!shown ? (
              <>
                <p className="m-0 text-sm text-muted">{s.prompt} Say it in your head, then reveal.</p>
                <button type="button" onClick={onReveal} className="flex h-11 items-center justify-center gap-2 rounded-xl bg-accent text-sm font-bold text-bg">
                  <IconEye size={17} /> Reveal
                  <kbd className="ml-1 hidden rounded-md bg-bg/20 px-1.5 py-0.5 font-mono text-xs md:inline">Space</kbd>
                </button>
              </>
            ) : (
              <>
                {s.body?.map((p) => (
                  <p key={p} className="m-0 text-[15px] leading-relaxed">
                    {p}
                  </p>
                ))}
                {s.bullets && <Bullets items={s.bullets} />}
                {d && <Player key={d.id} visual={d.visual} title={d.title} />}
              </>
            )}
          </section>
        )
      })}
      {revealed >= design.stages.length && footer}
    </div>
  )
}
