import { useState } from 'react'
import type { PaceTarget } from '../data/forecast'
import { useForecast, usePacing, type Limits } from '../data/usePace'
import { Button, ButtonLink, Card, CardHeader, Inset } from './ui'
import { LimitsConfirm } from './GoalCard'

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
/** `className` is for grid placement only (Stats spans it two columns on laptops). */
export function PaceCard({ deck, className = '' }: { deck: string; className?: string }) {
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
    <Card className={`flex min-h-59 flex-col gap-4 ${className}`}>
      <CardHeader title="Pace" right={f ? `at ${f.cardsPerDay}/day, ${f.newPerDay} new${f.catchUp ? ' (catching up)' : ''}` : undefined} />

      {goal && pacing && (
        <Inset className="flex flex-wrap items-center gap-x-2 gap-y-1 text-small">
          <span className="text-text-2">Goal {goalDate(goal)}</span>
          {pacing.daysLeft >= 1 ? (
            <>
              <span className="text-text-muted">
                {pacing.daysLeft} day{pacing.daysLeft === 1 ? '' : 's'} left
              </span>
              <span className={`ml-auto font-semibold ${status(pacing.mine.count > 0 ? pacing.mine : pacing.all) ? 'text-success' : 'text-warning'}`}>
                {status(pacing.mine.count > 0 ? pacing.mine : pacing.all) ? 'On track' : 'Behind'}
              </span>
            </>
          ) : (
            <span className="text-warning">date has passed</span>
          )}
        </Inset>
      )}

      {waiting ? (
        <span className="text-body text-text-muted">Working it out…</span>
      ) : (
        <div className="flex flex-col gap-4">
          <div className="grid gap-4 md:grid-cols-2 md:gap-8">
          {rows.map((r) => {
            const t = pacing && pacing.daysLeft >= 1 ? pacing[r.key] : null
            if (r.key === 'mine' && r.count === 0)
              return (
                <p key={r.key} className="text-body text-text-muted">
                  {dsa ? 'Mark problems solved to see when you’ll have reviewed them all.' : 'Mark chapters read to see when you’ll have reviewed their cards.'}
                </p>
              )
            return (
              <div key={r.key} className="flex flex-col gap-1">
                <div className="flex items-baseline justify-between gap-3">
                  <span className="text-body text-text-2">{r.label}</span>
                  <span className={`flex-none text-heading tabular-nums ${t ? (t.onTrack ? 'text-success' : 'text-warning') : 'text-text'}`}>{span(r.days)}</span>
                </div>
                <span className="text-small text-text-muted">
                  {r.hint}
                  {r.days !== null && r.days > 1 && <> Done around {finishOn(r.days)}.</>}
                  {t && !t.onTrack && (t.needed ? ` Needs ${t.needed.cardsPerDay}/day · ${t.needed.newPerDay} new.` : ' Not reachable by then even at the highest daily limit.')}
                </span>
                {t && <Suggest t={t} current={current} apply={apply} />}
              </div>
            )
          })}
          </div>
          <p className="text-small text-text-muted">
            Plays your daily plan forward assuming you finish each day’s cards. Seen cards keep coming back, so it’s slower than simple division.{' '}
            {f.ownMix ? 'Uses your own mix of Again / Hard / Good.' : 'Assumes 10% Again, 20% Hard, 70% Good until you have 30 reviews.'}
          </p>
          <ButtonLink to="/settings" variant="ghost" size="sm" className="-ml-3 self-start">
            {goal ? 'Change goal' : 'Set a goal date'}
          </ButtonLink>
        </div>
      )}
    </Card>
  )
}

const status = (t: PaceTarget) => t.onTrack

/** "Use 20/day · 6 new", asking once more (in a sheet) before changing the daily limits. */
function Suggest({ t, current, apply }: { t: PaceTarget; current: Limits; apply: (n: Limits) => void | Promise<unknown> }) {
  const [confirming, setConfirming] = useState(false)
  const n = t.needed
  if (t.onTrack || !n || (n.cardsPerDay === current.cardsPerDay && n.newPerDay === current.newPerDay)) return null
  return (
    <>
      <Button variant="secondary" size="sm" onClick={() => setConfirming(true)} className="mt-1 self-start">
        Use {n.cardsPerDay}/day · {n.newPerDay} new
      </Button>
      <LimitsConfirm open={confirming} onClose={() => setConfirming(false)} current={current} next={n} apply={apply} />
    </>
  )
}
