import { useEffect, useRef, useState } from 'react'
import { useReviewKeys, useRevealScroll } from '../../lib/reviewKeys'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { IconExternal, IconEye } from '../../components/icons'
import { NoteEditor } from '../../components/problem'
import { AskFirstList, CardKindBadge, CardTags, ConceptAnswer, DesignStages } from '../../components/sd'
import { Button, ButtonLink, Card, Kbd, Page, SectionLabel, SessionHeader } from '../../components/ui'
import { diagramOf, resolveCard, sd, type ChapterDeck } from '../../content/sd'
import { extendPlan, getSettings, recordReview, reviewableCards, todaysPlan } from '../../data/actions'
import { useCard } from '../../data/hooks'
import { clearSession, loadSession, saveSession } from '../../data/session'
import { dayKey } from '../../srs/day'
import type { RatingName } from '../../data/types'
import { orderSession } from '../../srs/queue'
import { formatInterval, previewIntervals } from '../../srs/scheduler'
import Player from '../../visual/Player'
import { RatingBar } from '../../components/ratings'
import { ModeBadge, Summary, type Result } from '../Review'
import { isReviseMode, modeLabel, recordPractice, type ReviseMode } from '../../data/practice'
import { buildPracticeQueue, filterLabel } from '../../data/practiceSets'

/**
 * Chapter-deck review (HLD, LLD and Tech). Concept and "ask first" cards: question → reveal answer → rate.
 * Design cards: the prompt, then each stage revealed in turn → rate.
 */
export default function ReviewSD({ deck = sd }: { deck?: ChapterDeck }) {
  const { id: SD_DECK, cardBySlug: sdCardBySlug, chapterLabel, preloadChapters, useChapterContent } = deck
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
  }, [queue, index, stage, results, offset, sessionId, showDiagram, day, slot, SD_DECK])

  const slug = queue?.[index]
  const card = useCard(slug, SD_DECK)
  const ref = slug ? sdCardBySlug.get(slug) : undefined
  const chapterContent = useChapterContent(ref?.chapter.slug)
  const item = ref && chapterContent ? resolveCard(ref, chapterContent) : undefined
  // Fetch the session's chapters in the background so each card opens instantly.
  useEffect(() => {
    if (queue) preloadChapters(new Set(queue.map((s) => sdCardBySlug.get(s)?.chapter.slug).filter((c): c is string => !!c)))
  }, [queue, preloadChapters, sdCardBySlug])
  // Concept cards have one reveal; design cards one per stage.
  const steps = item?.kind === 'design' ? item.design.stages.length : 1
  const canRate = stage >= steps

  useEffect(() => {
    window.scrollTo({ top: 0 })
  }, [index, queue])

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
  useReviewKeys({ enabled: !!queue && index < queue.length, stage, steps, canRate, setStage, onRate: (r) => void rate(r), onExit: () => navigate('/') })
  useRevealScroll(stage, (s) => `reveal-${s}`)

  if (!queue) return <Page><p className="text-body text-text-muted">Loading…</p></Page>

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
        linkOf={(s) => deck.chapterPath(sdCardBySlug.get(s)?.chapter.slug ?? '', sdCardBySlug.get(s)?.kind === 'design' ? 'design' : sdCardBySlug.get(s)?.kind === 'ask' ? undefined : 'cards')}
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

  if (!item || !card?.fsrs) return <Page><p className="text-body text-text-muted">Loading…</p></Page>
  const intervals = previewIntervals(card.fsrs, Date.now())
  const ch = item.chapter
  const diagram = item.kind === 'concept' ? diagramOf(item.content, item.card.diagram) : undefined

  const ratingRow = (
    <RatingBar
      prompt={item.kind === 'design' ? 'Could you have talked through all of it?' : 'How well did you remember it?'}
      onRate={rate}
      hint={(r) => (practice ? (r === 'again' ? 'again later' : 'practice') : r === 'again' ? 'this session' : formatInterval(intervals[r]))}
    />
  )

  return (
    <Page width="session" className="min-h-dvh">
      <SessionHeader done={offset + index} total={offset + queue.length} onClose={() => navigate('/')} closeLabel="End review" />
      {practiceText && <ModeBadge label={practiceText} />}

      <div className="grid grid-cols-1 gap-4">
        <Card as="article" className="flex min-w-0 flex-col gap-4">
          <div className="flex items-center justify-between gap-2">
            <CardKindBadge kind={item.kind} />
            <Link to={deck.chapterPath(ch.slug)} className="min-w-0 text-small text-text-muted hover:text-text">
              {chapterLabel(ch)} · {ch.title}
            </Link>
          </div>
          <h1 className="text-title text-text">{item.kind === 'design' ? item.design.prompt : item.kind === 'ask' ? `${ch.title}: what do you ask before designing?` : item.card.q}</h1>
          {item.kind === 'concept' && <CardTags tags={item.card.tags} companies={item.card.companies} />}
          {item.kind === 'design' && (
            <p className="text-body text-text-muted">
              Talk through it like an interview: requirements, API and data, the boxes, then the hard parts. Reveal one stage at a time.
            </p>
          )}
          {item.kind === 'concept' && stage === 0 && <p className="text-body text-text-muted">Answer it in your head first.</p>}
          {item.kind === 'ask' && stage === 0 && <p className="text-body text-text-muted">Name the questions, and why each one changes the design.</p>}
        </Card>

        <div className="flex min-w-0 flex-col gap-4">
          {item.kind !== 'design' ? (
            stage === 0 ? (
              <div className="flex flex-col lg:mx-auto lg:w-full lg:max-w-md">
                <Button size="lg" block onClick={() => setStage(1)}>
                  <IconEye size={20} /> Reveal answer
                  <Kbd tone="onAccent">Space</Kbd>
                </Button>
              </div>
            ) : (
              <div id="reveal-1" className="scroll-mt-8">
              <Card className="flex flex-col gap-4">
                <SectionLabel as="p">{item.kind === 'ask' ? 'Ask first' : 'Answer'}</SectionLabel>
                {item.kind === 'ask' ? <AskFirstList items={item.ask} /> : <ConceptAnswer card={item.card} />}
                <NoteEditor key={slug} slug={slug!} note={card.note} deck={SD_DECK} label="My note" placeholder="What tripped you up?" empty="Add a note to this card" />
                {diagram && (
                  <>
                    <Button variant="secondary" block onClick={() => setShowDiagram((v) => !v)} aria-expanded={showDiagram}>
                      {showDiagram ? 'Hide diagram' : `See it: ${diagram.title}`}
                    </Button>
                    {showDiagram && <Player key={diagram.id} visual={diagram.visual} title={diagram.title} />}
                  </>
                )}
                <ButtonLink to={deck.chapterPath(ch.slug)} variant="ghost" size="sm" className="-ml-3 self-start">
                  {deck.route === 'lld' ? 'Open the problem' : deck.route === 'tech' ? 'Open the topic' : 'Open the chapter'} <IconExternal size={16} />
                </ButtonLink>
              </Card>
              </div>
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
