import { useState } from 'react'
import { useLocation } from 'react-router-dom'
import { BROWSE_STATE, useListParams } from '../../components/browseList'
import { DeckHeader } from '../../components/DeckSwitcher'
import { CheckToggle, ChipGroup, ConfirmSheet, GroupHeader, IndexTile, ListRow, Page, RowCard, TextTabs } from '../../components/ui'
import { SD_DECK, blocks, cardsOf, chapters, type Chapter } from '../../content/sd'
import { useCards } from '../../data/hooks'
import { markChapterRead, unmarkChapterRead } from '../../data/sd'
import type { CardState } from '../../data/types'

type View = 'chapters' | 'blocks'
const VIEWS: { value: View; label: string }[] = [
  { value: 'chapters', label: 'Chapters' },
  { value: 'blocks', label: 'Building blocks' },
]
/** The book's two volumes; each chapter's catalog entry names its volume. */
const VOLUMES = ['Volume 1', 'Volume 2']
type BlockSort = 'book' | 'used'
const SORT_KEY = 'sd-block-sort'

function readSort(): BlockSort {
  try {
    return localStorage.getItem(SORT_KEY) === 'used' ? 'used' : 'book'
  } catch {
    return 'book'
  }
}

/** HLD browse: the book's chapters, grouped by volume, and the building blocks they share. */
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

  const readCount = (list: Chapter[]) => list.filter((c) => cards?.get(c.slug)?.solved).length
  const [unmarkFor, setUnmarkFor] = useState<Chapter | null>(null)
  const row = (ch: Chapter, n: number, kind: string) => <Row key={ch.slug} ch={ch} n={n} kind={kind} cards={cards} onUnmark={setUnmarkFor} />

  return (
    <Page>
      <DeckHeader title="Browse" />
      <TextTabs
        label="View"
        value={view}
        onChange={setView}
        options={VIEWS}
        right={view === 'blocks' ? `${readCount(blocks)}/${blocks.length} read` : `${readCount(chapters)}/${chapters.length} read`}
      />

      {view === 'chapters' && (
        <div className="flex flex-col gap-5">
          {VOLUMES.map((v) => {
            const items = chapters.filter((c) => (c.group ?? VOLUMES[0]) === v)
            const read = readCount(items)
            return (
              <section key={v} className="flex flex-col gap-2">
                <GroupHeader title={v} meta={`${read}/${items.length}`} progress={items.length ? read / items.length : 0} progressLabel={`${v}: read`} />
                <RowCard>{items.map((ch) => row(ch, ch.number, ch.kind === 'design' ? 'Design' : 'Concept'))}</RowCard>
              </section>
            )
          })}
        </div>
      )}

      {view === 'blocks' && (
        <>
          <ChipGroup label="Sort blocks" value={sort} onChange={setSort} options={[{ value: 'book', label: 'Book order' }, { value: 'used', label: 'Most used' }]} />
          <RowCard>
            {sortedBlocks.map((b) => row(b, blocks.indexOf(b) + 1, b.usedIn.length ? `Used in ${b.usedIn.length} chapter${b.usedIn.length === 1 ? '' : 's'}` : 'General'))}
          </RowCard>
        </>
      )}

      <ConfirmSheet
        open={!!unmarkFor}
        onClose={() => setUnmarkFor(null)}
        title={`Unmark ${unmarkFor?.title ?? ''} as read?`}
        confirmLabel="Unmark"
        onConfirm={async () => {
          if (unmarkFor) await unmarkChapterRead(unmarkFor.slug)
          setUnmarkFor(null)
        }}
      >
        <p>Its cards leave your reviews. Their history is kept, so marking it again picks up where you left off.</p>
      </ConfirmSheet>
    </Page>
  )
}

/**
 * One chapter or building block: its number in the book, the title, and a meta line (kind or where
 * it is used, then its card count, or how many are learned once read). The tick marks it read
 * (unmarking asks first); the rest of the row opens it.
 */
function Row({ ch, n, kind, cards, onUnmark }: { ch: Chapter; n: number; kind: string; cards: Map<string, CardState> | undefined; onUnmark: (ch: Chapter) => void }) {
  const own = cardsOf(ch)
  const { pathname } = useLocation()
  const read = !!cards?.get(ch.slug)?.solved
  const learned = own.filter((k) => {
    const r = cards?.get(k.slug)?.lastRating
    return r && r !== 'again'
  }).length
  const count = read ? `${learned}/${own.length} learned` : `${own.length} card${own.length === 1 ? '' : 's'}`
  return (
    <ListRow
      to={`/sd/${ch.slug}`}
      state={BROWSE_STATE}
      current={pathname === `/sd/${ch.slug}`}
      chevron={false}
      leading={<IndexTile n={n} active={read} />}
      title={ch.title}
      subtitle={`${kind} · ${count}`}
      after={<CheckToggle done={read} onClick={() => (read ? onUnmark(ch) : markChapterRead(ch.slug))} label={read ? `${ch.title}: read. Tap to unmark` : `Mark ${ch.title} as read`} />}
    />
  )
}
