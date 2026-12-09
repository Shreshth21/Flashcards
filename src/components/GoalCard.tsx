import { useState } from 'react'
import { usePacing, type Limits } from '../data/usePace'
import { Button, ButtonLink, ConfirmSheet } from './ui'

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
    <div className="flex flex-wrap items-center gap-x-1 gap-y-1 px-1 text-small">
      <span className="text-warning">Behind your {shortDate(goal)} goal.</span>
      {n && !same && (
        <Button variant="ghost" size="sm" onClick={() => setConfirming(true)}>
          Use {n.cardsPerDay}/day{n.newPerDay !== current.newPerDay ? `, ${n.newPerDay} new` : ''}
        </Button>
      )}
      {!n && (
        <ButtonLink variant="ghost" size="sm" to="/stats">
          See Stats
        </ButtonLink>
      )}
      {n && <LimitsConfirm open={confirming} onClose={() => setConfirming(false)} current={current} next={n} apply={apply} />}
    </div>
  )
}

/** "Change daily limits?" sheet shared by the Revise goal line and the Pace card on Stats. */
export function LimitsConfirm({
  open,
  onClose,
  current,
  next,
  apply,
}: {
  open: boolean
  onClose: () => void
  current: Limits
  next: Limits
  apply: (n: Limits) => void | Promise<unknown>
}) {
  return (
    <ConfirmSheet
      open={open}
      onClose={onClose}
      title="Change daily limits?"
      confirmLabel={`Use ${next.cardsPerDay}/day`}
      onConfirm={async () => {
        await apply(next)
        onClose()
      }}
    >
      <p className="m-0">
        From {current.cardsPerDay}/day · {current.newPerDay} new to{' '}
        <span className="font-semibold text-text">
          {next.cardsPerDay}/day · {next.newPerDay} new
        </span>
        . Today's plan is rebuilt with the new limits.
      </p>
    </ConfirmSheet>
  )
}
