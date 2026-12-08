import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { IconClose, IconExternal, IconEye } from '../components/icons'
import { CodeToggle, Complexity, NoteEditor, Pattern, ProblemLinks, Statement } from '../components/problem'
import { DifficultyBadge, Page, ProgressBar } from '../components/ui'
import { hasWalkthrough, optimalApproach, problemBySlug } from '../content'
import { extendPlan, getSettings, recordReview, reviewableCards, todaysPlan } from '../data/actions'
import { useCard } from '../data/hooks'
import type { RatingName } from '../data/types'
import { orderSession } from '../srs/queue'
import Walkthroughs from '../visual/Walkthroughs'
import { formatInterval, previewIntervals } from '../srs/scheduler'

export interface Result {
  slug: string
  rating: RatingName
}

export const RATINGS: { r: RatingName; label: string; cls: string }[] = [
  { r: 'again', label: 'Again', cls: 'bg-[#3A1A1C] text-[#FFB3B5]' },
  { r: 'hard', label: 'Hard', cls: 'bg-[#3A2E14] text-[#F6CF8A]' },
  { r: 'good', label: 'Good', cls: 'bg-[#143326] text-[#9FE6C6]' },
  { r: 'easy', label: 'Easy', cls: 'bg-accent-soft text-[#C3CEFF]' },
]

