import { Link } from 'react-router-dom'
import { IconCheck } from '../../components/icons'
import { DeckSwitcher } from '../../components/DeckSwitcher'
import { Page, ProgressBar } from '../../components/ui'
import { SD_DECK, cardsOf, chapters } from '../../content/sd'
import { useCards } from '../../data/hooks'
import { markChapterRead } from '../../data/sd'

/** System Design chapter list, in book order. */
export default function Chapters() {
  const cards = useCards(SD_DECK)
  return (
    <Page width="medium">
      <header className="flex flex-col gap-3 pt-1 md:flex-row md:items-end md:justify-between">
        <div className="flex flex-col gap-0.5">
          <span className="text-[13px] text-muted">System Design Interview, Vol. 1</span>
          <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">Chapters</h1>
        </div>
        <DeckSwitcher />
      </header>
      <p className="m-0 text-sm text-muted">Read the chapter in the book, skim the recap, then mark it as read. Its cards then join your daily reviews a few at a time.</p>
      <div className="flex flex-col gap-2.5">
        {chapters.map((ch) => {
          const own = cardsOf(ch)
          const read = !!cards?.get(ch.slug)?.solved
          const learned = own.filter((k) => {
            const r = cards?.get(k.slug)?.lastRating
            return r && r !== 'again'
          }).length
          return (
            <div key={ch.slug} className="flex items-center gap-3 rounded-[18px] border border-line bg-surface p-4 transition-colors hover:border-line-2">
              <Link to={`/sd/${ch.slug}`} className="flex min-w-0 flex-1 flex-col gap-1.5">
                <span className="font-mono text-xs text-muted">
                  Ch. {ch.number} · {ch.kind === 'design' ? 'Design' : 'Concept'}
                </span>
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
        })}
      </div>
      <p className="m-0 text-xs text-muted">More chapters are added as you work through the book.</p>
    </Page>
  )
}
