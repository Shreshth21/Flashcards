import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { IconDevice } from '../components/icons'
import { Badge, ButtonLink, ListRow, Page, RowGroup } from '../components/ui'
import { DECK, preloadProblems, problemBySlug } from '../content'
import { extendPlan } from '../data/actions'
import { useCards, useSettings } from '../data/hooks'
import { backlogCount, effectiveNewPerDay } from '../data/newOrder'
import { nextCard, reviseDate, tomorrowCount, stackMix } from '../data/revise'
import { loadSession } from '../data/session'
import { usePlan } from '../data/usePlan'
import { CatchUpOffer } from '../components/CatchUp'
import { GoalLine } from '../components/GoalCard'
import { DeckHeader } from '../components/DeckSwitcher'
import { DeckPanes } from '../components/DeckPanes'
import { ReviseLayout, ReviseStack, StackSlot } from '../components/ReviseStack'
import { dayKey } from '../srs/day'
import { useSyncStatus } from '../sync'
import TodaySD from './sd/TodaySD'
import { lld } from '../content/lld'
import { tech } from '../content/tech'
import { isNew } from '../srs/queue'

export default function Today() {
  return <DeckPanes dsa={() => <TodayDSA />} sd={() => <TodaySD />} lld={() => <TodaySD deck={lld} />} tech={() => <TodaySD deck={tech} />} />
}

function TodayDSA() {
  const cards = useCards()
  const plan = usePlan()
  const settings = useSettings()
  const navigate = useNavigate()
  const [extending, setExtending] = useState(false)
  const sync = useSyncStatus()

  const reviewable = [...(cards?.values() ?? [])].filter((c) => c.solved && c.fsrs && problemBySlug.get(c.slug)?.hasContent)
  const solvedCount = [...(cards?.values() ?? [])].filter((c) => c.solved).length
  const remaining = plan?.remaining ?? []
  // Fetch today's write-ups in the background so the review opens instantly.
  const remainingKey = remaining.join(',')
  useEffect(() => {
    if (remainingKey) preloadProblems(remainingKey.split(','))
  }, [remainingKey])
  const doneToday = plan ? plan.slugs.length - remaining.length : 0
  const today = plan?.day ?? dayKey(Date.now(), settings.dayStartHour)

  // The next card's difficulty, never its pattern or title.
  const next = cards && remaining.length ? nextCard(remaining, cards, settings.order, Date.now(), loadSession(DECK, today, 'plan')) : null
  const difficulty = next ? problemBySlug.get(next)?.difficulty : undefined
  const tomorrow =
    plan && remaining.length === 0
      ? tomorrowCount(reviewable, today, settings.dayStartHour, { cardsPerDay: settings.cardsPerDay, newPerDay: effectiveNewPerDay(settings, backlogCount(reviewable)) })
      : undefined

  const keepGoing = async () => {
    setExtending(true)
    const more = await extendPlan(5)
    setExtending(false)
    if (more.length) navigate('/review')
  }

  return (
    <Page className="min-h-tab-page">
      <DeckHeader title="Revise" overline={reviseDate()} />
      {sync.ready && !sync.user && (
        <div className="lg:hidden">
          <RowGroup>
            <ListRow to="/settings" leading={<IconDevice size={18} className="text-warning" />} title="Progress is saved on this device. Sign in from Settings to sync it." />
          </RowGroup>
        </div>
      )}
      <CatchUpOffer />
      {cards && solvedCount === 0 ? (
        <StackSlot
          title="Start by marking what you've solved"
          action={
            <ButtonLink to="/browse" size="lg" block>
              Go to Browse
            </ButtonLink>
          }
          secondary={
            <ButtonLink to="/import" variant="secondary" block>
              Import from LeetCode (laptop)
            </ButtonLink>
          }
        >
          Only problems you've marked as solved come up for review. In Browse, each category has a Mark all solved button, or tick
          problems one by one.
        </StackSlot>
      ) : (
        <ReviseLayout
          deck={DECK}
          stack={
            <ReviseStack
              total={plan?.slugs.length ?? 0}
              done={doneToday}
              remaining={remaining.length}
              minutes={Math.max(1, remaining.length * 3)}
              reviewTo="/review"
              mix={stackMix(remaining.filter((k) => { const c = cards?.get(k); return !c || isNew(c) }).length, remaining.length)}
              badge={difficulty && <Badge difficulty={difficulty} />}
              tomorrow={tomorrow}
              emptyHint="Your next reviews show up here when they are due."
              keepGoing={plan && solvedCount > 0 ? { label: 'Keep going: 5 more', busy: extending, onClick: keepGoing } : undefined}
            />
          }
          goal={<GoalLine deck={DECK} />}
        />
      )}
    </Page>
  )
}