export default function Review() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const drill = params.get('slugs')
  const mode = drill ? 'drill' : 'plan'
  const [queue, setQueue] = useState<string[] | null>(null)
  const [index, setIndex] = useState(0)
  const [stage, setStage] = useState(0) // 0 problem, 1 pattern, 2 algorithm
  const [results, setResults] = useState<Result[]>([])
  const [showVisual, setShowVisual] = useState(false)
  const shownAt = useRef(Date.now())
  const sessionId = useMemo(() => crypto.randomUUID(), [])

  const load = async () => {
    const settings = await getSettings()
    const cards = await reviewableCards()
    const map = new Map(cards.map((c) => [c.slug, c]))
    let slugs: string[]
    if (drill) slugs = drill.split(',').filter((s) => map.has(s))
    else {
      const plan = await todaysPlan()
      slugs = plan.slugs.filter((s) => !plan.done.has(s) && map.has(s))
    }
    setQueue(orderSession(slugs, map, drill ? 'weakest' : settings.order, Date.now(), Date.now() % 100000))
    setIndex(0)
    setStage(0)
    shownAt.current = Date.now()
  }

  useEffect(() => {
    void load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [drill])

  const slug = queue?.[index]
  const card = useCard(slug)
  const problem = slug ? problemBySlug.get(slug) : undefined

  useEffect(() => {
    window.scrollTo({ top: 0 })
  }, [index, queue])

  // Laptop shortcuts: Space/Enter reveal the next step, 1–4 rate, Esc ends the review.
  const rateRef = useRef<(r: RatingName) => void>(() => {})
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement | null
      if (t && (t.tagName === 'TEXTAREA' || t.tagName === 'INPUT' || t.isContentEditable)) return
      if (e.metaKey || e.ctrlKey || e.altKey) return
      if (!queue || index >= queue.length) return
      if (e.key === ' ' || e.key === 'Enter') {
        if (stage < 2) {
          e.preventDefault()
          setStage((s) => Math.min(2, s + 1))
        }
      } else if (stage >= 1 && ['1', '2', '3', '4'].includes(e.key)) {
        e.preventDefault()
        rateRef.current((['again', 'hard', 'good', 'easy'] as RatingName[])[Number(e.key) - 1])
      } else if (e.key === 'Escape') {
        navigate('/')
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [queue, index, stage, navigate])

  const rate = async (r: RatingName) => {
    if (!slug || !queue) return
    await recordReview(slug, r, Date.now() - shownAt.current, sessionId)
    setResults((rs) => [...rs, { slug, rating: r }])
    // "Again" comes back at the end of this session.
    if (r === 'again') setQueue([...queue, slug])
    setIndex((i) => i + 1)
    setStage(0)
    setShowVisual(false)
    shownAt.current = Date.now()
  }

  rateRef.current = rate

  if (!queue) return <Page><p className="text-muted">Loading…</p></Page>

  if (index >= queue.length) {
    return <Summary results={results} mode={mode} onMore={async () => {
      const more = await extendPlan(5)
      if (more.length) {
        setResults([])
        await load()
      }
    }} onDone={() => navigate('/')} />
  }

  if (!problem?.content || !card?.fsrs) return <Page><p className="text-muted">Loading…</p></Page>
  const c = problem.content
  const best = optimalApproach(c)
  const intervals = previewIntervals(card.fsrs, Date.now())

  return (
    <Page className="min-h-dvh gap-3.5 md:max-w-6xl">
      <div className="flex items-center gap-3">
        <Link to="/" aria-label="End review" className="flex h-11 w-11 items-center justify-center rounded-full bg-surface text-ink-2">
          <IconClose size={20} />
        </Link>
        <ProgressBar value={index / queue.length} className="h-1.5 flex-1" />
        <span className="font-mono text-[13px] text-muted">
          {index + 1}/{queue.length}
        </span>
      </div>

      <div className="grid grid-cols-[minmax(0,1fr)] gap-3.5 lg:grid-cols-2 lg:items-start lg:gap-6 [&>*]:min-w-0">
      <article className="flex flex-col gap-4 rounded-[22px] border border-line bg-surface p-5 lg:p-6">
        <div className="flex items-center justify-between">
          <DifficultyBadge d={problem.difficulty} />
          <span className="font-mono text-xs text-muted">LC #{problem.id}</span>
        </div>
        <h1 className="m-0 text-2xl leading-tight font-bold tracking-tight">{problem.title}</h1>
        <Statement c={c} />
        <ProblemLinks p={problem} />
      </article>

      <div className="flex flex-col gap-3.5 lg:sticky lg:top-8">
      {stage === 0 && (
        <div className="flex flex-col gap-2.5">
          <p className="m-0 text-center text-[13px] text-muted">Name the pattern in your head first</p>
          <button
            type="button"
            onClick={() => setStage(1)}
            className="flex h-14 items-center justify-center gap-2 rounded-2xl bg-accent text-base font-bold text-bg transition hover:brightness-110"
          >
            <IconEye size={20} /> Reveal pattern
            <kbd className="ml-1 hidden rounded-md bg-bg/20 px-1.5 py-0.5 font-mono text-xs md:inline">Space</kbd>
          </button>
        </div>
      )}

      {stage >= 1 && (
        <section className="flex flex-col gap-4 rounded-[22px] border border-line bg-surface p-5">
          <Pattern c={c} />
          {stage === 1 ? (
            <button
              type="button"
              onClick={() => setStage(2)}
              className="flex h-12 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent"
            >
              Show algorithm
              <kbd className="ml-2 hidden rounded-md bg-surface-2 px-1.5 py-0.5 font-mono text-xs text-muted md:inline">Space</kbd>
            </button>
          ) : (
            <>
              <div className="flex flex-col gap-2">
                <div className="flex items-baseline justify-between">
                  <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Algorithm · {best.name}</span>
                </div>
                <CodeToggle a={best} />
              </div>
              <Complexity a={best} />
              <NoteEditor key={slug} slug={slug!} note={card.note} />
              {hasWalkthrough(c) && (
                <button
                  type="button"
                  onClick={() => setShowVisual((v) => !v)}
                  aria-expanded={showVisual}
                  className="flex h-11 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent transition-colors hover:bg-surface-2"
                >
                  {showVisual ? 'Hide walkthrough' : 'Watch it run'}
                </button>
              )}
              {hasWalkthrough(c) && showVisual && <Walkthroughs key={slug} c={c} />}
              {c.approaches.length > 1 && (
                <Link to={`/p/${slug}?tab=algorithm`} className="flex items-center gap-1.5 text-sm font-semibold text-accent">
                  See all {c.approaches.length} approaches <IconExternal size={14} />
                </Link>
              )}
            </>
          )}
        </section>
      )}

      {stage >= 1 && (
        <div className="flex flex-col gap-2 pb-2">
          <p className="m-0 text-center text-[13px] text-muted">How well did you remember it?</p>
          <div className="grid grid-cols-4 gap-2">
            {RATINGS.map(({ r, label, cls }) => (
              <button
                key={r}
                type="button"
                onClick={() => rate(r)}
                className={`flex h-[60px] flex-col items-center justify-center gap-0.5 rounded-[14px] transition hover:brightness-125 ${cls}`}
              >
                <span className="text-sm font-bold">{label}</span>
                <span className="text-[11px] opacity-85">{r === 'again' ? 'this session' : formatInterval(intervals[r])}</span>
              </button>
            ))}
          </div>
          <p className="m-0 hidden text-center text-xs text-muted md:block">
            Keys: <kbd className="font-mono">1</kbd> Again · <kbd className="font-mono">2</kbd> Hard · <kbd className="font-mono">3</kbd> Good ·{' '}
            <kbd className="font-mono">4</kbd> Easy · <kbd className="font-mono">Esc</kbd> end
          </p>
        </div>
      )}
      </div>
      </div>
    </Page>
  )
}

