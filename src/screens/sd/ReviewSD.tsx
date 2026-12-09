import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { IconClose, IconExternal, IconEye } from '../../components/icons'
import { NoteEditor } from '../../components/problem'
import { ConceptAnswer, DesignStages } from '../../components/sd'
import { Page } from '../../components/ui'
import { ProgressBar } from '../../components/ui/legacy'
import { SD_DECK, chapterLabel, diagramOf, preloadChapters, resolveCard, sdCardBySlug, useChapterContent } from '../../content/sd'
import { extendPlan, getSettings, recordReview, reviewableCards, todaysPlan } from '../../data/actions'
import { useCard } from '../../data/hooks'
import { clearSession, loadSession, saveSession } from '../../data/session'
import { dayKey } from '../../srs/day'
import type { RatingName } from '../../data/types'
import { orderSession } from '../../srs/queue'
import { formatInterval, previewIntervals } from '../../srs/scheduler'
import Player from '../../visual/Player'
import { RATINGS } from '../../components/ratings'
import { ModeBadge, Summary, type Result } from '../Review'
import { isReviseMode, modeLabel, recordPractice, type ReviseMode } from '../../data/practice'
import { buildPracticeQueue, filterLabel } from '../../data/practiceSets'

/**
 * System Design review. Concept cards: question → reveal answer → rate.
 * Design cards: the prompt, then each stage revealed in turn → rate.
 */
