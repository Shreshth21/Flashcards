import { useEffect, useMemo, useState, type MouseEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { IconCheck, IconChevron, IconFilter, IconSearch } from '../components/icons'
import { SolveSheet } from '../components/problem'
import { DeckPanes } from '../components/DeckPanes'
import { DeckHeader } from '../components/DeckSwitcher'
import Chapters from './sd/Chapters'
import PatternList from './PatternList'
import { ConfirmSheet, Page, PillChoice, Sheet } from '../components/ui'
import { Chip, TextTabs } from '../components/ui/legacy'
import { allTags, categories, problems } from '../content'
import { patternName, patternOf } from '../content/patterns'
import type { Difficulty, Problem } from '../content/types'
import { markSolved, markSolvedBulk, unmarkSolved } from '../data/actions'
import { useCards } from '../data/hooks'
import type { CardState } from '../data/types'

type Status = 'all' | 'solved' | 'todo'
type Sort = 'roadmap' | 'difficulty' | 'due' | 'weakest'
interface Filters {
  q: string
  status: Status
  cats: string[]
  tags: string[]
  tagMode: 'any' | 'all'
  diffs: Difficulty[]
  sort: Sort
}
const DEFAULT: Filters = { q: '', status: 'all', cats: [], tags: [], tagMode: 'any', diffs: [], sort: 'roadmap' }
const STORE = 'browse-filters'

function loadFilters(): Filters {
  try {
    const raw = localStorage.getItem(STORE)
    return raw ? { ...DEFAULT, ...JSON.parse(raw), q: '' } : DEFAULT
  } catch {
    return DEFAULT
  }
}

const diffDot: Record<Difficulty, string> = { Easy: 'bg-easy', Medium: 'bg-medium', Hard: 'bg-hard' }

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
  return <DeckPanes dsa={() => <BrowseDSA />} sd={() => <Chapters />} />
}

