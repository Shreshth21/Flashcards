import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { IconClose, IconDown, IconEye } from '../components/icons'
import { ApproachList, CodeToggle, Complexity, NoteEditor, Pattern, ProblemLinks, Statement } from '../components/problem'
import { DifficultyBadge, Page } from '../components/ui'
import { ProgressBar } from '../components/ui/legacy'
import { RATINGS } from '../components/ratings'
import { DECK, hasWalkthrough, optimalApproach, preloadProblems, problemBySlug, useProblemContent } from '../content'
import { extendPlan, getSettings, recordReview, reviewableCards, todaysPlan } from '../data/actions'
import { useCard } from '../data/hooks'
import { clearSession, loadSession, saveSession } from '../data/session'
import { isReviseMode, modeLabel, recordPractice, type ReviseMode } from '../data/practice'
import { buildPracticeQueue, filterLabel } from '../data/practiceSets'
import { dayKey } from '../srs/day'
import type { RatingName } from '../data/types'
import { orderSession } from '../srs/queue'
import Walkthroughs from '../visual/Walkthroughs'
import { formatInterval, previewIntervals } from '../srs/scheduler'

export interface Result {
  slug: string
  rating: RatingName
}


export default function Review() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const drill = params.get('slugs')
  const rawMode = params.get('mode')
  const practice: ReviseMode | null = isReviseMode(rawMode) ? rawMode : null
  const size = Number(params.get('n')) || 10
  const pattern = params.get('pattern') ?? undefined
  const mode = practice ? 'practice' : drill ? 'drill' : 'plan'
  const slot = practice ? `practice:${practice}:${size}:${pattern ?? ''}` : drill ? `drill:${drill}` : 'plan'
  const [queue, setQueue] = useState<string[] | null>(null)
  const [index, setIndex] = useState(0)
  const [stage, setStage] = useState(0) // 0 problem, 1 pattern, 2 algorithm
  const [results, setResults] = useState<Result[]>([])
  const [showVisual, setShowVisual] = useState(false)
  const [showAll, setShowAll] = useState(false)
  // Cards of today's plan rated before this session began, so progress counts the whole day.
  const [offset, setOffset] = useState(0)
  const [day, setDay] = useState<string | null>(null)
  const shownAt = useRef(Date.now())
  const [sessionId, setSessionId] = useState<string>(() => crypto.randomUUID())

  const load = async (fresh = false) => {
    const settings = await getSettings()
    const today = dayKey(Date.now(), settings.dayStartHour)
    setDay(today)
    const saved = fresh ? null : loadSession(DECK, today, slot)
    if (saved && saved.queue.every((s) => problemBySlug.has(s))) {
      setQueue(saved.queue)
      setIndex(saved.index)
      setStage(saved.stage)
      setResults(saved.results)
      setOffset(saved.offset)
      setSessionId(saved.sessionId)
      setShowVisual(saved.ui?.showVisual === true)
      setShowAll(saved.ui?.showAll === true)
      shownAt.current = Date.now()
      return
    }
    const cards = await reviewableCards()
    const map = new Map(cards.map((c) => [c.slug, c]))
    let slugs: string[]
    let before = 0
    if (practice) slugs = await buildPracticeQueue(DECK, practice, size, { pattern })
    else if (drill) slugs = drill.split(',').filter((s) => map.has(s))
    else {
      const plan = await todaysPlan()
      slugs = plan.slugs.filter((s) => !plan.done.has(s) && map.has(s))
      before = plan.slugs.filter((s) => plan.done.has(s)).length
    }
    // Practice sets come already ordered (weakest first, or deliberately mixed).
    setQueue(practice ? slugs : orderSession(slugs, map, drill ? 'weakest' : settings.order, Date.now(), Date.now() % 100000))
    setOffset(before)
    setIndex(0)
    setStage(0)
    setShowVisual(false)
    setShowAll(false)
    shownAt.current = Date.now()
  }

  useEffect(() => {
    // Loading the session from storage is exactly what this effect is for.
    // oxlint-disable-next-line react/set-state-in-effect
    void load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [slot])

  // Remember where we are, so leaving the review and coming back resumes this card.
  useEffect(() => {
    if (!queue || !day) return
    if (index >= queue.length) clearSession(DECK, day, slot)
    else saveSession(DECK, day, slot, { queue, index, stage, results, offset, sessionId, ui: { showVisual, showAll } })
  }, [queue, index, stage, results, offset, sessionId, showVisual, showAll, day, slot])

  const slug = queue?.[index]
  const card = useCard(slug)
  const problem = slug ? problemBySlug.get(slug) : undefined
  const content = useProblemContent(slug)

  // Fetch the rest of the session's write-ups in the background so each card opens instantly.
  useEffect(() => {
    if (queue) preloadProblems(queue)
  }, [queue])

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
    // Practice modes log the rating separately and never move the card's schedule.
    if (practice) await recordPractice(slug, r, Date.now() - shownAt.current, sessionId, DECK, practice)
    else await recordReview(slug, r, Date.now() - shownAt.current, sessionId)
    setResults((rs) => [...rs, { slug, rating: r }])
    // "Again" comes back at the end of this session.
    if (r === 'again') setQueue([...queue, slug])
    setIndex((i) => i + 1)
    setStage(0)
    setShowVisual(false)
    setShowAll(false)
    shownAt.current = Date.now()
  }

  useEffect(() => {
    rateRef.current = rate
  })

  if (!queue) return <Page><p className="text-muted">Loading…</p></Page>

  if (index >= queue.length) {
    return <Summary results={results} mode={mode} practice={practice ? modeLabel(practice, filterLabel(DECK, { pattern })) : undefined} onMore={async () => {
      const more = await extendPlan(5)
      if (more.length) {
        setResults([])
        await load(true)
      }
    }} onDone={() => navigate('/')} />
  }

  if (!problem || !content || !card?.fsrs) return <Page><p className="text-muted">Loading…</p></Page>
  const c = content
  const best = optimalApproach(c)
  const intervals = previewIntervals(card.fsrs, Date.now())

  return (
    <Page className="min-h-dvh gap-3.5 md:max-w-6xl">
      <div className="flex items-center gap-3">
        <Link to="/" aria-label="End review" className="flex h-11 w-11 items-center justify-center rounded-full bg-surface text-ink-2">
          <IconClose size={20} />
        </Link>
        <ProgressBar value={(offset + index) / (offset + queue.length)} className="h-1.5 flex-1" />
        <span className="font-mono text-[13px] text-muted">
          {offset + index + 1}/{offset + queue.length}
        </span>
      </div>
      {practice && <ModeBadge label={modeLabel(practice, filterLabel(DECK, { pattern }))} />}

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
                <div className="flex flex-col gap-2">
                  <button
                    type="button"
                    onClick={() => setShowAll((v) => !v)}
                    aria-expanded={showAll}
                    className="flex h-11 items-center justify-between rounded-xl border border-line-2 px-4 text-sm font-semibold text-accent transition-colors hover:bg-surface-2"
                  >
                    All approaches ({c.approaches.length}), worst to best
                    <IconDown size={18} className={`transition-transform ${showAll ? 'rotate-180' : ''}`} />
                  </button>
                  {showAll && <ApproachList key={slug} c={c} initialOpen={null} withWalkthroughs />}
                </div>
              )}
            </>
          )}
        </section>
      )}

      {stage >= 1 && (
        <div className="sticky bottom-0 z-10 -mx-4 flex flex-col gap-2 border-t border-line bg-bg/95 px-4 pt-2.5 pb-[max(0.75rem,env(safe-area-inset-bottom))] backdrop-blur md:static md:mx-0 md:border-0 md:bg-transparent md:px-0 md:pt-0 md:pb-2 md:backdrop-blur-none">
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
                <span className="text-[11px] opacity-85">{practice ? (r === 'again' ? 'again later' : 'practice') : r === 'again' ? 'this session' : formatInterval(intervals[r])}</span>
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

/** Shown at the top of a practice session: which mode, and that the schedule is untouched. */
export function ModeBadge({ label }: { label: string }) {
  return (
    <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1 rounded-xl border border-line bg-surface px-3 py-2">
      <span className="rounded-full bg-accent-soft px-2.5 py-0.5 text-xs font-semibold text-[#B7C5FF]">Practice · {label}</span>
      <span className="text-xs text-muted">Ratings here don't change your schedule.</span>
    </div>
  )
}

export function Summary({
  results,
  mode,
  practice,
  onMore,
  onDone,
  titleOf = (s) => problemBySlug.get(s)?.title ?? s,
  linkOf = (s) => `/p/${s}?tab=algorithm`,
  moreLabel = 'Keep going: 5 more',
}: {
  results: Result[]
  mode: string
  /** Practice session label, e.g. "Weak spots · Hashing". */
  practice?: string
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
        <h1 className="m-0 text-2xl font-bold">{firstTry.size ? (practice ? 'Practice done' : 'Session done') : practice ? 'Nothing to practise here yet' : 'Nothing to review'}</h1>
        {practice && (
          <p className="m-0 text-sm leading-relaxed text-ink-2">
            {firstTry.size
              ? `${practice}. Your schedule is unchanged; these ratings only feed Weak spots and Stats.`
              : practice.startsWith('Weak')
                ? 'No weak cards: nothing you have reviewed was forgotten or rated Again or Hard recently.'
                : 'This needs solved problems (or read chapters) to draw from.'}
          </p>
        )}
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