export default function ReviewSD() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const drill = params.get('slugs')
  const [queue, setQueue] = useState<string[] | null>(null)
  const [index, setIndex] = useState(0)
  const [stage, setStage] = useState(0)
  const [results, setResults] = useState<Result[]>([])
  const [showDiagram, setShowDiagram] = useState(false)
  const [offset, setOffset] = useState(0)
  const [day, setDay] = useState<string | null>(null)
  const shownAt = useRef(Date.now())
  const [sessionId, setSessionId] = useState<string>(() => crypto.randomUUID())
  const rawMode = params.get('mode')
  const practice: ReviseMode | null = isReviseMode(rawMode) ? rawMode : null
  const size = Number(params.get('n')) || 10
  const chapter = params.get('chapter') ?? undefined
  const slot = practice ? `practice:${practice}:${size}:${chapter ?? ''}` : drill ? `drill:${drill}` : 'plan'
  const practiceText = practice ? modeLabel(practice, filterLabel(SD_DECK, { chapter })) : undefined

  const load = async (fresh = false) => {
    const settings = await getSettings()
    const today = dayKey(Date.now(), settings.dayStartHour)
    setDay(today)
    const saved = fresh ? null : loadSession(SD_DECK, today, slot)
    if (saved && saved.queue.every((s) => sdCardBySlug.has(s))) {
      setQueue(saved.queue)
      setIndex(saved.index)
      setStage(saved.stage)
      setResults(saved.results)
      setOffset(saved.offset)
      setSessionId(saved.sessionId)
      setShowDiagram(saved.ui?.showDiagram === true)
      shownAt.current = Date.now()
      return
    }
    const cards = await reviewableCards(SD_DECK)
    const map = new Map(cards.map((c) => [c.slug, c]))
    let slugs: string[]
    let before = 0
    if (practice) slugs = await buildPracticeQueue(SD_DECK, practice, size, { chapter })
    else if (drill) slugs = drill.split(',').filter((s) => map.has(s))
    else {
      const plan = await todaysPlan(Date.now(), SD_DECK)
      slugs = plan.slugs.filter((s) => !plan.done.has(s) && map.has(s))
      before = plan.slugs.filter((s) => plan.done.has(s)).length
    }
    setQueue(practice ? slugs : orderSession(slugs, map, drill ? 'weakest' : settings.order, Date.now(), Date.now() % 100000))
    setOffset(before)
    setIndex(0)
    setStage(0)
    setShowDiagram(false)
    shownAt.current = Date.now()
  }

  useEffect(() => {
    // Loading the session from storage is exactly what this effect is for.
    // oxlint-disable-next-line react/set-state-in-effect
    void load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [slot])

  useEffect(() => {
    if (!queue || !day) return
    if (index >= queue.length) clearSession(SD_DECK, day, slot)
    else saveSession(SD_DECK, day, slot, { queue, index, stage, results, offset, sessionId, ui: { showDiagram } })
  }, [queue, index, stage, results, offset, sessionId, showDiagram, day, slot])

  const slug = queue?.[index]
  const card = useCard(slug, SD_DECK)
  const ref = slug ? sdCardBySlug.get(slug) : undefined
  const chapterContent = useChapterContent(ref?.chapter.slug)
  const item = ref && chapterContent ? resolveCard(ref, chapterContent) : undefined
  // Fetch the session's chapters in the background so each card opens instantly.
  useEffect(() => {
    if (queue) preloadChapters(new Set(queue.map((s) => sdCardBySlug.get(s)?.chapter.slug).filter((c): c is string => !!c)))
  }, [queue])
  // Concept cards have one reveal; design cards one per stage.
  const steps = item?.kind === 'design' ? item.design.stages.length : 1
  const canRate = stage >= steps

  useEffect(() => {
    window.scrollTo({ top: 0 })
  }, [index, queue])

  const rateRef = useRef<(r: RatingName) => void>(() => {})
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement | null
      if (t && (t.tagName === 'TEXTAREA' || t.tagName === 'INPUT' || t.isContentEditable)) return
      if (e.metaKey || e.ctrlKey || e.altKey) return
      if (!queue || index >= queue.length) return
      if (e.key === ' ' || e.key === 'Enter') {
        if (stage < steps) {
          e.preventDefault()
          setStage((s) => Math.min(steps, s + 1))
        }
      } else if (canRate && ['1', '2', '3', '4'].includes(e.key)) {
        e.preventDefault()
        rateRef.current((['again', 'hard', 'good', 'easy'] as RatingName[])[Number(e.key) - 1])
      } else if (e.key === 'Escape') navigate('/')
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [queue, index, stage, steps, canRate, navigate])

  const rate = async (r: RatingName) => {
    if (!slug || !queue) return
    // Practice modes log the rating separately and never move the card's schedule.
    if (practice) await recordPractice(slug, r, Date.now() - shownAt.current, sessionId, SD_DECK, practice)
    else await recordReview(slug, r, Date.now() - shownAt.current, sessionId, Date.now(), SD_DECK)
    setResults((rs) => [...rs, { slug, rating: r }])
    if (r === 'again') setQueue([...queue, slug])
    setIndex((i) => i + 1)
    setStage(0)
    setShowDiagram(false)
    shownAt.current = Date.now()
  }
  useEffect(() => {
    rateRef.current = rate
  })

  if (!queue) return <Page><p className="text-muted">Loading…</p></Page>

  if (index >= queue.length)
    return (
      <Summary
        results={results}
        mode={practice ? 'practice' : drill ? 'drill' : 'plan'}
        practice={practiceText}
        titleOf={(s) => {
          const it = sdCardBySlug.get(s)
          return it ? (it.kind === 'design' ? `${it.chapter.title}: design walkthrough` : it.q) : s
        }}
        linkOf={(s) => `/sd/${sdCardBySlug.get(s)?.chapter.slug}?tab=${sdCardBySlug.get(s)?.kind === 'design' ? 'design' : 'cards'}`}
        moreLabel="Keep going: 3 more"
        onMore={async () => {
          const more = await extendPlan(3, Date.now(), SD_DECK)
          if (more.length) {
            setResults([])
            await load(true)
          }
        }}
        onDone={() => navigate('/')}
      />
    )

  if (!item || !card?.fsrs) return <Page><p className="text-muted">Loading…</p></Page>
  const intervals = previewIntervals(card.fsrs, Date.now())
  const ch = item.chapter
  const diagram = item.kind === 'concept' ? diagramOf(item.content, item.card.diagram) : undefined

  const ratingRow = (
    <div className="sticky bottom-0 z-10 -mx-4 flex flex-col gap-2 border-t border-line bg-bg/95 px-4 pt-2.5 pb-[max(0.75rem,env(safe-area-inset-bottom))] backdrop-blur md:static md:mx-0 md:border-0 md:bg-transparent md:px-0 md:pt-0 md:pb-2 md:backdrop-blur-none">
      <p className="m-0 text-center text-[13px] text-muted">{item.kind === 'design' ? 'Could you have talked through all of it?' : 'How well did you remember it?'}</p>
      <div className="grid grid-cols-4 gap-2">
        {RATINGS.map(({ r, label, cls }) => (
          <button key={r} type="button" onClick={() => rate(r)} className={`flex h-[60px] flex-col items-center justify-center gap-0.5 rounded-[14px] transition hover:brightness-125 ${cls}`}>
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
  )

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
      {practiceText && <ModeBadge label={practiceText} />}

      <div className="grid grid-cols-[minmax(0,1fr)] gap-3.5 lg:grid-cols-2 lg:items-start lg:gap-6 [&>*]:min-w-0">
        <article className="flex flex-col gap-4 rounded-[22px] border border-line bg-surface p-5 lg:sticky lg:top-8 lg:p-6">
          <div className="flex items-center justify-between gap-2">
            <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${item.kind === 'design' ? 'bg-[#3A2E14] text-medium' : 'bg-accent-soft text-[#B7C5FF]'}`}>
              {item.kind === 'design' ? 'Design' : 'Concept'}
            </span>
            <Link to={`/sd/${ch.slug}`} className="min-w-0 text-xs text-muted hover:text-ink">
              {chapterLabel(ch)} · {ch.title}
            </Link>
          </div>
          <h1 className="m-0 text-[22px] leading-snug font-bold tracking-tight">{item.kind === 'design' ? item.design.prompt : item.card.q}</h1>
          {item.kind === 'design' && (
            <p className="m-0 text-sm text-muted">
              Talk through it like an interview: requirements, API and data, the boxes, then the hard parts. Reveal one stage at a time.
            </p>
          )}
          {item.kind === 'concept' && stage === 0 && <p className="m-0 text-sm text-muted">Answer it in your head first.</p>}
        </article>

        <div className="flex flex-col gap-3.5">
          {item.kind === 'concept' ? (
            stage === 0 ? (
              <button
                type="button"
                onClick={() => setStage(1)}
                className="flex h-14 items-center justify-center gap-2 rounded-2xl bg-accent text-base font-bold text-bg transition hover:brightness-110"
              >
                <IconEye size={20} /> Reveal answer
                <kbd className="ml-1 hidden rounded-md bg-bg/20 px-1.5 py-0.5 font-mono text-xs md:inline">Space</kbd>
              </button>
            ) : (
              <section className="flex flex-col gap-4 rounded-[22px] border border-line bg-surface p-5">
                <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Answer</span>
                <ConceptAnswer card={item.card} />
                <NoteEditor key={slug} slug={slug!} note={card.note} deck={SD_DECK} label="My note" placeholder="What tripped you up?" empty="Add a note to this card" />
                {diagram && (
                  <>
                    <button
                      type="button"
                      onClick={() => setShowDiagram((v) => !v)}
                      aria-expanded={showDiagram}
                      className="flex h-11 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent transition-colors hover:bg-surface-2"
                    >
                      {showDiagram ? 'Hide diagram' : `See it: ${diagram.title}`}
                    </button>
                    {showDiagram && <Player key={diagram.id} visual={diagram.visual} title={diagram.title} />}
                  </>
                )}
                <Link to={`/sd/${ch.slug}`} className="flex items-center gap-1.5 text-sm font-semibold text-accent">
                  Open the chapter <IconExternal size={14} />
                </Link>
              </section>
            )
          ) : (
            <DesignStages content={item.content} design={item.design} revealed={stage} onReveal={() => setStage((s) => s + 1)} />
          )}
          {canRate && ratingRow}
        </div>
      </div>
    </Page>
  )
}
