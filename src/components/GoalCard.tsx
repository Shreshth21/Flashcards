import { useState } from 'react'
import { Link } from 'react-router-dom'
import { usePacing } from '../data/usePace'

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
