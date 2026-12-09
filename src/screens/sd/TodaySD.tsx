import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { GoalLine } from '../../components/GoalCard'
import { DeckHeader } from '../../components/DeckSwitcher'
import { ReviseLayout, ReviseStack, StackSlot } from '../../components/ReviseStack'
import { ButtonLink, Page } from '../../components/ui'
import { SD_DECK, chapters, preloadChapters, sdCardBySlug } from '../../content/sd'
import { extendPlan } from '../../data/actions'
import { useCards, useSettings } from '../../data/hooks'
import { reviseDate, tomorrowCount, stackMix } from '../../data/revise'
import { usePlan } from '../../data/usePlan'
import { dayKey } from '../../srs/day'
import { isNew } from '../../srs/queue'

export default function TodaySD() {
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
  }, [chaptersKey])
  const doneToday = plan ? plan.slugs.length - remaining.length : 0
  const designs = remaining.filter((s) => sdCardBySlug.get(s)?.kind === 'design').length
  const today = plan?.day ?? dayKey(Date.now(), settings.dayStartHour)
  const reviewable = [...(cards?.values() ?? [])].filter((c) => c.solved && c.fsrs && sdCardBySlug.has(c.slug))
  const tomorrow =
    plan && remaining.length === 0 ? tomorrowCount(reviewable, today, settings.dayStartHour, { cardsPerDay: settings.sdCardsPerDay, newPerDay: settings.sdNewPerDay }) : undefined

  const keepGoing = async () => {
    setExtending(true)
    const more = await extendPlan(3, Date.now(), SD_DECK)
    setExtending(false)
    if (more.length) navigate('/review/sd')
  }

  return (
    <Page className="min-h-tab-page">
      <DeckHeader title="Revise" overline={reviseDate()} />
      {cards && read.length === 0 ? (
        <StackSlot
          title="Start with a chapter you've read"
          action={
            <ButtonLink to="/browse" size="lg" block>
              See chapters
            </ButtonLink>
          }
        >
          Cards only come up once you mark their chapter as read. Each chapter has a short recap and diagrams to look at first.
        </StackSlot>
      ) : (
        <ReviseLayout
          deck={SD_DECK}
          sd
          stack={
            <ReviseStack
              total={plan?.slugs.length ?? 0}
              done={doneToday}
              remaining={remaining.length}
              minutes={Math.max(1, remaining.length - designs + designs * 5)}
              reviewTo="/review/sd"
              mix={stackMix(remaining.filter((k) => { const c = cards?.get(k); return !c || isNew(c) }).length, remaining.length)}
              tomorrow={tomorrow}
              emptyHint="New cards from read chapters come in a few at a time."
              keepGoing={plan && read.length > 0 ? { label: 'Keep going: 3 more', busy: extending, onClick: keepGoing } : undefined}
            />
          }
          goal={<GoalLine deck={SD_DECK} />}
        />
      )}
    </Page>
  )
}
