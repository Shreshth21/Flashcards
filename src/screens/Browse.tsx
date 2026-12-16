import { useEffect, useMemo, useState, type MouseEvent, type ReactNode } from 'react'
import { useLocation } from 'react-router-dom'
import { BROWSE_STATE, useListParams } from '../components/browseList'
import { IconFilter, IconSearch } from '../components/icons'
import { SolveSheet } from '../components/problem'
import { DeckPanes } from '../components/DeckPanes'
import { DeckHeader } from '../components/DeckSwitcher'
import Chapters from './sd/Chapters'
import BrowseLLD from './lld/BrowseLLD'
import BrowseTech from './tech/BrowseTech'
import PatternList from './PatternList'
import { Badge, Button, CheckToggle, Chip, ChipGroup, ConfirmSheet, EmptyState, GroupHeader, IconButton, ListRow, Page, RowCard, SectionLabel, Sheet, TextField, TextTabs } from '../components/ui'
import { allTags, categories, problems } from '../content'
import type { Difficulty, Problem } from '../content/types'
import { markSolved, markSolvedBulk, unmarkSolved } from '../data/actions'
import { useCards, useReviews } from '../data/hooks'
import type { CardState } from '../data/types'

type Status = 'all' | 'solved' | 'todo'
type Rev = 'any' | 'not' | 'done' | 'shaky'
type Sort = 'roadmap' | 'difficulty' | 'due' | 'weakest'
interface Filters {
  q: string
  status: Status
  cats: string[]
  tags: string[]
  tagMode: 'any' | 'all'
  diffs: Difficulty[]
  sort: Sort
  rev: Rev
}
const DEFAULT: Filters = { q: '', status: 'all', cats: [], tags: [], tagMode: 'any', diffs: [], sort: 'roadmap', rev: 'any' }
const STORE = 'browse-filters'

function revOf(last: Map<string, { missed: boolean }>, slug: string): Rev {
  const l = last.get(slug)
  return !l ? 'not' : l.missed ? 'shaky' : 'done'
}

function loadFilters(): Filters {
  try {
    const raw = localStorage.getItem(STORE)
    return raw ? { ...DEFAULT, ...JSON.parse(raw), q: '' } : DEFAULT
  } catch {
    return DEFAULT
  }
}

const toggle = <T,>(arr: T[], v: T) => (arr.includes(v) ? arr.filter((x) => x !== v) : [...arr, v])
const DIFF_RANK: Record<Difficulty, number> = { Easy: 0, Medium: 1, Hard: 2 }

/** Category sections the user has collapsed, remembered on the device (everything starts open). */
const COLLAPSED = 'browse-collapsed'
function loadCollapsed(): string[] {
  try {
    const raw = localStorage.getItem(COLLAPSED)
    const v: unknown = raw ? JSON.parse(raw) : []
    return Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : []
  } catch {
    return []
  }
}
function saveCollapsed(ids: string[]) {
  try {
    localStorage.setItem(COLLAPSED, JSON.stringify(ids))
  } catch {
    /* storage unavailable: sections just won't stay collapsed */
  }
}

export default function Browse() {
  return <DeckPanes dsa={() => <BrowseDSA />} sd={() => <Chapters />} lld={() => <BrowseLLD />} tech={() => <BrowseTech />} />
}

