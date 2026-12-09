import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { useReviews, useSettings } from '../data/hooks'
import { streakFrom } from '../data/streak'
import { addDays, dayKey } from '../srs/day'
import { IconArrow, IconCheck } from './icons'
import { Card } from './ui/legacy'

/** Today's progress as a ring. Fills as cards are rated; turns green with a tick when all are done. */
function Ring({ done, total, children }: { done: number; total: number; children: ReactNode }) {
  const size = 132
  const stroke = 9
  const r = (size - stroke) / 2
  const c = 2 * Math.PI * r
  const frac = total > 0 ? Math.min(1, done / total) : 0
  const complete = total > 0 && done >= total
  return (
    <div className="relative flex-none" style={{ width: size, height: size }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="-rotate-90" aria-hidden>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--color-line-2)" strokeWidth={stroke} />
        {frac > 0 && (
          <circle
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke={complete ? 'var(--color-easy)' : 'var(--color-accent)'}
            strokeWidth={stroke}
            strokeLinecap="round"
            strokeDasharray={c}
            strokeDashoffset={c * (1 - frac)}
            style={{ transition: 'stroke-dashoffset 500ms ease' }}
          />
        )}
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">{children}</div>
    </div>
  )
}

interface HeroProps {
  /** Cards in today's plan, done or not. */
  total: number
  done: number
  remaining: number
  minutes: number
  reviewTo: string
  keepGoing?: { label: string; busy: boolean; onClick: () => void }
  emptyHint: string
  footer?: ReactNode
}

/**
 * The Revise hero: a progress ring for today, one line of text, and the main action.
 * Deliberately shows no categories or chapters, so the review doesn't give away the pattern.
 */
export function ReviseHero({ total, done, remaining, minutes, reviewTo, keepGoing, emptyHint, footer }: HeroProps) {
  const allDone = remaining === 0 && done > 0
  const nothing = remaining === 0 && done === 0
  return (
    <Card className="flex flex-col items-center gap-5 rounded-[22px] px-5 py-7 text-center md:flex-row md:items-center md:gap-8 md:px-8 md:text-left">
      <Ring done={done} total={total}>
        {allDone ? (
          <span className="flex h-12 w-12 items-center justify-center rounded-full bg-easy/15 text-easy">
            <IconCheck size={28} />
          </span>
        ) : done === 0 ? (
          <>
            <span className="text-[40px] leading-none font-bold tracking-tight tabular-nums">{remaining}</span>
            <span className="mt-1 text-xs text-muted">{nothing ? 'due' : 'due today'}</span>
          </>
        ) : (
          <>
            <span className="text-[34px] leading-none font-bold tracking-tight tabular-nums">
              {done}
              <span className="text-xl text-muted">/{total}</span>
            </span>
            <span className="mt-1 text-xs text-muted">done</span>
          </>
        )}
      </Ring>

      <div className="flex w-full min-w-0 flex-1 flex-col gap-4">
        <div className="flex flex-col gap-1">
          <span className="text-lg font-semibold">
            {allDone ? 'All done for today' : nothing ? 'Nothing due today' : done > 0 ? `${done} of ${total} done today` : `${remaining} card${remaining === 1 ? '' : 's'} to review`}
          </span>
          <span className="text-sm text-muted">
            {allDone
              ? `You reviewed ${done} card${done === 1 ? '' : 's'}. Nice work.`
              : nothing
                ? emptyHint
                : `About ${minutes} min${done > 0 ? ' left' : ''}`}
          </span>
        </div>
        {remaining > 0 ? (
          <Link to={reviewTo} className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
            {done > 0 ? 'Continue review' : 'Start review'} <IconArrow size={18} />
          </Link>
        ) : (
          keepGoing && (
            <button
              type="button"
              onClick={keepGoing.onClick}
              disabled={keepGoing.busy}
              className="flex h-12 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent hover:bg-surface-2"
            >
              {keepGoing.busy ? 'Finding cards…' : keepGoing.label}
            </button>
          )
        )}
        {footer}
      </div>
    </Card>
  )
}

/** Last seven days for this deck: a dot per day, filled if you reviewed, today ringed, plus the streak. */
export function WeekStrip({ deck }: { deck: string }) {
  const reviews = useReviews(deck)
  const settings = useSettings()
  const today = dayKey(Date.now(), settings.dayStartHour)
  const days = new Set((reviews ?? []).map((r) => r.day))
  const streak = streakFrom(days, today)
  const week = Array.from({ length: 7 }, (_, i) => addDays(today, i - 6))
  return (
    <div className="flex items-center justify-between gap-4 px-1">
      <div className="flex items-end gap-2.5" role="img" aria-label={`Reviewed on ${week.filter((d) => days.has(d)).length} of the last 7 days`}>
        {week.map((d) => {
          const on = days.has(d)
          const isToday = d === today
          const letter = new Date(`${d}T12:00:00`).toLocaleDateString('en-IN', { weekday: 'narrow' })
          return (
            <span key={d} className="flex flex-col items-center gap-1.5">
              <span
                className={`h-3.5 w-3.5 rounded-full ${on ? 'bg-accent' : 'bg-line-2'} ${isToday ? 'ring-2 ring-accent/50 ring-offset-2 ring-offset-bg' : ''}`}
              />
              <span className={`text-[10px] ${isToday ? 'font-semibold text-ink' : 'text-muted'}`}>{letter}</span>
            </span>
          )
        })}
      </div>
      <span className="text-right text-[13px] text-muted">
        <span className="font-semibold text-ink tabular-nums">{streak}</span>-day streak
      </span>
    </div>
  )
}
