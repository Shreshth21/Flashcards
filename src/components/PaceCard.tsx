import { useState } from 'react'
import { Link } from 'react-router-dom'
import type { PaceTarget } from '../data/forecast'
import { useForecast, usePacing, type Limits } from '../data/usePace'
import { Card } from './ui'

const fmtDate = (d: Date) => d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })
const goalDate = (d: string) => new Date(`${d}T12:00:00`).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
const finishOn = (days: number) => fmtDate(new Date(Date.now() + Math.max(0, days - 1) * 86_400_000))

function span(n: number | null) {
  if (n === null) return 'over a year'
  if (n <= 1) return 'today'
  if (n < 60) return `~${n} days`
  return `~${Math.round(n / 7)} weeks`
}

/**
 * One card per deck answering "when will I have been through everything once?" at the current
 * daily limits, and, when a goal date is set, whether that is in time and what would be.
 */
export function PaceCard({ deck }: { deck: string }) {
  const f = useForecast(deck)
  const { dsa, goal, p, current, apply } = usePacing(deck)
  const pacing = goal ? p : null
  const waiting = !f || (goal && !p)

  const rows: { key: 'mine' | 'all'; label: string; count: number; days: number | null; hint: string }[] = f
    ? [
        {
          key: 'mine',
          label: dsa ? `Your ${f.mine.count} solved problems` : `Your ${f.mine.count} cards from read chapters`,
          count: f.mine.count,
          days: f.mine.days,
          hint: dsa ? 'Each reviewed at least once.' : 'Each card reviewed at least once.',
        },
        {
          key: 'all',
          label: dsa ? `All ${f.all.count} problems` : `All ${f.all.count} cards`,
          count: f.all.count,
          days: f.all.days,
          hint: dsa ? 'If everything else were solved today.' : 'If every chapter were read today.',
        },
      ]
    : []

  return (
    <Card className="flex min-h-[236px] flex-col gap-4">
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
        <h2 className="m-0 text-[15px] font-semibold">Pace</h2>
        {f && (
          <span className="text-xs text-muted">
            at {f.cardsPerDay}/day · {f.newPerDay} new{f.catchUp ? ' (catching up)' : ''}
          </span>
        )}
      </div>

      {goal && pacing && (
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1 rounded-xl bg-surface-2 px-3 py-2 text-[13px]">
          <span className="text-ink-2">Goal {goalDate(goal)}</span>
          <span className="text-muted">·</span>
          {pacing.daysLeft >= 1 ? (
            <>
              <span className="text-muted">
                {pacing.daysLeft} day{pacing.daysLeft === 1 ? '' : 's'} left
              </span>
              <span className={`ml-auto font-semibold ${status(pacing.mine.count > 0 ? pacing.mine : pacing.all) ? 'text-easy' : 'text-medium'}`}>
                {status(pacing.mine.count > 0 ? pacing.mine : pacing.all) ? 'On track' : 'Behind'}
              </span>
            </>
          ) : (
            <span className="text-medium">date has passed</span>
          )}
        </div>
      )}

      {waiting ? (
        <span className="text-sm text-muted">Working it out…</span>
      ) : (
        <div className="flex flex-col gap-3.5">
          <div className="grid gap-3.5 md:grid-cols-2 md:gap-8">
          {rows.map((r) => {
            const t = pacing && pacing.daysLeft >= 1 ? pacing[r.key] : null
            if (r.key === 'mine' && r.count === 0)
              return (
                <p key={r.key} className="m-0 text-sm text-muted">
                  {dsa ? 'Mark problems solved to see when you’ll have reviewed them all.' : 'Mark chapters read to see when you’ll have reviewed their cards.'}
                </p>
              )
            return (
              <div key={r.key} className="flex flex-col gap-1">
                <div className="flex items-baseline justify-between gap-3">
                  <span className="text-sm leading-snug text-ink-2">{r.label}</span>
                  <span className={`flex-none font-mono text-[15px] font-semibold ${t ? (t.onTrack ? 'text-easy' : 'text-medium') : 'text-ink'}`}>{span(r.days)}</span>
                </div>
                <span className="text-xs leading-relaxed text-muted">
                  {r.hint}
                  {r.days !== null && r.days > 1 && <> Done around {finishOn(r.days)}.</>}
                  {t && !t.onTrack && (t.needed ? ` Needs ${t.needed.cardsPerDay}/day · ${t.needed.newPerDay} new.` : ' Not reachable by then even at the highest daily limit.')}
                </span>
                {t && <Suggest t={t} current={current} apply={apply} />}
              </div>
            )
          })}
          </div>
          <p className="m-0 text-[11px] leading-relaxed text-muted">
            Plays your daily plan forward assuming you finish each day’s cards. Seen cards keep coming back, so it’s slower than simple division.{' '}
            {f.ownMix ? 'Uses your own mix of Again / Hard / Good.' : 'Assumes 10% Again, 20% Hard, 70% Good until you have 30 reviews.'}
          </p>
          <Link to="/settings" className="self-start text-[13px] font-semibold text-accent">
            {goal ? 'Change goal' : 'Set a goal date'}
          </Link>
        </div>
      )}
    </Card>
  )
}

const status = (t: PaceTarget) => t.onTrack

/** "Use 20/day · 6 new", asking once more before changing the daily limits. */
function Suggest({ t, current, apply }: { t: PaceTarget; current: Limits; apply: (n: Limits) => void }) {
  const [confirming, setConfirming] = useState(false)
  const n = t.needed
  if (t.onTrack || !n || (n.cardsPerDay === current.cardsPerDay && n.newPerDay === current.newPerDay)) return null
  if (!confirming)
    return (
      <button
        type="button"
        onClick={() => setConfirming(true)}
        className="mt-1 h-9 self-start rounded-xl border border-line-2 px-3 text-[13px] font-semibold text-accent hover:bg-surface-2"
      >
        Use {n.cardsPerDay}/day · {n.newPerDay} new
      </button>
    )
  return (
    <div className="mt-1 flex flex-wrap items-center gap-2 text-[13px]">
      <span className="text-ink-2">
        Change daily limits to {n.cardsPerDay}/day · {n.newPerDay} new?
      </span>
      <button
        type="button"
        onClick={() => {
          apply(n)
          setConfirming(false)
        }}
        className="h-9 rounded-lg bg-accent px-3 font-semibold text-bg"
      >
        Change
      </button>
      <button type="button" onClick={() => setConfirming(false)} className="h-9 px-1 text-muted">
        Cancel
      </button>
    </div>
  )
}
