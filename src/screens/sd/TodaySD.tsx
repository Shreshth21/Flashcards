import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { IconArrow } from '../../components/icons'
import { ModeChooser } from '../../components/ModeChooser'
import { ForecastCard } from '../../components/Forecast'
import { GoalCard } from '../../components/GoalCard'
import { DeckSwitcher } from '../../components/DeckSwitcher'
import { Card, Page, ProgressBar } from '../../components/ui'
import { SD_DECK, cardsOf, chapters, preloadChapters, sdCardBySlug } from '../../content/sd'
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
    <Page>
      <header className="flex flex-col gap-3 pt-1 md:flex-row md:items-end md:justify-between">
        <div className="flex flex-col gap-0.5">
          <span className="text-[13px] text-muted">{date}</span>
          <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">Revise</h1>
        </div>
        <DeckSwitcher />
      </header>

      <div className="grid gap-4 lg:grid-cols-2 lg:items-start lg:gap-8">
        <div className="flex flex-col gap-4 lg:sticky lg:top-8">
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
              </>
            )}
          </Card>
        )}
        {cards && <ModeChooser deck={SD_DECK} hasCards={read.length > 0} />}
        {cards && <ForecastCard deck={SD_DECK} />}
        {cards && <GoalCard deck={SD_DECK} />}
        </div>

        <section className="flex flex-col gap-3 md:rounded-[20px] md:border md:border-line md:bg-surface md:p-5">
          <div className="flex items-baseline justify-between">
            <h2 className="m-0 text-[17px] font-semibold">Chapters</h2>
            <span className="text-[13px] text-muted">
              {read.length} / {chapters.length} read
            </span>
          </div>
          <div className="flex flex-col gap-1">
            {chapters.map((ch) => {
              const own = cardsOf(ch)
              const learned = own.filter((k) => {
                const r = cards?.get(k.slug)?.lastRating
                return r && r !== 'again'
              }).length
              return (
                <Link key={ch.slug} to={`/sd/${ch.slug}`} className="-mx-2 flex min-h-12 items-center gap-3 rounded-lg px-2 py-2.5 text-sm transition-colors hover:bg-surface-2">
                  <span className="flex min-w-0 flex-1 items-baseline gap-3">
                    <span className="w-6 flex-none text-right font-mono text-xs text-muted">{ch.number}.</span>
                    <span className="min-w-0 leading-5 text-ink-2">{ch.title}</span>
                  </span>
                  <ProgressBar value={own.length ? learned / own.length : 0} color={learned === own.length ? 'bg-easy' : 'bg-accent'} className="h-1.5 w-[90px]" />
                  <span className="w-11 text-right font-mono text-xs text-muted">
                    {learned}/{own.length}
                  </span>
                </Link>
              )
            })}
          </div>
        </section>
      </div>
    </Page>
  )
}
