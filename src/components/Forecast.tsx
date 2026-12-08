import { useRememberedState } from '../data/cache'
import { useEffect } from 'react'
import { useLiveQuery } from 'dexie-react-hooks'
import { DECK } from '../content'
import { db } from '../data/db'
import { computeForecast, type Forecast } from '../data/forecast'
import { useSettings } from '../data/hooks'
import { Link } from 'react-router-dom'
import { Card } from './ui'

function days(n: number | null) {
  if (n === null) return 'over a year'
  if (n <= 1) return 'today'
  if (n < 60) return `~${n} days`
  return `~${Math.round(n / 7)} weeks`
}

/** "How long until I've been through everything once?" at the current daily settings. */
export function ForecastCard({ deck, className = '' }: { deck: string; className?: string }) {
  const settings = useSettings()
  // Recompute when cards or reviews change (cheap counters), or the settings change.
  const stamp = useLiveQuery(async () => `${await db.cards.count()}:${await db.reviews.count()}`, [], '')
  const [cached, setF] = useRememberedState<Forecast>(`forecast:${deck}`)
  const f = cached ?? null
  useEffect(() => {
    let live = true
    const t = setTimeout(() => {
      computeForecast(deck).then((r) => live && setF(r))
    }, 50)
    return () => {
      live = false
      clearTimeout(t)
    }
  }, [deck, stamp, settings, setF])

  const dsa = deck === DECK
  return (
    <Card className={`flex flex-col gap-3 ${className}`}>
      <div className="flex items-baseline justify-between gap-3">
        <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Forecast</span>
        {f && (
          <span className="text-right text-xs text-muted">
            {f.cardsPerDay}/day · {f.newPerDay} new{f.catchUp ? ' (catching up)' : ''}
          </span>
        )}
      </div>
      {!f ? (
        <span className="text-sm text-muted">Working it out…</span>
      ) : (
        <div className="flex flex-col gap-2.5">
          <div className="flex items-baseline justify-between gap-3">
            <span className="text-sm leading-snug text-ink-2">
              {f.mine.count === 0
                ? dsa
                  ? 'Mark problems solved to see when you’ll have reviewed them all'
                  : 'Mark chapters read to see when you’ll have reviewed their cards'
                : dsa
                  ? `Every solved problem (${f.mine.count}) reviewed at least once`
                  : `Every card from read chapters (${f.mine.count}) reviewed at least once`}
            </span>
            {f.mine.count > 0 && <span className="flex-none font-mono text-[15px] font-semibold text-ink">{days(f.mine.days)}</span>}
          </div>
          <div className="flex items-baseline justify-between gap-3">
            <span className="text-sm leading-snug text-ink-2">
              {dsa ? `All ${f.all.count}, if all were solved` : `All ${f.all.count} cards, if every chapter were read`}
            </span>
            <span className="flex-none font-mono text-[15px] font-semibold text-ink">{days(f.all.days)}</span>
          </div>
          <p className="m-0 text-xs leading-relaxed text-muted">
            Plays your daily plan forward, counting from today, assuming you finish each day’s cards.
            Cards you’ve seen keep coming back too, so it’s slower than simple division.{' '}
            {f.ownMix ? 'Uses your own mix of Again / Hard / Good.' : 'Assumes 10% Again, 20% Hard, 70% Good until you have 30 reviews.'}
          </p>
          {!(dsa ? settings.goalDate : settings.sdGoalDate) && (
            <Link to="/settings" className="self-start text-[13px] font-semibold text-accent">
              Set a goal date
            </Link>
          )}
        </div>
      )}
    </Card>
  )
}
