import { Link, useSearchParams } from 'react-router-dom'
import { IconCheck } from '../../components/icons'
import { DeckSwitcher } from '../../components/DeckSwitcher'
import { Page, ProgressBar, Segmented } from '../../components/ui'
import { SD_DECK, blocks, cardsOf, chapterBySlug, chapters, shortTitle, type Chapter } from '../../content/sd'
import { useCards } from '../../data/hooks'
import { markChapterRead } from '../../data/sd'
import type { CardState } from '../../data/types'

type View = 'chapters' | 'blocks' | 'grid'
const VIEWS: { value: View; label: string }[] = [
  { value: 'chapters', label: 'Chapters' },
  { value: 'blocks', label: 'Building blocks' },
  { value: 'grid', label: 'Grid' },
]

/** System Design browse: the book's chapters, the building blocks they share, and a blocks × chapters grid. */
export default function Chapters() {
  const cards = useCards(SD_DECK)
  const [params, setParams] = useSearchParams()
  const p = params.get('view') as View | null
  const view: View = VIEWS.some((v) => v.value === p) ? p! : 'chapters'
  const setView = (v: View) => setParams(v === 'chapters' ? {} : { view: v }, { replace: true })

  return (
    <Page width={view === 'grid' ? 'wide' : 'medium'}>
      <header className="flex flex-col gap-3 pt-1 md:flex-row md:items-end md:justify-between">
        <div className="flex flex-col gap-0.5">
          <span className="text-[13px] text-muted">System Design Interview, Vol. 1</span>
          <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">{VIEWS.find((v) => v.value === view)!.label}</h1>
        </div>
        <DeckSwitcher />
      </header>
      <div className="md:max-w-md">
        <Segmented label="View" value={view} onChange={setView} options={VIEWS} />
      </div>

      {view === 'chapters' && (
        <>
          <p className="m-0 text-sm text-muted">Read the chapter in the book, skim the recap, then mark it as read. Its cards then join your daily reviews a few at a time.</p>
          <div className="flex flex-col gap-2.5">
            {chapters.map((ch) => (
              <Row key={ch.slug} ch={ch} cards={cards} tag={`Ch. ${ch.number} · ${ch.kind === 'design' ? 'Design' : 'Concept'}`} />
            ))}
          </div>
          <p className="m-0 text-xs text-muted">More chapters are added as you work through the book.</p>
        </>
      )}

      {view === 'blocks' && (
        <>
          <p className="m-0 text-sm text-muted">
            The components that come back in chapter after chapter. Each has a short recap, a diagram and a few cards; marking one read adds its cards to your reviews.
          </p>
          <div className="flex flex-col gap-2.5 md:grid md:grid-cols-2 md:gap-3">
            {blocks.map((b) => (
              <Row key={b.slug} ch={b} cards={cards} tag={`Used in ${b.usedIn.length} chapters`} />
            ))}
          </div>
        </>
      )}

      {view === 'grid' && <Grid cards={cards} />}
    </Page>
  )
}

function Row({ ch, cards, tag }: { ch: Chapter; cards: Map<string, CardState> | undefined; tag: string }) {
  const own = cardsOf(ch)
  const read = !!cards?.get(ch.slug)?.solved
  const learned = own.filter((k) => {
    const r = cards?.get(k.slug)?.lastRating
    return r && r !== 'again'
  }).length
  return (
    <div className="flex items-center gap-3 rounded-[18px] border border-line bg-surface p-4 transition-colors hover:border-line-2">
      <Link to={`/sd/${ch.slug}`} className="flex min-w-0 flex-1 flex-col gap-1.5">
        <span className="font-mono text-xs text-muted">{tag}</span>
        <span className="text-[16px] leading-snug font-semibold">{ch.title}</span>
        {ch.blurb && <span className="text-[13px] leading-snug text-ink-2">{ch.blurb}</span>}
        <div className="mt-1 flex items-center gap-2.5">
          <ProgressBar value={own.length ? learned / own.length : 0} color={learned === own.length && own.length ? 'bg-easy' : 'bg-accent'} className="h-1.5 flex-1" />
          <span className="font-mono text-xs text-muted">
            {learned}/{own.length} learned
          </span>
        </div>
      </Link>
      {read ? (
        <span aria-label="Read" className="flex h-9 w-9 flex-none items-center justify-center rounded-full bg-easy text-bg">
          <IconCheck size={17} strokeWidth={3} />
        </span>
      ) : (
        <button
          type="button"
          onClick={() => markChapterRead(ch.slug)}
          className="h-9 flex-none rounded-full border border-line-2 px-3 text-[12.5px] font-semibold text-accent hover:bg-surface-2"
        >
          Mark read
        </button>
      )}
    </div>
  )
}

