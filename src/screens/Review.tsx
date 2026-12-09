import { useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { IconDown, IconEye } from '../components/icons'
import { ApproachList, CodeToggle, Complexity, NoteEditor, Pattern, ProblemLinks, Statement } from '../components/problem'
import { Badge, Button, Card, ListRow, Page, SectionLabel, SessionHeader, StatLine } from '../components/ui'
import { RatingButtons } from '../components/ratings'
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

  if (!queue) return <Page><p className="text-body text-text-muted">Loading…</p></Page>

  if (index >= queue.length) {
    return <Summary results={results} mode={mode} practice={practice ? modeLabel(practice, filterLabel(DECK, { pattern })) : undefined} onMore={async () => {
      const more = await extendPlan(5)
      if (more.length) {
        setResults([])
        await load(true)
      }
    }} onDone={() => navigate('/')} />
  }

  if (!problem || !content || !card?.fsrs) return <Page><p className="text-body text-text-muted">Loading…</p></Page>
  const c = content
  const best = optimalApproach(c)
  const intervals = previewIntervals(card.fsrs, Date.now())

  return (
    <Page className="min-h-dvh">
      <SessionHeader done={offset + index} total={offset + queue.length} onClose={() => navigate('/')} closeLabel="End review" />
      {practice && <ModeBadge label={modeLabel(practice, filterLabel(DECK, { pattern }))} />}

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2 lg:items-start lg:gap-6">
      <Card as="article" className="flex min-w-0 flex-col gap-4">
        <div className="flex items-center justify-between">
          <Badge difficulty={problem.difficulty} />
          <span className="text-small text-text-muted">LC #{problem.id}</span>
        </div>
        <h1 className="text-title text-text">{problem.title}</h1>
        <Statement c={c} />
        <ProblemLinks p={problem} />
      </Card>

      <div className="flex min-w-0 flex-col gap-4 lg:sticky lg:top-8">
      {stage === 0 && (
        <div className="flex flex-col gap-2">
          <p className="text-center text-small text-text-muted">Name the pattern in your head first</p>
          <Button size="lg" block onClick={() => setStage(1)}>
            <IconEye size={20} /> Reveal pattern
            <kbd className="hidden rounded-inner bg-bg/20 px-1.5 font-mono text-micro md:inline">Space</kbd>
          </Button>
        </div>
      )}

      {stage >= 1 && (
        <Card className="flex flex-col gap-4">
          <Pattern c={c} />
          {stage === 1 ? (
            <Button variant="secondary" block onClick={() => setStage(2)}>
              Show algorithm
              <kbd className="hidden rounded-inner bg-border-strong px-1.5 font-mono text-micro text-text-muted md:inline">Space</kbd>
            </Button>
          ) : (
            <>
              <div className="flex flex-col gap-2">
                <SectionLabel as="p">Algorithm · {best.name}</SectionLabel>
                <CodeToggle a={best} />
              </div>
              <Complexity a={best} />
              <NoteEditor key={slug} slug={slug!} note={card.note} />
              {hasWalkthrough(c) && (
                <Button variant="secondary" block onClick={() => setShowVisual((v) => !v)} aria-expanded={showVisual}>
                  {showVisual ? 'Hide walkthrough' : 'Watch it run'}
                </Button>
              )}
              {hasWalkthrough(c) && showVisual && <Walkthroughs key={slug} c={c} />}
              {c.approaches.length > 1 && (
                <div className="flex flex-col gap-2">
                  <Button variant="secondary" block onClick={() => setShowAll((v) => !v)} aria-expanded={showAll}>
                    <span className="flex-1 text-left">All approaches ({c.approaches.length}), worst to best</span>
                    <IconDown size={18} className={`transition-transform motion-reduce:transition-none ${showAll ? 'rotate-180' : ''}`} />
                  </Button>
                  {showAll && <ApproachList key={slug} c={c} initialOpen={null} withWalkthroughs />}
                </div>
              )}
            </>
          )}
        </Card>
      )}

      {stage >= 1 && (
        <div className="pb-safe sticky bottom-0 z-sticky -mx-4 flex flex-col gap-2 border-t border-border bg-bg/95 px-4 pt-3 backdrop-blur md:static md:mx-0 md:border-0 md:bg-transparent md:px-0 md:pt-0 md:pb-2 md:backdrop-blur-none">
          <p className="text-center text-small text-text-muted">How well did you remember it?</p>
          <RatingButtons
            onRate={rate}
            hint={(r) => (practice ? (r === 'again' ? 'again later' : 'practice') : r === 'again' ? 'this session' : formatInterval(intervals[r]))}
          />
          <p className="hidden text-center text-small text-text-muted md:block">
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
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
      <Badge tone="accent">Practice · {label}</Badge>
      <span className="text-small text-text-muted">Ratings here don't change your schedule.</span>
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
    <Page width="narrow" className="min-h-dvh justify-center">
      <Card className="flex flex-col gap-5">
        <h1 className="text-title text-text">{firstTry.size ? (practice ? 'Practice done' : 'Session done') : practice ? 'Nothing to practise here yet' : 'Nothing to review'}</h1>
        {practice && (
          <p className="text-body text-text-2">
            {firstTry.size
              ? `${practice}. Your schedule is unchanged; these ratings only feed Weak spots and Stats.`
              : practice.startsWith('Weak')
                ? 'No weak cards: nothing you have reviewed was forgotten or rated Again or Hard recently.'
                : 'This needs solved problems (or read chapters) to draw from.'}
          </p>
        )}
        {firstTry.size > 0 && (
          <StatLine
            items={[
              { value: firstTry.size, label: firstTry.size === 1 ? 'card' : 'cards' },
              { value: recalled, label: 'recalled', tone: 'success' },
              { value: missed.length, label: 'missed', tone: missed.length ? 'danger' : 'neutral' },
            ]}
          />
        )}
        {missed.length > 0 && (
          <div className="flex flex-col">
            <SectionLabel as="p">Worth another look</SectionLabel>
            {missed.map((s) => (
              <ListRow key={s} compact flush wrap to={linkOf(s)} title={titleOf(s)} />
            ))}
          </div>
        )}
        <div className="flex flex-col gap-2">
          {mode === 'plan' && (
            <Button variant="secondary" block onClick={onMore}>
              {moreLabel}
            </Button>
          )}
          <Button size="lg" block onClick={onDone}>
            Done
          </Button>
        </div>
      </Card>
    </Page>
  )
}
