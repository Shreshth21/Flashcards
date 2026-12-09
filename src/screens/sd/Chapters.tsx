import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { BROWSE_STATE, useListParams } from '../../components/browseList'
import { DeckHeader } from '../../components/DeckSwitcher'
import { Button, CheckMark, ChipGroup, Page, ProgressBar, TextTabs } from '../../components/ui'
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
  const [params, setParams] = useListParams()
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
  const setView = (v: View) => setParams(v === 'chapters' ? {} : { view: v })

  return (
    <Page>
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
          <p className="text-body text-text-muted">Read the chapter in the book, skim the recap, then mark it as read. Its cards then join your daily reviews a few at a time.</p>
          <div className="flex flex-col border-t border-border">
            {chapters.map((ch) => (
              <Row key={ch.slug} ch={ch} cards={cards} tag={`Ch. ${ch.number} · ${ch.kind === 'design' ? 'Design' : 'Concept'}`} />
            ))}
          </div>
          <p className="text-small text-text-muted">More chapters are added as you work through the book.</p>
        </>
      )}

      {view === 'blocks' && (
        <>
          <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
            <p className="min-w-0 flex-1 basis-60 text-body text-text-muted">The components that come back in chapter after chapter. Mark one read to add its cards to your reviews.</p>
            <ChipGroup label="Sort blocks" value={sort} onChange={setSort} options={[{ value: 'book', label: 'Book order' }, { value: 'used', label: 'Most used' }]} />
          </div>
          <div className="grid grid-cols-1 border-t border-border @xl:grid-cols-2 @xl:gap-x-10">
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
  const open = useLocation().pathname === `/sd/${ch.slug}`
  const read = !!cards?.get(ch.slug)?.solved
  const learned = own.filter((k) => {
    const r = cards?.get(k.slug)?.lastRating
    return r && r !== 'again'
  }).length
  return (
    <div className={`flex items-center gap-3 border-b border-border py-3 ${open ? '-mx-3 bg-surface-2 px-3' : ''}`}>
      <Link to={`/sd/${ch.slug}`} state={BROWSE_STATE} aria-current={open ? 'page' : undefined} className="flex min-w-0 flex-1 flex-col gap-1">
        <span className="text-small text-text-muted">{tag}</span>
        <span className="text-body font-semibold text-text">{ch.title}</span>
        {ch.blurb && <span className="text-small text-text-2">{ch.blurb}</span>}
        <span className="mt-1 flex items-center gap-3">
          <span className="max-w-48 flex-1">
            <ProgressBar size="sm" value={own.length ? learned / own.length : 0} tone={learned === own.length && own.length ? 'success' : 'accent'} label={`${ch.title}: cards learned`} />
          </span>
          <span className="text-small text-text-muted tabular-nums">
            {learned}/{own.length} learned
          </span>
        </span>
      </Link>
      {read ? (
        <span className="flex w-24 flex-none justify-center">
          <CheckMark done label="Read" />
        </span>
      ) : (
        <Button variant="secondary" size="sm" onClick={() => markChapterRead(ch.slug)} className="w-24">
          Mark read
        </Button>
      )}
    </div>
  )
}