/** Blocks (rows) × chapters (columns). A dot means the chapter uses the block; tap it to open the chapter. */
function Grid({ cards }: { cards: Map<string, CardState> | undefined }) {
  const used = new Set(blocks.flatMap((b) => b.usedIn.map((u) => u.chapter)))
  const cols = chapters.filter((c) => used.has(c.slug))
  return (
    <>
      <p className="m-0 text-sm text-muted">Which building blocks each chapter relies on. Tap a dot to open the chapter, or a block name to open the block. Green marks the ones you have read.</p>
      <section className="overflow-hidden rounded-[18px] border border-line bg-surface">
        <div className="overflow-x-auto overscroll-x-contain">
          <table className="border-separate border-spacing-0 text-left">
            <thead>
              <tr>
                <th scope="col" className="sticky left-0 z-10 min-w-[128px] border-b border-line bg-surface px-3 py-2.5 align-bottom text-xs font-semibold text-muted md:min-w-[170px]">
                  Block \ chapter
                </th>
                {cols.map((c) => {
                  const read = !!cards?.get(c.slug)?.solved
                  return (
                    <th key={c.slug} scope="col" className="w-[68px] min-w-[68px] border-b border-line px-1 py-2.5 align-bottom text-center">
                      <Link to={`/sd/${c.slug}`} className="flex flex-col items-center gap-0.5 hover:text-ink">
                        <span className={`font-mono text-[11px] ${read ? 'text-easy' : 'text-muted'}`}>Ch. {c.number}</span>
                        <span className="text-[11.5px] leading-tight font-semibold text-ink-2">{shortTitle(c)}</span>
                      </Link>
                    </th>
                  )
                })}
              </tr>
            </thead>
            <tbody>
              {blocks.map((b) => {
                const read = !!cards?.get(b.slug)?.solved
                const by = new Map(b.usedIn.map((u) => [u.chapter, u.note]))
                return (
                  <tr key={b.slug} className="group">
                    <th scope="row" className="sticky left-0 z-10 border-b border-line bg-surface px-3 py-2 text-left group-last:border-b-0">
                      <Link to={`/sd/${b.slug}`} className="flex items-center gap-2 text-[13px] leading-snug font-semibold hover:text-accent">
                        <span aria-hidden className={`h-2 w-2 flex-none rounded-full ${read ? 'bg-easy' : 'bg-line-2'}`} />
                        {b.title}
                      </Link>
                    </th>
                    {cols.map((c) => {
                      const note = by.get(c.slug)
                      return (
                        <td key={c.slug} className="border-b border-line p-0 text-center group-last:border-b-0">
                          {note ? (
                            <Link
                              to={`/sd/${c.slug}`}
                              title={note}
                              aria-label={`${b.title} in ${chapterBySlug.get(c.slug)?.title}: ${note}`}
                              className="flex h-11 items-center justify-center hover:bg-surface-2"
                            >
                              <span className="h-3 w-3 rounded-full bg-accent" />
                            </Link>
                          ) : (
                            <span className="flex h-11 items-center justify-center">
                              <span className="h-1 w-1 rounded-full bg-line" />
                            </span>
                          )}
                        </td>
                      )
                    })}
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </section>
    </>
  )
}
