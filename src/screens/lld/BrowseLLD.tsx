import { useState } from 'react'
import { useLocation } from 'react-router-dom'
import { BROWSE_STATE, useListParams } from '../../components/browseList'
import { DeckHeader } from '../../components/DeckSwitcher'
import { Badge, CheckToggle, ConfirmSheet, GroupHeader, ListRow, Page, RowCard, TextTabs } from '../../components/ui'
import type { Chapter } from '../../content/chapterDeck'
import { DIFFICULTIES, LLD_GROUPS, lld } from '../../content/lld'
import type { Difficulty } from '../../content/types'
import { useCards } from '../../data/hooks'
import { markChapterRead, unmarkChapterRead } from '../../data/sd'

type View = 'problems' | 'patterns'
const VIEWS: { value: View; label: string }[] = [
  { value: 'problems', label: 'Problems' },
  { value: 'patterns', label: 'Patterns' },
]
const BADGE: Record<string, Difficulty> = { easy: 'Easy', medium: 'Medium', hard: 'Hard' }

/** LLD browse: the machine-coding problems by difficulty, and the patterns and principles they use. */
export default function BrowseLLD() {
  const cards = useCards(lld.id)
  const { pathname } = useLocation()
  const [params, setParams] = useListParams()
  const view: View = params.get('view') === 'patterns' ? 'patterns' : 'problems'
  const setView = (v: View) => setParams(v === 'problems' ? {} : { view: v })
  const [unmarkFor, setUnmarkFor] = useState<Chapter | null>(null)
  const done = (c: Chapter) => !!cards?.get(c.slug)?.solved
  const count = (list: Chapter[]) => list.filter(done).length

  const row = (ch: Chapter, meta: string | undefined, isProblem: boolean) => {
    const isDone = done(ch)
    return (
      <ListRow
        key={ch.slug}
        to={lld.chapterPath(ch.slug)}
        state={BROWSE_STATE}
        current={pathname === lld.chapterPath(ch.slug)}
        chevron={false}
        title={ch.title}
        subtitle={meta}
        trailing={isProblem && ch.difficulty ? <Badge difficulty={BADGE[ch.difficulty]} /> : undefined}
        {...{
          [isProblem ? 'before' : 'after']: (
            <CheckToggle
              done={isDone}
              onClick={() => (isDone ? setUnmarkFor(ch) : markChapterRead(ch.slug, lld))}
              label={isDone ? `${ch.title}: ${isProblem ? 'solved' : 'read'}. Tap to unmark` : `Mark ${ch.title} as ${isProblem ? 'solved' : 'read'}`}
            />
          ),
        }}
      />
    )
  }

  const patternMeta = (ch: Chapter) => {
    const used = ch.usedIn.length ? `Used in ${ch.usedIn.length} problem${ch.usedIn.length === 1 ? '' : 's'}` : 'General'
    if (!ch.hasContent) return `${used} · write-up coming`
    const own = lld.cardsOf(ch)
    if (!done(ch)) return `${used} · ${own.length} card${own.length === 1 ? '' : 's'}`
    const learned = own.filter((k) => {
      const r = cards?.get(k.slug)?.lastRating
      return r && r !== 'again'
    }).length
    return `${used} · ${learned}/${own.length} learned`
  }

  return (
    <Page>
      <DeckHeader title="Browse" />
      <TextTabs
        label="View"
        value={view}
        onChange={setView}
        options={VIEWS}
        right={view === 'patterns' ? `${count(lld.blocks)}/${lld.blocks.length} read` : `${count(lld.chapters)}/${lld.chapters.length} solved`}
      />

      {view === 'problems' && (
        <div className="flex flex-col gap-5">
          {DIFFICULTIES.map((d) => {
            const items = lld.chapters.filter((c) => c.difficulty === d.id)
            const solved = count(items)
            return (
              <section key={d.id} className="flex flex-col gap-2">
                <GroupHeader title={d.label} meta={`${solved}/${items.length}`} progress={items.length ? solved / items.length : 0} progressLabel={`${d.label}: solved`} />
                <RowCard>{items.map((ch) => row(ch, ch.hasContent ? undefined : 'Write-up coming', true))}</RowCard>
              </section>
            )
          })}
        </div>
      )}

      {view === 'patterns' && (
        <div className="grid grid-cols-1 items-start gap-x-6 gap-y-5 @xl:grid-cols-2">
          {LLD_GROUPS.map((g) => {
            const items = lld.blocks.filter((c) => c.group === g)
            if (!items.length) return null
            const read = count(items)
            return (
              <section key={g} className="flex flex-col gap-2">
                <GroupHeader title={g} meta={`${read}/${items.length}`} progress={read / items.length} progressLabel={`${g}: read`} />
                <RowCard>{items.map((ch) => row(ch, patternMeta(ch), false))}</RowCard>
              </section>
            )
          })}
        </div>
      )}

      <ConfirmSheet
        open={!!unmarkFor}
        onClose={() => setUnmarkFor(null)}
        title={`Unmark ${unmarkFor?.title ?? ''} as ${unmarkFor?.kind === 'block' ? 'read' : 'solved'}?`}
        confirmLabel="Unmark"
        onConfirm={async () => {
          if (unmarkFor) await unmarkChapterRead(unmarkFor.slug, lld)
          setUnmarkFor(null)
        }}
      >
        <p>Its cards leave your reviews. Their history is kept, so marking it again picks up where you left off.</p>
      </ConfirmSheet>
    </Page>
  )
}
