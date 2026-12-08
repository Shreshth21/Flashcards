import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { IconArrow, IconDevice } from '../components/icons'
import { Card, Page, ProgressBar } from '../components/ui'
import { categories, DECK, preloadProblems, problemBySlug, problems } from '../content'
import { extendPlan } from '../data/actions'
import { useCards } from '../data/hooks'
import { usePlan } from '../data/usePlan'
import { ModeChooser } from '../components/ModeChooser'
import { CatchUpOffer } from '../components/CatchUp'
import { ForecastCard } from '../components/Forecast'
import { GoalCard } from '../components/GoalCard'
import { DeckSwitcher } from '../components/DeckSwitcher'
import { SD_DECK } from '../content/sd'
import { useDeck } from '../data/deck'
import { useSyncStatus } from '../sync'
import TodaySD from './sd/TodaySD'

export default function Today() {
  return useDeck() === SD_DECK ? <TodaySD /> : <TodayDSA />
}

function TodayDSA() {
  const cards = useCards()
  const plan = usePlan()
  const navigate = useNavigate()
  const [extending, setExtending] = useState(false)
  const sync = useSyncStatus()

  const solvedSet = new Set([...(cards?.values() ?? [])].filter((c) => c.solved).map((c) => c.slug))
  const solvedCount = solvedSet.size
  const written = problems.filter((p) => p.hasContent).length
  const remaining = plan?.remaining ?? []
  // Fetch today's write-ups in the background so the review opens instantly.
  const remainingKey = remaining.join(',')
  useEffect(() => {
    if (remainingKey) preloadProblems(remainingKey.split(','))
  }, [remainingKey])
  const doneToday = plan ? plan.slugs.length - remaining.length : 0

  const catCounts = new Map<string, number>()
  for (const s of remaining) {
    const cat = problemBySlug.get(s)?.category
    if (cat) catCounts.set(cat, (catCounts.get(cat) ?? 0) + 1)
  }

  const date = new Date().toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })

  const keepGoing = async () => {
    setExtending(true)
    const more = await extendPlan(5)
    setExtending(false)
    if (more.length) navigate('/review')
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
      {sync.ready && !sync.user && (
        <Link to="/settings" className="flex items-center gap-2.5 rounded-xl border border-line bg-surface px-3 py-2.5 text-[13px] text-muted md:hidden">
          <IconDevice size={16} className="text-medium" />
          <span className="flex-1">Progress is saved on this device. Sign in from Settings to sync it.</span>
        </Link>
      )}

      <CatchUpOffer />
      {cards && solvedCount === 0 ? (
        <Card className="flex flex-col gap-3">
          <h2 className="m-0 text-lg font-semibold">Start by marking what you've solved</h2>
          <p className="m-0 text-sm leading-relaxed text-ink-2">
            Only problems you've marked as solved show up for review. In Browse, each category has a <b>Mark all solved</b> button,
            or tick problems one by one.
          </p>
          <Link to="/browse" className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent font-bold text-bg">
            Go to Browse <IconArrow size={18} />
          </Link>
          <Link to="/import" className="flex h-12 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent hover:bg-surface-2">
            Import from LeetCode (laptop)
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
                  ~{Math.max(1, remaining.length * 3)} min
                  {doneToday > 0 && (
                    <>
                      <br />
                      {doneToday} done
                    </>
                  )}
                </span>
              </div>
              {catCounts.size > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {[...catCounts].map(([id, n]) => (
                    <span key={id} className="rounded-full bg-surface-2 px-2.5 py-1 text-xs text-ink-2">
                      {categories.find((c) => c.id === id)?.name} {n}
                    </span>
                  ))}
                </div>
              )}
              <Link to="/review" className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
                Start review <IconArrow size={18} />
              </Link>
            </>
          ) : (
            <>
              <div className="flex flex-col gap-1">
                <span className="text-lg font-semibold">{doneToday > 0 ? 'All done for today' : 'Nothing due today'}</span>
                <span className="text-sm text-muted">
                  {doneToday > 0 ? `You reviewed ${doneToday} card${doneToday === 1 ? '' : 's'}.` : 'Your next reviews show up here when they are due.'}
                </span>
              </div>
              {plan && solvedCount > 0 && (
                <button
                  type="button"
                  onClick={keepGoing}
                  disabled={extending}
                  className="flex h-12 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent"
                >
                  {extending ? 'Finding cards…' : 'Keep going: 5 more'}
                </button>
              )}
            </>
          )}
        </Card>
      )}
      {cards && <ModeChooser deck={DECK} hasCards={solvedCount > 0} />}
      {cards && <ForecastCard deck={DECK} />}
      {cards && <GoalCard deck={DECK} />}

      </div>
      <section className="flex flex-col gap-3 md:rounded-[20px] md:border md:border-line md:bg-surface md:p-5">
        <div className="flex items-baseline justify-between">
          <h2 className="m-0 text-[17px] font-semibold">Progress</h2>
          <span className="text-[13px] text-muted">
            {solvedCount} / {problems.length} solved
          </span>
        </div>
        <ProgressBar value={solvedCount / problems.length} />
        <div className="flex flex-col">
          {categories.map((cat) => {
            const inCat = problems.filter((p) => p.category === cat.id)
            const done = inCat.filter((p) => solvedSet.has(p.slug)).length
            const complete = done === inCat.length
            return (
              <Link key={cat.id} to={`/browse?cat=${cat.id}`} className="-mx-2 flex min-h-9 items-center gap-3 rounded-lg px-2 text-sm transition-colors hover:bg-surface-2">
                <span className="flex-1 text-ink-2">{cat.name}</span>
                <ProgressBar value={done / inCat.length} color={complete ? 'bg-easy' : 'bg-accent'} className="h-1.5 w-[110px]" />
                <span className="w-11 text-right font-mono text-xs text-muted">
                  {done}/{inCat.length}
                </span>
              </Link>
            )
          })}
        </div>
        <p className="m-0 text-xs text-muted">
          Problem write-ups available for {written} of {problems.length}. The rest are being written; you can still track them.
        </p>
      </section>
      </div>
    </Page>
  )
}
