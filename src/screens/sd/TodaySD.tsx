import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { IconArrow } from '../../components/icons'
import { GoalLine } from '../../components/GoalCard'
import { DeckHeader } from '../../components/DeckSwitcher'
import { Page } from '../../components/ui'
import { Card } from '../../components/ui/legacy'
import { ReviseHero, WeekStrip } from '../../components/ReviseHero'
import { SD_DECK, chapters, preloadChapters, sdCardBySlug } from '../../content/sd'
import { extendPlan } from '../../data/actions'
import { useCards } from '../../data/hooks'
import { usePlan } from '../../data/usePlan'

export default function TodaySD() {
  const cards = useCards(SD_DECK)
  const plan = usePlan(SD_DECK)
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
  const date = new Date().toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })

  const keepGoing = async () => {
    setExtending(true)
    const more = await extendPlan(3, Date.now(), SD_DECK)
    setExtending(false)
    if (more.length) navigate('/review/sd')
  }

  return (
    <Page width="medium">
      <DeckHeader title="Revise" overline={date} />

      <div className="flex flex-col gap-5">
        {cards && read.length === 0 ? (
          <Card className="flex flex-col gap-3">
            <h2 className="m-0 text-lg font-semibold">Start with a chapter you've read</h2>
            <p className="m-0 text-sm leading-relaxed text-ink-2">
              Cards only come up once you mark their chapter as read. Each chapter has a short recap and diagrams to look at first.
            </p>
            <Link to="/browse" className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent font-bold text-bg">
              See chapters <IconArrow size={18} />
            </Link>
          </Card>
        ) : (
          <>
            <ReviseHero
              total={plan?.slugs.length ?? 0}
              done={doneToday}
              remaining={remaining.length}
              minutes={Math.max(1, remaining.length - designs + designs * 5)}
              reviewTo="/review/sd"
              emptyHint="New cards from read chapters come in a few at a time."
              keepGoing={plan && read.length > 0 ? { label: 'Keep going: 3 more', busy: extending, onClick: keepGoing } : undefined}
              footer={<GoalLine deck={SD_DECK} />}
            />
            <WeekStrip deck={SD_DECK} />
          </>
        )}
      </div>
    </Page>
  )
}
