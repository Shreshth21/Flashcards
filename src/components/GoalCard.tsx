import { useRememberedState } from '../data/cache'
import { useEffect } from 'react'
import { useLiveQuery } from 'dexie-react-hooks'
import { Link } from 'react-router-dom'
import { DECK } from '../content'
import { saveSettings } from '../data/actions'
import { db } from '../data/db'
import { computePacing, type Pacing, type PaceTarget } from '../data/forecast'
import { useSettings } from '../data/hooks'
import { Card } from './ui'

const fmtDate = (d: string) => new Date(`${d}T12:00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })

/** Goal pacing: are today's daily limits enough to get through everything by the goal date? */
export function GoalCard({ deck, className = '' }: { deck: string; className?: string }) {
  const settings = useSettings()
  const dsa = deck === DECK
  const goal = dsa ? settings.goalDate : settings.sdGoalDate
  const stamp = useLiveQuery(async () => `${await db.cards.count()}:${await db.reviews.count()}`, [], '')
  const [cachedPacing, setP] = useRememberedState<Pacing>(`pacing:${deck}`)
  const result = cachedPacing ?? null
  useEffect(() => {
    if (!goal) return
    let live = true
    const t = setTimeout(() => {
      computePacing(deck, goal).then((r) => live && setP(r))
    }, 120)
    return () => {
      live = false
      clearTimeout(t)
    }
  }, [deck, goal, stamp, settings, setP])

  if (!goal) return null
  // A result for an earlier goal date is stale until the new one arrives.
  const p = result?.goal === goal ? result : null
  const current = dsa ? { cardsPerDay: settings.cardsPerDay, newPerDay: settings.newPerDay } : { cardsPerDay: settings.sdCardsPerDay, newPerDay: settings.sdNewPerDay }
  const apply = (n: { cardsPerDay: number; newPerDay: number }) =>
    saveSettings(dsa ? { cardsPerDay: n.cardsPerDay, newPerDay: n.newPerDay } : { sdCardsPerDay: n.cardsPerDay, sdNewPerDay: n.newPerDay })

  return (
    <Card className={`flex flex-col gap-3 ${className}`}>
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
        <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Goal · {fmtDate(goal)}</span>
        {p && <span className="text-xs text-muted">{p.daysLeft >= 1 ? `${p.daysLeft} day${p.daysLeft === 1 ? '' : 's'} left` : 'date has passed'}</span>}
      </div>
      {!p ? (
        <span className="text-sm text-muted">Working out the pace…</span>
      ) : p.daysLeft < 1 ? (
        <p className="m-0 text-sm text-ink-2">
          That date has passed.{' '}
          <Link to="/settings" className="font-semibold text-accent">
            Pick a new one
          </Link>
        </p>
      ) : (
        <div className="flex flex-col gap-3">
          {p.mine.count > 0 && <Target t={p.mine} label={dsa ? `Every solved problem (${p.mine.count}) once` : `Every card from read chapters (${p.mine.count}) once`} current={current} apply={apply} />}
          <Target t={p.all} label={dsa ? `All ${p.all.count}, if all were solved` : `All ${p.all.count} cards, if every chapter were read`} current={current} apply={apply} />
          <p className="m-0 text-xs leading-relaxed text-muted">
            Same simulation as the forecast, checked again each day. Nothing changes until you tap a button.
          </p>
        </div>
      )}
    </Card>
  )
}

function Target({
  t,
  label,
  current,
  apply,
}: {
  t: PaceTarget
  label: string
  current: { cardsPerDay: number; newPerDay: number }
  apply: (n: { cardsPerDay: number; newPerDay: number }) => void
}) {
  const same = t.needed && t.needed.cardsPerDay === current.cardsPerDay && t.needed.newPerDay === current.newPerDay
  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-baseline justify-between gap-3">
        <span className="text-sm leading-snug text-ink-2">{label}</span>
        <span className={`flex-none text-sm font-semibold ${t.onTrack ? 'text-easy' : 'text-medium'}`}>{t.onTrack ? 'On track' : 'Behind'}</span>
      </div>
      <span className="text-xs leading-relaxed text-muted">
        {t.days === null ? 'Over a year' : `~${t.days} days`} at {current.cardsPerDay}/day · {current.newPerDay} new.{' '}
        {t.onTrack ? '' : t.needed ? `Needs ${t.needed.cardsPerDay}/day · ${t.needed.newPerDay} new.` : 'Not reachable by that date even at the highest daily limit.'}
      </span>
      {!t.onTrack && t.needed && !same && (
        <button
          type="button"
          onClick={() => apply(t.needed!)}
          className="mt-0.5 h-10 self-start rounded-xl border border-line-2 px-3.5 text-[13px] font-semibold text-accent hover:bg-surface-2"
        >
          Use {t.needed.cardsPerDay}/day · {t.needed.newPerDay} new
        </button>
      )}
    </div>
  )
}