function BrowseDSA() {
  const [params, setParams] = useSearchParams()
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
    if (params.get('cat')) setParams({}, { replace: true })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [f])

  const solved = (p: Problem) => !!cards?.get(p.slug)?.solved
  const solvedCount = problems.filter(solved).length
  const view = params.get('view') === 'patterns' ? 'patterns' : 'problems'
  const viewTabs = (
    <TextTabs
      label="View"
      value={view}
      onChange={(v) => setParams(v === 'patterns' ? { view: 'patterns' } : {}, { replace: true })}
      options={[
        { value: 'problems', label: 'Problems' },
        { value: 'patterns', label: 'Patterns' },
      ]}
      right={`${solvedCount} solved · ${problems.length - solvedCount} to go`}
    />
  )

  const list = useMemo(() => {
    const q = f.q.trim().toLowerCase()
    const out = problems.filter((p) => {
      const isSolved = !!cards?.get(p.slug)?.solved
      if (f.status === 'solved' && !isSolved) return false
      if (f.status === 'todo' && isSolved) return false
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
  }, [f, cards])

  const groups = f.sort === 'roadmap'
    ? categories.map((c) => ({ cat: c, items: list.filter((p) => p.category === c.id) })).filter((g) => g.items.length)
    : [{ cat: null, items: list }]

  const filterCount = f.cats.length + f.tags.length + f.diffs.length + (f.sort !== 'roadmap' ? 1 : 0)
  // While searching or filtering, every section with a match is shown open.
  const forceOpen = f.q.trim() !== '' || f.cats.length + f.tags.length + f.diffs.length > 0
  const isOpen = (id: string) => forceOpen || !collapsed.includes(id)
  const grouped = f.sort === 'roadmap' && groups.length > 0
  const anyOpen = groups.some((g) => g.cat && isOpen(g.cat.id))
  const toggleSection = (id: string, e: MouseEvent<HTMLButtonElement>) => {
    if (isOpen(id)) {
      // Collapsing a section scrolled past its top: bring its header back to where it sticks,
      // so the rows below don't jump up under the finger.
      const section = e.currentTarget.closest('section')
      const top = section?.getBoundingClientRect().top ?? 0
      if (top < 0) window.scrollBy(0, top)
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
          <Chip key={v} active={f.sort === v} onClick={() => setF({ ...f, sort: v })}>
            {l}
          </Chip>
        ))}
      </FilterGroup>
      <FilterGroup title="Difficulty">
        {(['Easy', 'Medium', 'Hard'] as Difficulty[]).map((d) => (
          <Chip key={d} active={f.diffs.includes(d)} onClick={() => setF({ ...f, diffs: toggle(f.diffs, d) })}>
            {d}
          </Chip>
        ))}
      </FilterGroup>
      <FilterGroup title="Category">
        {categories.map((c) => (
          <Chip key={c.id} active={f.cats.includes(c.id)} onClick={() => setF({ ...f, cats: toggle(f.cats, c.id) })}>
            {c.name}
          </Chip>
        ))}
      </FilterGroup>
      <FilterGroup
        title="Tags"
        extra={
          <button type="button" onClick={() => setF({ ...f, tagMode: f.tagMode === 'any' ? 'all' : 'any' })} className="text-xs font-semibold text-accent">
            Match {f.tagMode === 'any' ? 'any' : 'all'}
          </button>
        }
      >
        {allTags.length === 0 && <span className="text-xs text-muted">Tags appear once write-ups are added.</span>}
        {allTags.map((t) => (
          <Chip key={t} active={f.tags.includes(t)} onClick={() => setF({ ...f, tags: toggle(f.tags, t) })}>
            {t}
          </Chip>
        ))}
      </FilterGroup>
    </>
  )

  if (view === 'patterns')
    return (
      <Page className="gap-3">
        <DeckHeader title="Browse" />
        {viewTabs}
        <PatternList />
      </Page>
    )

  return (
    <Page className="gap-3">
      <DeckHeader title="Browse" />
      {viewTabs}

      <div className="flex flex-col gap-3 lg:grid lg:grid-cols-[260px_minmax(0,1fr)] lg:items-start lg:gap-8">
      <aside aria-label="Filters" className="hidden max-h-[calc(100dvh-4rem)] flex-col gap-5 overflow-y-auto rounded-[20px] border border-line bg-surface p-5 lg:sticky lg:top-8 lg:flex">
        <div className="flex items-center justify-between">
          <span className="text-[15px] font-semibold">Filters</span>
          {filterCount > 0 && (
            <button type="button" onClick={() => setF({ ...DEFAULT, q: f.q, status: f.status })} className="text-xs text-muted hover:text-ink">
              Clear
            </button>
          )}
        </div>
        {filterGroups}
      </aside>
      <div className="flex min-w-0 flex-col gap-3">
      <div className="flex gap-2">
        <label className="flex h-11 min-w-0 flex-1 items-center gap-2 rounded-xl border border-line bg-surface px-3 text-muted">
          <IconSearch size={18} />
          <input
            value={f.q}
            onChange={(e) => setF({ ...f, q: e.target.value })}
            placeholder="Search title or number"
            aria-label="Search problems"
            className="min-w-0 flex-1 bg-transparent text-[15px] text-ink outline-none"
          />
        </label>
        <button
          type="button"
          onClick={() => setMoreOpen(true)}
          aria-label={filterCount > 0 ? `Filters, ${filterCount} on` : 'Filters'}
          className={`relative flex h-11 w-11 flex-none items-center justify-center rounded-xl border transition-colors lg:hidden ${filterCount > 0 ? 'border-accent text-accent' : 'border-line bg-surface text-muted hover:text-ink'}`}
        >
          <IconFilter size={19} />
          {filterCount > 0 && (
            <span className="absolute -top-1.5 -right-1.5 flex h-5 min-w-5 items-center justify-center rounded-full bg-accent px-1 text-[11px] font-bold text-bg">{filterCount}</span>
          )}
        </button>
      </div>

      <div className="flex items-center justify-between gap-2">
        <PillChoice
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
          <button
            type="button"
            onClick={() => setCollapsed(anyOpen ? categories.map((c) => c.id) : [])}
            className="min-h-9 flex-none px-1 text-xs font-semibold text-muted transition-colors hover:text-ink"
          >
            {anyOpen ? 'Collapse all' : 'Expand all'}
          </button>
        )}
      </div>

      {filterCount > 0 && (
      <div className="flex flex-wrap items-center gap-1.5">
        {f.cats.map((id) => (
          <Chip key={id} active onClick={() => setF({ ...f, cats: toggle(f.cats, id) })}>
            {categories.find((c) => c.id === id)?.name} ×
          </Chip>
        ))}
        {f.tags.map((t) => (
          <Chip key={t} active onClick={() => setF({ ...f, tags: toggle(f.tags, t) })}>
            {t} ×
          </Chip>
        ))}
        {f.diffs.map((d) => (
          <Chip key={d} active onClick={() => setF({ ...f, diffs: toggle(f.diffs, d) })}>
            {d} ×
          </Chip>
        ))}
        <button type="button" onClick={() => setF({ ...DEFAULT, q: f.q, status: f.status })} className="min-h-9 px-2 text-xs text-muted">
          Clear
        </button>
      </div>
      )}

      <div className="-mx-4 flex flex-col md:mx-0">
        {groups.map(({ cat, items }) => {
          const unsolvedInGroup = items.filter((p) => !solved(p))
          const open = !cat || isOpen(cat.id)
          const bodyId = cat ? `browse-cat-${cat.id}` : undefined
          return (
            <section key={cat?.id ?? 'all'}>
              {cat && (
                <div className="sticky top-0 z-10 flex items-center border-y border-line bg-bg/95 backdrop-blur md:rounded-lg md:border md:bg-surface/95">
                  <button
                    type="button"
                    onClick={(e) => toggleSection(cat.id, e)}
                    disabled={forceOpen}
                    aria-expanded={open}
                    aria-controls={bodyId}
                    className="flex min-h-11 min-w-0 flex-1 items-center gap-2 py-2 pr-2 pl-3 text-left disabled:cursor-default"
                  >
                    <IconChevron
                      size={15}
                      strokeWidth={2.4}
                      className={`flex-none text-muted transition-transform duration-200 motion-reduce:transition-none ${open ? 'rotate-90' : ''}`}
                    />
                    <span className="min-w-0 flex-1 truncate text-[13px] font-semibold text-ink-2">{cat.name}</span>
                    <span className="flex-none font-mono text-xs text-muted tabular-nums">
                      {problems.filter((p) => p.category === cat.id && solved(p)).length}/{cat.count}
                    </span>
                  </button>
                  {unsolvedInGroup.length > 0 && (
                    <button
                      type="button"
                      onClick={() => setBulkFor({ name: cat.name, slugs: unsolvedInGroup.map((p) => p.slug) })}
                      className="min-h-9 flex-none border-l border-line pr-4 pl-3 text-xs font-semibold text-accent hover:underline"
                    >
                      Mark all solved
                    </button>
                  )}
                  {unsolvedInGroup.length === 0 && <span className="w-2 flex-none" />}
                </div>
              )}
              {/* Rows stay mounted and fold with a grid-rows transition, so toggling never re-lays the list. */}
              <div
                id={bodyId}
                inert={!open}
                className={`grid transition-[grid-template-rows] duration-200 ease-out motion-reduce:transition-none ${open ? 'grid-rows-[1fr]' : 'grid-rows-[0fr]'}`}
              >
              <div className="min-h-0 overflow-hidden">
              {items.map((p) => {
                const isSolved = solved(p)
                return (
                  <div key={p.slug} className="flex items-center border-b border-[#1C2029] pr-3 pl-1.5 transition-colors hover:bg-surface/60">
                    <button
                      type="button"
                      onClick={() => (isSolved ? setUnmarkFor(p) : setSolveFor(p))}
                      aria-label={isSolved ? `${p.title}: solved. Tap to unmark` : `Mark ${p.title} as solved`}
                      className="flex h-11 w-10 flex-none items-center justify-center"
                    >
                      <span
                        className={`flex h-[18px] w-[18px] items-center justify-center rounded-full ${isSolved ? 'bg-easy/20 text-easy' : 'border-[1.5px] border-[#3A404D]'}`}
                      >
                        {isSolved && <IconCheck size={11} strokeWidth={3.4} />}
                      </span>
                    </button>
                    <Link to={`/p/${p.slug}`} className="flex min-w-0 flex-1 flex-col gap-0.5 py-2.5 md:flex-row md:items-center md:gap-4">
                      <span className="flex min-w-0 items-center gap-2 md:flex-1">
                        <span aria-label={p.difficulty} title={p.difficulty} className={`h-2 w-2 flex-none rounded-full ${diffDot[p.difficulty]}`} />
                        <span className={`min-w-0 truncate text-[15px] leading-snug ${isSolved ? 'text-ink-2' : 'font-medium text-ink'}`}>{p.title}</span>
                      </span>
                      <span className="truncate pl-4 text-xs text-muted md:flex-none md:pl-0 md:text-right">
                        {patternName(patternOf(p.slug)?.primary) || (p.hasContent ? '' : 'write-up coming')}
                      </span>
                    </Link>
                  </div>
                )
              })}
              </div>
              </div>
            </section>
          )
        })}
        {list.length === 0 && <p className="px-4 text-sm text-muted">No problems match these filters.</p>}
      </div>
      </div>
      </div>

      <Sheet open={moreOpen} onClose={() => setMoreOpen(false)} title="Filters">
        <div className="flex max-h-[65dvh] flex-col gap-5 overflow-y-auto pb-4">
          {filterGroups}
        </div>
        <button type="button" onClick={() => setMoreOpen(false)} className="mb-2 h-12 w-full rounded-xl bg-accent font-semibold text-bg">
          Show {list.length} problems
        </button>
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
        <p className="m-0">It leaves your reviews. Its history is kept, so marking it again picks up where you left off.</p>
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
        <p className="m-0">Their first reviews are spread over the coming days at your daily pace, so they don't all land today.</p>
      </ConfirmSheet>
    </Page>
  )
}

function FilterGroup({ title, extra, children }: { title: string; extra?: React.ReactNode; children: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">{title}</span>
        {extra}
      </div>
      <div className="flex flex-wrap gap-1.5">{children}</div>
    </div>
  )
}