export function Summary({
  results,
  mode,
  onMore,
  onDone,
  titleOf = (s) => problemBySlug.get(s)?.title ?? s,
  linkOf = (s) => `/p/${s}?tab=algorithm`,
  moreLabel = 'Keep going: 5 more',
}: {
  results: Result[]
  mode: string
  onMore: () => void
  onDone: () => void
  titleOf?: (slug: string) => string
  linkOf?: (slug: string) => string
  moreLabel?: string
}) {
  // Count each card once, by its last rating in this session.
  const last = new Map<string, RatingName>()
  const firstTry = new Map<string, RatingName>()
  for (const r of results) {
    last.set(r.slug, r.rating)
    if (!firstTry.has(r.slug)) firstTry.set(r.slug, r.rating)
  }
  const recalled = [...firstTry.values()].filter((r) => r === 'good' || r === 'easy').length
  const missed = [...firstTry].filter(([, r]) => r === 'again' || r === 'hard').map(([s]) => s)
  return (
    <Page width="medium" className="min-h-dvh justify-center md:max-w-lg">
      <div className="flex flex-col gap-5 rounded-[22px] border border-line bg-surface p-6">
        <h1 className="m-0 text-2xl font-bold">{firstTry.size ? 'Session done' : 'Nothing to review'}</h1>
        {firstTry.size > 0 && (
          <div className="grid grid-cols-3 gap-2">
            {[
              ['Cards', firstTry.size, 'text-ink'],
              ['Recalled', recalled, 'text-easy'],
              ['Missed', missed.length, 'text-hard'],
            ].map(([k, v, cls]) => (
              <div key={k as string} className="flex flex-col gap-0.5 rounded-xl border border-line bg-bg p-3">
                <span className={`text-2xl font-bold ${cls}`}>{v}</span>
                <span className="text-xs text-muted">{k}</span>
              </div>
            ))}
          </div>
        )}
        {missed.length > 0 && (
          <div className="flex flex-col gap-1">
            <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Worth another look</span>
            {missed.map((s) => (
              <Link key={s} to={linkOf(s)} className="flex min-h-10 items-center text-sm text-ink">
                {titleOf(s)}
              </Link>
            ))}
          </div>
        )}
        <div className="flex flex-col gap-2">
          {mode === 'plan' && (
            <button type="button" onClick={onMore} className="h-12 rounded-xl border border-line-2 text-sm font-semibold text-accent">
              {moreLabel}
            </button>
          )}
          <button type="button" onClick={onDone} className="h-[52px] rounded-[14px] bg-accent font-bold text-bg">
            Done
          </button>
        </div>
      </div>
    </Page>
  )
}
