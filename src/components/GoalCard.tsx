import { useRememberedState } from '../data/cache'
import { useEffect, useState } from 'react'
import { useLiveQuery } from 'dexie-react-hooks'
import { Link } from 'react-router-dom'
import { DECK } from '../content'
import { saveSettings } from '../data/actions'
import { db } from '../data/db'
import { computePacing, type Pacing, type PaceTarget } from '../data/forecast'
import { useSettings } from '../data/hooks'
import { Card } from './ui'

const fmtDate = (d: string) => new Date(`${d}T12:00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })

/** Pacing for a deck's goal date, recomputed when cards, reviews or settings change. */
function usePacing(deck: string) {
  const settings = useSettings()
  const dsa = deck === DECK
  const goal = dsa ? settings.goalDate : settings.sdGoalDate
  const stamp = useLiveQuery(async () => `${await db.cards.count()}:${await db.reviews.count()}`, [], '')
  const [cachedPacing, setP] = useRememberedState<Pacing>(`pacing:${deck}`)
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
  // A result for an earlier goal date is stale until the new one arrives.
  const p = goal && cachedPacing?.goal === goal ? cachedPacing : null
  const current = dsa ? { cardsPerDay: settings.cardsPerDay, newPerDay: settings.newPerDay } : { cardsPerDay: settings.sdCardsPerDay, newPerDay: settings.sdNewPerDay }
  const apply = (n: { cardsPerDay: number; newPerDay: number }) =>
    saveSettings(dsa ? { cardsPerDay: n.cardsPerDay, newPerDay: n.newPerDay } : { sdCardsPerDay: n.cardsPerDay, sdNewPerDay: n.newPerDay })
  return { dsa, goal, p, current, apply }
}

const shortDate = (d: string) => new Date(`${d}T12:00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short' })

/**
 * One line for the Revise screen, shown only when a goal is set and the current pace
 * misses it. Tapping the suggestion asks once more before changing the daily limits.
 */
export function GoalLine({ deck }: { deck: string }) {
  const { goal, p, current, apply } = usePacing(deck)
  const [confirming, setConfirming] = useState(false)
  if (!goal || !p || p.daysLeft < 1) return null
  // The target that matters today: what you've already got, else the whole deck.
  const t = p.mine.count > 0 ? p.mine : p.all
  if (t.onTrack) return null
  const n = t.needed
  const same = n && n.cardsPerDay === current.cardsPerDay && n.newPerDay === current.newPerDay
  return (
    <div className="flex flex-wrap items-center gap-x-2 gap-y-1.5 text-[13px] leading-snug">
      <span className="text-medium">Behind your {shortDate(goal)} goal</span>
      {n && !same && !confirming && (
        <>
          <span className="text-muted">·</span>
          <button type="button" onClick={() => setConfirming(true)} className="min-h-8 font-semibold text-accent underline-offset-2 hover:underline">
            use {n.cardsPerDay}/day{n.newPerDay !== current.newPerDay ? ` · ${n.newPerDay} new` : ''}
          </button>
        </>
      )}
      {!n && (
        <>
          <span className="text-muted">·</span>
          <Link to="/stats" className="font-semibold text-accent">
            see Stats
          </Link>
        </>
      )}
      {n && confirming && (
        <span className="flex flex-wrap items-center gap-2">
          <span className="text-ink-2">
            Change to {n.cardsPerDay}/day · {n.newPerDay} new?
          </span>
          <button
            type="button"
            onClick={() => {
              apply(n)
              setConfirming(false)
            }}
            className="min-h-8 rounded-lg bg-accent px-3 font-semibold text-bg"
          >
            Change
          </button>
          <button type="button" onClick={() => setConfirming(false)} className="min-h-8 px-1 text-muted">
            Cancel
          </button>
        </span>
      )}
    </div>
  )
}

/** Goal pacing: are today's daily limits enough to get through everything by the goal date? */
export function GoalCard({ deck, className = '' }: { deck: string; className?: string }) {
  const { dsa, goal, p, current, apply } = usePacing(deck)
  if (!goal) return null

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
