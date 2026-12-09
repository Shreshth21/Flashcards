import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { IconCheck } from '../../components/icons'
import { DeckHeader } from '../../components/DeckSwitcher'
import { Page, PillChoice } from '../../components/ui'
import { ProgressBar, TextTabs } from '../../components/ui/legacy'
import { SD_DECK, blocks, cardsOf, chapters, type Chapter } from '../../content/sd'
import { useCards } from '../../data/hooks'
import { markChapterRead } from '../../data/sd'
import type { CardState } from '../../data/types'

type View = 'chapters' | 'blocks'
const VIEWS: { value: View; label: string }[] = [
  { value: 'chapters', label: 'Chapters' },
  { value: 'blocks', label: 'Building blocks' },
]
type BlockSort = 'book' | 'used'
const SORT_KEY = 'sd-block-sort'

function readSort(): BlockSort {
  try {
    return localStorage.getItem(SORT_KEY) === 'used' ? 'used' : 'book'
  } catch {
    return 'book'
  }
}

/** System Design browse: the book's chapters and the building blocks they share. */
export default function Chapters() {
  const cards = useCards(SD_DECK)
  const [params, setParams] = useSearchParams()
  const p = params.get('view')
  // The old "grid" view now lives inside Building blocks ("Used in N chapters", sortable).
  const view: View = p === 'blocks' || p === 'grid' ? 'blocks' : 'chapters'
  const [sort, setSortState] = useState<BlockSort>(readSort)
  const setSort = (v: BlockSort) => {
    setSortState(v)
    try {
      localStorage.setItem(SORT_KEY, v)
    } catch {
      /* private mode */
    }
  }
  const sortedBlocks = sort === 'used' ? [...blocks].sort((a, b) => b.usedIn.length - a.usedIn.length) : blocks
  const setView = (v: View) => setParams(v === 'chapters' ? {} : { view: v }, { replace: true })

  return (
    <Page width="medium">
      <DeckHeader title="Browse" />
      <TextTabs
        label="View"
        value={view}
        onChange={setView}
        options={VIEWS}
        right={`${chapters.filter((c) => cards?.get(c.slug)?.solved).length} / ${chapters.length} read`}
      />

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
          <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
            <p className="m-0 min-w-0 flex-1 basis-60 text-sm text-muted">The components that come back in chapter after chapter. Mark one read to add its cards to your reviews.</p>
            <PillChoice label="Sort blocks" value={sort} onChange={setSort} options={[{ value: 'book', label: 'Book order' }, { value: 'used', label: 'Most used' }]} />
          </div>
          <div className="flex flex-col gap-2.5 md:grid md:grid-cols-2 md:gap-3">
            {sortedBlocks.map((b) => (
              <Row key={b.slug} ch={b} cards={cards} tag={b.usedIn.length ? `Used in ${b.usedIn.length} chapter${b.usedIn.length === 1 ? '' : 's'}` : 'General'} />
            ))}
          </div>
        </>
      )}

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