function BrowseDSA() {
  const [params, setParams] = useListParams()
  const { pathname } = useLocation()
  const [f, setF] = useState<Filters>(() => {
    const base = loadFilters()
    const cat = params.get('cat')
    return cat ? { ...base, cats: [cat] } : base
  })
  const [moreOpen, setMoreOpen] = useState(false)
  const [solveFor, setSolveFor] = useState<Problem | null>(null)
  const [unmarkFor, setUnmarkFor] = useState<Problem | null>(null)
  const [bulkFor, setBulkFor] = useState<{ name: string; slugs: string[] } | null>(null)
  const [collapsed, setCollapsedState] = useState<string[]>(loadCollapsed)
  const setCollapsed = (ids: string[]) => {
    setCollapsedState(ids)
    saveCollapsed(ids)
  }
  const cards = useCards()

  useEffect(() => {
    try {
      localStorage.setItem(STORE, JSON.stringify(f))
    } catch {
      /* storage unavailable: filters just won't persist */
    }
    if (params.get('cat')) setParams({})
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [f])

  const solved = (p: Problem) => !!cards?.get(p.slug)?.solved
  const solvedCount = problems.filter(solved).length
  const view = params.get('view') === 'patterns' ? 'patterns' : 'problems'
  const viewTabs = (
    <TextTabs
      label="View"
      value={view}
      onChange={(v) => setParams(v === 'patterns' ? { view: 'patterns' } : {})}
      options={[
        { value: 'problems', label: 'Problems' },
        { value: 'patterns', label: 'Patterns' },
      ]}
    />
  )

  const reviews = useReviews()
  const lastRating = useMemo(() => {
    // Latest rating per problem, for the Revision filter.
    const m = new Map<string, { at: number; missed: boolean }>()
    for (const r of reviews ?? []) {
      const cur = m.get(r.slug)
      if (!cur || r.reviewedAt > cur.at) m.set(r.slug, { at: r.reviewedAt, missed: r.rating === 'again' })
    }
    return m
  }, [reviews])

  const list = useMemo(() => {
    const q = f.q.trim().toLowerCase()
    const out = problems.filter((p) => {
      const isSolved = !!cards?.get(p.slug)?.solved
      if (f.status === 'solved' && !isSolved) return false
      if (f.status === 'todo' && isSolved) return false
      if (f.rev !== 'any' && (!isSolved || revOf(lastRating, p.slug) !== f.rev)) return false
      if (q && !p.title.toLowerCase().includes(q) && String(p.id) !== q) return false
      if (f.cats.length && !f.cats.includes(p.category)) return false
      if (f.diffs.length && !f.diffs.includes(p.difficulty)) return false
      if (f.tags.length) {
        const t = p.tags
        if (f.tagMode === 'all' ? !f.tags.every((x) => t.includes(x)) : !f.tags.some((x) => t.includes(x))) return false
      }
      return true
    })
    const card = (p: Problem): CardState | undefined => cards?.get(p.slug)
    if (f.sort === 'difficulty') out.sort((a, b) => DIFF_RANK[a.difficulty] - DIFF_RANK[b.difficulty] || a.order - b.order)
    if (f.sort === 'due')
      out.sort((a, b) => (card(a)?.solved && card(a)?.fsrs ? card(a)!.fsrs!.due : Infinity) - (card(b)?.solved && card(b)?.fsrs ? card(b)!.fsrs!.due : Infinity))
    if (f.sort === 'weakest') {
      const w = (p: Problem) => {
        const c = card(p)
        if (!c?.solved) return 9
        return c.lastRating === 'again' ? 0 : c.lastRating === 'hard' ? 1 : c.lastRating === undefined ? 2 : c.lastRating === 'good' ? 3 : 4
      }
      out.sort((a, b) => w(a) - w(b) || a.order - b.order)
    }
    return out
  }, [f, cards, lastRating])

  const groups = f.sort === 'roadmap'
    ? categories.map((c) => ({ cat: c, items: list.filter((p) => p.category === c.id) })).filter((g) => g.items.length)
    : [{ cat: null, items: list }]

  const filterCount = f.cats.length + f.tags.length + f.diffs.length + (f.sort !== 'roadmap' ? 1 : 0) + (f.rev !== 'any' ? 1 : 0)
  // While searching or filtering, every section with a match is shown open.
  const forceOpen = f.q.trim() !== '' || f.cats.length + f.tags.length + f.diffs.length > 0
  const isOpen = (id: string) => forceOpen || !collapsed.includes(id)
  const grouped = f.sort === 'roadmap' && groups.length > 0
  const anyOpen = groups.some((g) => g.cat && isOpen(g.cat.id))
  const toggleSection = (id: string, e: MouseEvent<HTMLButtonElement>) => {
    if (isOpen(id)) {
      // Collapsing a section scrolled past its top: bring its header back to where it sticks,
      // so the rows below don't jump up under the finger.
      // On laptops the list scrolls inside its own pane rather than the window.
      const section = e.currentTarget.closest('section')
      const pane = e.currentTarget.closest('[data-scroll-pane]')
      const top = (section?.getBoundingClientRect().top ?? 0) - (pane?.getBoundingClientRect().top ?? 0)
      if (top < 0) (pane ?? window).scrollBy(0, top)
      setCollapsed([...collapsed, id])
    } else setCollapsed(collapsed.filter((x) => x !== id))
  }

  const filterGroups = (
    <>
      <FilterGroup title="Sort">
        {(
          [
            ['roadmap', 'NeetCode order'],
            ['difficulty', 'Difficulty'],
            ['due', 'Next due'],
            ['weakest', 'Weakest first'],
          ] as [Sort, string][]
        ).map(([v, l]) => (
          <Chip key={v} selected={f.sort === v} onClick={() => setF({ ...f, sort: v })}>
            {l}
          </Chip>
        ))}
      </FilterGroup>
      <FilterGroup title="Revision">
        {(
          [
            ['not', 'Not revised yet'],
            ['done', 'Revised'],
            ['shaky', 'Missed last time'],
          ] as [Rev, string][]
        ).map(([v, l]) => (
          <Chip key={v} selected={f.rev === v} onClick={() => setF({ ...f, rev: f.rev === v ? 'any' : v })}>
            {l}
          </Chip>
        ))}
      </FilterGroup>
      <FilterGroup title="Difficulty">
        {(['Easy', 'Medium', 'Hard'] as Difficulty[]).map((d) => (
          <Chip key={d} selected={f.diffs.includes(d)} onClick={() => setF({ ...f, diffs: toggle(f.diffs, d) })}>
            {d}
          </Chip>
        ))}
      </FilterGroup>
      <FilterGroup title="Category">
        {categories.map((c) => (
          <Chip key={c.id} selected={f.cats.includes(c.id)} onClick={() => setF({ ...f, cats: toggle(f.cats, c.id) })}>
            {c.name}
          </Chip>
        ))}
      </FilterGroup>
      <FilterGroup
        title="Tags"
        extra={
          <Button variant="ghost" size="sm" onClick={() => setF({ ...f, tagMode: f.tagMode === 'any' ? 'all' : 'any' })} className="-my-2 -mr-3">
            Match {f.tagMode === 'any' ? 'any' : 'all'}
          </Button>
        }
      >
        {allTags.length === 0 && <span className="text-small text-text-muted">Tags appear once write-ups are added.</span>}
        {allTags.map((t) => (
          <Chip key={t} selected={f.tags.includes(t)} onClick={() => setF({ ...f, tags: toggle(f.tags, t) })}>
            {t}
          </Chip>
        ))}
      </FilterGroup>
    </>
  )

  if (view === 'patterns')
    return (
      <Page>
        <DeckHeader title="Browse" />
        {viewTabs}
        <PatternList />
      </Page>
    )

  return (
    <Page>
      <DeckHeader title="Browse" />
      {viewTabs}

      <div className="flex flex-col gap-4">
        <div className="flex min-w-0 flex-1 flex-col gap-3">
          <div className="flex gap-2">
            <div className="min-w-0 flex-1">
              <TextField
                leading={<IconSearch size={18} />}
                value={f.q}
                onChange={(e) => setF({ ...f, q: e.target.value })}
                placeholder="Search title or number"
                aria-label="Search problems"
              />
            </div>
            <IconButton label={filterCount > 0 ? `Filters, ${filterCount} on` : 'Filters'} onClick={() => setMoreOpen(true)} className="relative">
              <IconFilter size={19} />
              {filterCount > 0 && (
                <span className="absolute -top-1 -right-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-accent px-1 text-micro text-on-accent">{filterCount}</span>
              )}
            </IconButton>
          </div>

          <div className="row-fit flex items-center justify-between gap-1">
            <ChipGroup
              label="Status"
              value={f.status}
              onChange={(status) => setF({ ...f, status })}
              options={[
                { value: 'all', label: `All ${problems.length}` },
                { value: 'solved', label: `Solved ${solvedCount}` },
                { value: 'todo', label: `To do ${problems.length - solvedCount}` },
              ]}
            />
            {grouped && !forceOpen && (
              <Button variant="ghost" muted size="sm" onClick={() => setCollapsed(anyOpen ? categories.map((c) => c.id) : [])} className="-mr-3">
                {anyOpen ? 'Collapse all' : 'Expand all'}
              </Button>
            )}
          </div>

          {filterCount > 0 && (
            <div className="flex flex-wrap items-center gap-2">
              {f.cats.map((id) => (
                <Chip key={id} selected onClick={() => setF({ ...f, cats: toggle(f.cats, id) })}>
                  {categories.find((c) => c.id === id)?.name} ×
                </Chip>
              ))}
              {f.tags.map((t) => (
                <Chip key={t} selected onClick={() => setF({ ...f, tags: toggle(f.tags, t) })}>
                  {t} ×
                </Chip>
              ))}
              {f.diffs.map((d) => (
                <Chip key={d} selected onClick={() => setF({ ...f, diffs: toggle(f.diffs, d) })}>
                  {d} ×
                </Chip>
              ))}
              {f.rev !== 'any' && (
                <Chip selected onClick={() => setF({ ...f, rev: 'any' })}>
                  {f.rev === 'not' ? 'Not revised yet' : f.rev === 'done' ? 'Revised' : 'Missed last time'} ×
                </Chip>
              )}
              <Button variant="ghost" muted size="sm" onClick={() => setF({ ...DEFAULT, q: f.q, status: f.status })}>
                Clear
              </Button>
            </div>
          )}

          <div className="flex flex-col gap-5">
            {groups.map(({ cat, items }) => {
              const unsolvedInGroup = items.filter((p) => !solved(p))
              const open = !cat || isOpen(cat.id)
              const bodyId = cat ? `browse-cat-${cat.id}` : undefined
              const done = cat ? problems.filter((p) => p.category === cat.id && solved(p)).length : 0
              return (
                <section key={cat?.id ?? 'all'} className="flex flex-col gap-2">
                  {cat && (
                    <GroupHeader
                      className="sticky top-0 z-sticky bg-bg/95 pb-1 backdrop-blur"
                      title={cat.name}
                      meta={`${done}/${cat.count}`}
                      progress={cat.count ? done / cat.count : 0}
                      progressLabel={`${cat.name}: solved`}
                      fold={{ open, onToggle: (e) => toggleSection(cat.id, e), disabled: forceOpen, controls: bodyId }}
                      action={
                        unsolvedInGroup.length > 0 && (
                          <Button variant="ghost" muted size="sm" onClick={() => setBulkFor({ name: cat.name, slugs: unsolvedInGroup.map((p) => p.slug) })} className="-mr-3">
                            Mark all solved
                          </Button>
                        )
                      }
                    />
                  )}
                  {/* Rows stay mounted and fold with a grid-rows transition, so toggling never re-lays the list. */}
                  <div id={bodyId} inert={!open} className={`fold ${open ? 'fold-open' : 'fold-closed'}`}>
                    <div className="min-h-0 overflow-hidden">
                      <RowCard>
                        {cat && !forceOpen && (
                          <ListRow to={`/topic/${cat.id}`} state={BROWSE_STATE} current={pathname === `/topic/${cat.id}`} title="Overview" subtitle="Quick recap" />
                        )}
                        {items.map((p) => {
                          const isSolved = solved(p)
                          return (
                            <ListRow
                              key={p.slug}
                              to={`/p/${p.slug}`}
                              state={BROWSE_STATE}
                              current={pathname === `/p/${p.slug}`}
                              chevron={false}
                              before={
                                <CheckToggle
                                  done={isSolved}
                                  onClick={() => (isSolved ? setUnmarkFor(p) : setSolveFor(p))}
                                  label={isSolved ? `${p.title}: solved. Tap to unmark` : `Mark ${p.title} as solved`}
                                />
                              }
                              title={p.title}
                              subtitle={p.hasContent ? undefined : 'Write-up coming'}
                              trailing={<Badge difficulty={p.difficulty} />}
                            />
                          )
                        })}
                      </RowCard>
                    </div>
                  </div>
                </section>
              )
            })}
            {list.length === 0 && (
              <div>
                <EmptyState
                  title="No problems match"
                  action={
                    <Button variant="secondary" onClick={() => setF({ ...DEFAULT, status: f.status })} className="self-start">
                      Clear search and filters
                    </Button>
                  }
                >
                  Try another search, or clear the filters.
                </EmptyState>
              </div>
            )}
          </div>
        </div>
      </div>

      <Sheet open={moreOpen} onClose={() => setMoreOpen(false)} title="Filters">
        <div className="-mx-3 flex max-h-sheet-body flex-col gap-5 overflow-y-auto px-3 pb-4">{filterGroups}</div>
        <Button block onClick={() => setMoreOpen(false)} className="mb-2">
          Show {list.length} {list.length === 1 ? "problem" : "problems"}
        </Button>
      </Sheet>

      <SolveSheet
        open={!!solveFor}
        title={solveFor ? `How did ${solveFor.title} go?` : ''}
        onClose={() => setSolveFor(null)}
        onPick={async (q) => {
          if (solveFor) await markSolved(solveFor.slug, q)
          setSolveFor(null)
        }}
      />

      <ConfirmSheet
        open={!!unmarkFor}
        onClose={() => setUnmarkFor(null)}
        title={`Unmark ${unmarkFor?.title ?? ''}?`}
        confirmLabel="Unmark"
        onConfirm={async () => {
          if (unmarkFor) await unmarkSolved(unmarkFor.slug)
          setUnmarkFor(null)
        }}
      >
        <p>It leaves your reviews. Its history is kept, so marking it again picks up where you left off.</p>
      </ConfirmSheet>

      <ConfirmSheet
        open={!!bulkFor}
        onClose={() => setBulkFor(null)}
        title={`Mark ${bulkFor?.slugs.length ?? 0} in ${bulkFor?.name ?? ''} as solved?`}
        confirmLabel="Mark all solved"
        onConfirm={async () => {
          if (bulkFor) await markSolvedBulk(bulkFor.slugs)
          setBulkFor(null)
        }}
      >
        <p>Their first reviews are spread over the coming days at your daily pace, so they don't all land today.</p>
      </ConfirmSheet>
    </Page>
  )
}

function FilterGroup({ title, extra, children }: { title: string; extra?: ReactNode; children: ReactNode }) {
  return (
    <div className="flex flex-col gap-2">
      <div className="row-fit flex min-h-5 items-center justify-between">
        <SectionLabel as="p" className="min-w-1/3 flex-1">{title}</SectionLabel>
        {extra}
      </div>
      <div className="flex flex-wrap gap-2">{children}</div>
    </div>
  )
}
