import { useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { IconCheck, IconExternal, IconSearch } from '../components/icons'
import { SolveSheet } from '../components/problem'
import { DeckSwitcher } from '../components/DeckSwitcher'
import { SD_DECK } from '../content/sd'
import { useDeck } from '../data/deck'
import Chapters from './sd/Chapters'
import PatternList from './PatternList'
import { Chip, Page, Segmented, Sheet } from '../components/ui'
import { diffText } from '../components/styles'
import { allTags, categories, problems } from '../content'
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

const toggle = <T,>(arr: T[], v: T) => (arr.includes(v) ? arr.filter((x) => x !== v) : [...arr, v])
const DIFF_RANK: Record<Difficulty, number> = { Easy: 0, Medium: 1, Hard: 2 }

export default function Browse() {
  return useDeck() === SD_DECK ? <Chapters /> : <BrowseDSA />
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
  const viewToggle = (
    <Segmented
      label="View"
      value={view}
      onChange={(v) => setParams(v === 'patterns' ? { view: 'patterns' } : {}, { replace: true })}
      options={[
        { value: 'problems', label: 'Problems' },
        { value: 'patterns', label: 'Patterns' },
      ]}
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
        <header className="flex flex-col gap-3 pt-1 md:flex-row md:items-end md:justify-between">
          <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">Browse</h1>
          <DeckSwitcher />
        </header>
        <div className="md:max-w-[300px]">{viewToggle}</div>
        <PatternList />
      </Page>
    )

  return (
    <Page className="gap-3">
      <header className="flex flex-col gap-3 pt-1 md:flex-row md:items-end md:justify-between">
        <div className="flex items-baseline justify-between gap-4">
          <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">Browse</h1>
          <span className="text-[13px] text-muted">
            {solvedCount} solved · {problems.length - solvedCount} to go
          </span>
        </div>
        <DeckSwitcher />
      </header>
      <div className="md:max-w-[300px]">{viewToggle}</div>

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
      <label className="flex h-11 items-center gap-2 rounded-xl border border-line bg-surface px-3 text-muted">
        <IconSearch size={18} />
        <input
          value={f.q}
          onChange={(e) => setF({ ...f, q: e.target.value })}
          placeholder="Search title or number"
          aria-label="Search problems"
          className="min-w-0 flex-1 bg-transparent text-[15px] text-ink outline-none"
        />
      </label>

      <Segmented
        label="Status"
        value={f.status}
        onChange={(status) => setF({ ...f, status })}
        options={[
          { value: 'all', label: `All ${problems.length}` },
          { value: 'solved', label: `Solved ${solvedCount}` },
          { value: 'todo', label: `To do ${problems.length - solvedCount}` },
        ]}
      />

      <div className="flex flex-wrap items-center gap-1.5">
        <span className="lg:hidden">
          <Chip onClick={() => setMoreOpen(true)} active={filterCount > 0}>
            Filters{filterCount > 0 ? ` · ${filterCount}` : ''}
          </Chip>
        </span>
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
        {filterCount > 0 && (
          <button type="button" onClick={() => setF({ ...DEFAULT, q: f.q, status: f.status })} className="min-h-9 px-2 text-xs text-muted">
            Clear
          </button>
        )}
      </div>

      <div className="-mx-4 flex flex-col md:mx-0">
        {groups.map(({ cat, items }) => {
          const unsolvedInGroup = items.filter((p) => !solved(p))
          return (
            <section key={cat?.id ?? 'all'}>
              {cat && (
                <div className="sticky top-0 z-10 flex items-center justify-between border-y border-line bg-bg/95 px-4 py-2 backdrop-blur md:rounded-lg md:border md:bg-surface/95">
                  <span className="text-[13px] font-semibold text-ink-2">
                    {cat.name}{' '}
                    <span className="font-normal text-muted">
                      {problems.filter((p) => p.category === cat.id && solved(p)).length}/{cat.count}
                    </span>
                  </span>
                  {unsolvedInGroup.length > 0 && (
                    <button
                      type="button"
                      onClick={() => setBulkFor({ name: cat.name, slugs: unsolvedInGroup.map((p) => p.slug) })}
                      className="min-h-9 px-1 text-xs font-semibold text-accent hover:underline"
                    >
                      Mark all solved
                    </button>
                  )}
                </div>
              )}
              {items.map((p) => {
                const isSolved = solved(p)
                return (
                  <div key={p.slug} className="flex items-center gap-1 border-b border-[#1C2029] pr-2 pl-2 transition-colors hover:bg-surface/60">
                    <button
                      type="button"
                      onClick={() => (isSolved ? setUnmarkFor(p) : setSolveFor(p))}
                      aria-label={isSolved ? `${p.title}: solved. Tap to unmark` : `Mark ${p.title} as solved`}
                      className="flex h-11 w-11 flex-none items-center justify-center"
                    >
                      <span
                        className={`flex h-[22px] w-[22px] items-center justify-center rounded-full ${isSolved ? 'bg-easy text-bg' : 'border-2 border-[#3A404D]'}`}
                      >
                        {isSolved && <IconCheck size={13} strokeWidth={3.4} />}
                      </span>
                    </button>
                    <Link to={`/p/${p.slug}`} className="flex min-w-0 flex-1 flex-col gap-1 py-3">
                      <span className="text-[15px] leading-snug font-semibold text-ink">{p.title}</span>
                      <span className="text-xs text-muted">
                        <span className={`font-semibold ${diffText[p.difficulty]}`}>{p.difficulty}</span>
                        {p.hasContent ? ` · ${p.tags.join(', ')}` : ' · write-up coming'}
                      </span>
                    </Link>
                    <a
                      href={p.leetcodeUrl}
                      target="_blank"
                      rel="noreferrer"
                      aria-label={`Open ${p.title} on LeetCode`}
                      className="flex h-11 w-11 flex-none items-center justify-center rounded-lg text-muted hover:bg-surface-2 hover:text-accent"
                    >
                      <IconExternal size={18} />
                    </a>
                  </div>
                )
              })}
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

      <Sheet open={!!unmarkFor} onClose={() => setUnmarkFor(null)} title={`Unmark ${unmarkFor?.title ?? ''}?`}>
        <p className="mt-0 text-sm text-ink-2">It leaves your reviews. Its history is kept, so marking it again picks up where you left off.</p>
        <div className="flex flex-col gap-2 pb-2">
          <button
            type="button"
            onClick={async () => {
              if (unmarkFor) await unmarkSolved(unmarkFor.slug)
              setUnmarkFor(null)
            }}
            className="h-12 rounded-xl bg-[#3A1A1C] font-semibold text-[#FFB3B5]"
          >
            Unmark
          </button>
          <button type="button" onClick={() => setUnmarkFor(null)} className="h-12 text-sm text-muted">
            Cancel
          </button>
        </div>
      </Sheet>

      <Sheet open={!!bulkFor} onClose={() => setBulkFor(null)} title={`Mark ${bulkFor?.slugs.length ?? 0} in ${bulkFor?.name ?? ''} as solved?`}>
        <p className="mt-0 text-sm text-ink-2">
          Their first reviews are spread over the coming days at your daily pace, so they don't all land today.
        </p>
        <div className="flex flex-col gap-2 pb-2">
          <button
            type="button"
            onClick={async () => {
              if (bulkFor) await markSolvedBulk(bulkFor.slugs)
              setBulkFor(null)
            }}
            className="h-12 rounded-xl bg-accent font-semibold text-bg"
          >
            Mark all solved
          </button>
          <button type="button" onClick={() => setBulkFor(null)} className="h-12 text-sm text-muted">
            Cancel
          </button>
        </div>
      </Sheet>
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
