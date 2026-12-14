import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { GoalLine } from '../../components/GoalCard'
import { DeckHeader } from '../../components/DeckSwitcher'
import { ReviseLayout, ReviseStack, StackSlot } from '../../components/ReviseStack'
import { ButtonLink, Page } from '../../components/ui'
import { sd, type ChapterDeck } from '../../content/sd'
import { extendPlan, limitsFor, planCards } from '../../data/actions'
import { useCards, useSettings } from '../../data/hooks'
import { nextCard, reviseDate, tomorrowCount, stackMix } from '../../data/revise'
import { loadSession } from '../../data/session'
import { CardKindBadge } from '../../components/sd'
import { usePlan } from '../../data/usePlan'
import { dayKey } from '../../srs/day'
import { isNew } from '../../srs/queue'

/** Revise for a chapter deck (HLD, LLD or Tech): today's stack of cards from read chapters or topics, or solved problems. */
export default function TodaySD({ deck = sd }: { deck?: ChapterDeck }) {
  const { id: SD_DECK, chapters, preloadChapters, cardBySlug: sdCardBySlug } = deck
  const lld = deck.route === 'lld'
  const tech = deck.route === 'tech'
  const cards = useCards(SD_DECK)
  const plan = usePlan(SD_DECK)
  const settings = useSettings()
  const navigate = useNavigate()
  const [extending, setExtending] = useState(false)

  const read = chapters.filter((c) => cards?.get(c.slug)?.solved)
  const remaining = plan?.remaining ?? []
  // Fetch today's chapters in the background so the review opens instantly.
  const chaptersKey = [...new Set(remaining.map((s) => sdCardBySlug.get(s)?.chapter.slug).filter(Boolean))].join(',')
  useEffect(() => {
    if (chaptersKey) preloadChapters(chaptersKey.split(','))
  }, [chaptersKey, preloadChapters])
  const doneToday = plan ? plan.slugs.length - remaining.length : 0
  const designs = remaining.filter((s) => sdCardBySlug.get(s)?.kind === 'design').length
  const today = plan?.day ?? dayKey(Date.now(), settings.dayStartHour)
  const reviewable = planCards(settings, SD_DECK, [...(cards?.values() ?? [])].filter((c) => c.solved && c.fsrs && sdCardBySlug.has(c.slug)))
  // The next card's kind (Concept, Design, Ask first), never its chapter or question.
  const next = cards && remaining.length ? nextCard(remaining, cards, settings.order, Date.now(), loadSession(SD_DECK, today, 'plan')) : null
  const nextKind = next ? sdCardBySlug.get(next)?.kind : undefined
  const tomorrow =
    plan && remaining.length === 0 ? tomorrowCount(reviewable, today, settings.dayStartHour, limitsFor(settings, SD_DECK)) : undefined

  const keepGoing = async () => {
    setExtending(true)
    const more = await extendPlan(3, Date.now(), SD_DECK)
    setExtending(false)
    if (more.length) navigate(deck.reviewPath)
  }

  return (
    <Page className="min-h-tab-page">
      <DeckHeader title="Revise" overline={reviseDate()} />
      {cards && read.length === 0 ? (
        <StackSlot
          title={lld ? "Start with a problem you've solved" : tech ? "Start with a topic you've read" : "Start with a chapter you've read"}
          action={
            <ButtonLink to="/browse" size="lg" block>
              {lld ? 'See problems' : tech ? 'See topics' : 'See chapters'}
            </ButtonLink>
          }
        >
          {lld
            ? 'Cards come up once you mark a problem solved: its questions to ask first and its key design decisions.'
            : tech
            ? 'Cards come up once you mark a topic as read. Each topic has a one-glance overview and a cheat sheet to look at first.'
            : 'Cards only come up once you mark their chapter as read. Each chapter has a short recap and diagrams to look at first.'}
        </StackSlot>
      ) : (
        <ReviseLayout
          deck={SD_DECK}
          stack={
            <ReviseStack
              total={plan?.slugs.length ?? 0}
              done={doneToday}
              remaining={remaining.length}
              minutes={Math.max(1, remaining.length - designs + designs * 5)}
              reviewTo={deck.reviewPath}
              badge={nextKind && <CardKindBadge kind={nextKind} />}
              mix={stackMix(remaining.filter((k) => { const c = cards?.get(k); return !c || isNew(c) }).length, remaining.length)}
              tomorrow={tomorrow}
              emptyHint={lld ? 'New cards from solved problems come in a few at a time.' : tech ? 'New cards from read topics come in a few at a time.' : 'New cards from read chapters come in a few at a time.'}
              keepGoing={plan && read.length > 0 ? { label: 'Keep going: 3 more', busy: extending, onClick: keepGoing } : undefined}
            />
          }
          goal={<GoalLine deck={SD_DECK} />}
        />
      )}
    </Page>
  )
}
