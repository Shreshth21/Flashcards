import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { IconArrow } from '../../components/icons'
import { GoalLine } from '../../components/GoalCard'
import { DeckHeader } from '../../components/DeckSwitcher'
import { Card, Page } from '../../components/ui'
import { SD_DECK, blocks, chapters, preloadChapters, sdCardBySlug } from '../../content/sd'
import type { CardState } from '../../data/types'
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

      <div className="flex flex-col gap-4">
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
          <Card className="flex flex-col gap-4 rounded-[20px] p-5">
            {remaining.length > 0 ? (
              <>
                <div className="flex items-end justify-between">
                  <div className="flex flex-col gap-1">
                    <span className="text-[13px] text-muted">Due for review</span>
                    <span className="text-[44px] leading-none font-bold tracking-tight">{remaining.length}</span>
                  </div>
                  <span className="text-right text-[13px] text-muted">
                    ~{Math.max(1, (remaining.length - designs) + designs * 5)} min
                    {doneToday > 0 && (
                      <>
                        <br />
                        {doneToday} done
                      </>
                    )}
                  </span>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {chapters
                    .map((ch) => [ch, remaining.filter((s) => sdCardBySlug.get(s)?.chapter.slug === ch.slug).length] as const)
                    .filter(([, n]) => n > 0)
                    .map(([ch, n]) => (
                      <span key={ch.slug} className="rounded-full bg-surface-2 px-2.5 py-1 text-xs text-ink-2">
                        {ch.title} {n}
                      </span>
                    ))}
                </div>
                <Link to="/review/sd" className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
                  Start review <IconArrow size={18} />
                </Link>
                <GoalLine deck={SD_DECK} />
              </>
            ) : (
              <>
                <div className="flex flex-col gap-1">
                  <span className="text-lg font-semibold">{doneToday > 0 ? 'All done for today' : 'Nothing due today'}</span>
                  <span className="text-sm text-muted">
                    {doneToday > 0 ? `You reviewed ${doneToday} card${doneToday === 1 ? '' : 's'}.` : 'New cards from read chapters come in a few at a time.'}
                  </span>
                </div>
                {plan && read.length > 0 && (
                  <button type="button" onClick={keepGoing} disabled={extending} className="flex h-12 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent">
                    {extending ? 'Finding cards…' : 'Keep going: 3 more'}
                  </button>
                )}
                <GoalLine deck={SD_DECK} />
              </>
            )}
          </Card>
        )}
        {cards && <NextUnread cards={cards} />}
      </div>
    </Page>
  )
}

/** One quiet line: the next chapter to read in book order, then the next building block. */
function NextUnread({ cards }: { cards: Map<string, CardState> }) {
  const nextCh = chapters.find((c) => !cards.get(c.slug)?.solved)
  const nextBlock = nextCh ? undefined : blocks.find((b) => !cards.get(b.slug)?.solved)
  const target = nextCh ?? nextBlock
  if (!target) return null
  return (
    <Link to={`/sd/${target.slug}`} className="-mt-1 flex items-baseline gap-2 px-1 text-[13px] text-muted hover:text-ink">
      <span className="flex-none">{nextCh ? 'Next unread:' : 'Next block:'}</span>
      <span className="min-w-0 text-ink-2">{nextCh ? `${nextCh.number}. ${nextCh.title}` : target.title}</span>
      <IconArrow size={13} className="flex-none self-center" />
    </Link>
  )
}
