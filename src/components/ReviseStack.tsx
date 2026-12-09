import { useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { useReviews, useSettings } from '../data/hooks'
import { daysAgoLabel, missedKnown, missedLink, missedThisWeek, missedTitle } from '../data/missed'
import { stackLayers } from '../data/revise'
import { lastSevenDays, streakFrom } from '../data/streak'
import { dayKey } from '../srs/day'
import { IconArrow, IconCheck } from './icons'
import { Button, Card, CardHeader, ListRow, RowGroup, SectionLabel, buttonClass } from './ui'

const plural = (n: number, one: string, many = `${one}s`) => `${n} ${n === 1 ? one : many}`

/** Peeking layers, nearest first: each one a little narrower, lower and fainter than the card above it. */
const LAYER = ['bottom-6 mx-3', 'bottom-3 mx-6 opacity-70', 'bottom-0 mx-9 opacity-40']

interface StackProps {
  /** Cards in today's plan, done or not. */
  total: number
  done: number
  remaining: number
  minutes: number
  reviewTo: string
  /** The next card's difficulty (DSA). Never its pattern or title. */
  badge?: ReactNode
  /** Size of tomorrow's stack, for the done and nothing-due states. */
  tomorrow?: number
  keepGoing?: { label: string; busy: boolean; onClick: () => void }
  emptyHint: string
  /** What the cards still waiting are, e.g. "1 new · 4 due" (see stackMix). Never which cards. */
  mix?: string
}

/**
 * The Revise hero: today's cards as a face-down stack. The layers under the top card are the cards
 * still waiting (at most three show). Tapping the top card starts or continues the review. It shows
 * how many and how long, and at most the next card's difficulty: never a pattern, title or chapter.
 */
export function ReviseStack({ total, done, remaining, minutes, reviewTo, badge, tomorrow, keepGoing, emptyHint, mix }: StackProps) {
  if (remaining === 0) {
    const allDone = done > 0
    return (
      <StackSlot
        icon={allDone ? <IconCheck size={26} strokeWidth={2.4} /> : undefined}
        title={allDone ? 'All done for today' : 'Nothing due today'}
        action={
          keepGoing && (
            <Button variant="secondary" onClick={keepGoing.onClick} disabled={keepGoing.busy}>
              {keepGoing.busy ? 'Finding cards…' : keepGoing.label}
            </Button>
          )
        }
      >
        {allDone ? `You reviewed ${plural(done, 'card')}.` : emptyHint}
        {tomorrow !== undefined && (
          <>
            {' '}
            {tomorrow > 0 ? `Next stack: ${plural(tomorrow, 'card')} tomorrow.` : 'Nothing is due tomorrow yet.'}
          </>
        )}
      </StackSlot>
    )
  }
  const started = done > 0
  const count = started ? `${remaining} left` : `${plural(total, 'card')} today`
  const action = started ? 'Continue review' : 'Start review'
  const layers = stackLayers(remaining)
  return (
    // pb-9 is always reserved for the layers, so the page doesn't change height as the stack shrinks.
    <div className="relative flex min-h-72 flex-1 flex-col pb-9">
      {LAYER.slice(0, layers)
        .reverse()
        .map((cls) => (
          <div key={cls} aria-hidden className={`absolute inset-x-0 top-0 rounded-card border border-border-strong bg-surface ${cls}`} />
        ))}
      <Link
        to={reviewTo}
        aria-label={`${action}: ${count}, about ${minutes} min`}
        className="group relative flex flex-1 flex-col gap-4 rounded-card border border-border-strong bg-surface p-4 transition-colors hover:border-accent md:p-5"
      >
        {/* The card's back: the face stays hidden until the review turns it over. */}
        {/* The count is the card's face: how many, never which. */}
        <div aria-hidden className="card-back relative flex flex-1 flex-col items-center justify-center gap-2 rounded-control border border-border-strong px-4 py-6 text-center">
          {badge && <div className="absolute top-3 right-3">{badge}</div>}
          <span className="text-hero text-text tabular-nums">{remaining}</span>
          <span className="text-body text-text-2">{started ? `left of ${total}` : remaining === 1 ? 'card today' : 'cards today'}</span>
        </div>
        <div className="flex items-center justify-between gap-3">
          <div className="flex min-w-0 flex-col">
            <p className="text-heading text-text">About {minutes} min{started ? ' left' : ''}</p>
            {mix && <p className="text-small text-text-muted">{mix}</p>}
          </div>
          <span className={buttonClass({ size: 'md', className: 'group-hover:brightness-110' })}>
            {started ? 'Continue' : 'Start'} <IconArrow size={18} />
          </span>
        </div>
      </Link>
    </div>
  )
}

/**
 * Where the stack sits when there is none: a dashed outline the size of the stack, with what is
 * going on and at most two actions. All done, nothing due, and the first-run prompt.
 */
export function StackSlot({ icon, title, children, action, secondary }: { icon?: ReactNode; title: ReactNode; children?: ReactNode; action?: ReactNode; secondary?: ReactNode }) {
  return (
    <div className="mb-9 flex min-h-72 flex-1 flex-col items-center justify-center gap-3 rounded-card border border-dashed border-border-strong px-6 py-10 text-center">
      {icon && <span className="flex h-12 w-12 items-center justify-center rounded-full bg-success-soft text-success">{icon}</span>}
      <h2 className="text-heading text-text">{title}</h2>
      {children && <p className="max-w-sm text-body text-text-2">{children}</p>}
      {(action || secondary) && (
        <div className="mt-2 flex w-full max-w-xs flex-col gap-2">
          {action}
          {secondary}
        </div>
      )}
    </div>
  )
}

/** The rolling last seven days for this deck, today on the right, with the streak. */
export function WeekStrip({ deck }: { deck: string }) {
  const reviews = useReviews(deck)
  const settings = useSettings()
  const today = dayKey(Date.now(), settings.dayStartHour)
  const reviewed = new Set((reviews ?? []).map((r) => r.day))
  const streak = streakFrom(reviewed, today)
  const days = lastSevenDays(reviewed, today)
  return (
    <Card className="flex flex-col gap-3">
      <CardHeader
        title="Last 7 days"
        right={
          <>
            <span className="font-semibold text-text tabular-nums">{streak}</span>-day streak
          </>
        }
      />
      <ol className="grid grid-cols-7 gap-1">
        {days.map((d) => (
          <li
            key={d.day}
            aria-label={`${d.weekday} ${d.date}${d.today ? ', today' : ''}: ${d.done ? 'reviewed' : 'not reviewed'}`}
            className={`flex flex-col items-center gap-1 rounded-control py-2 ${d.today ? 'bg-surface-2' : ''}`}
          >
            <span className={`text-micro ${d.today ? 'text-text' : 'text-text-muted'}`}>{d.weekday}</span>
            <span className={`text-body tabular-nums ${d.today ? 'font-bold text-text' : 'text-text-2'}`}>{d.date}</span>
            <span className={`h-2 w-2 rounded-full ${d.done ? 'bg-accent' : 'border border-border-strong'}`} />
          </li>
        ))}
      </ol>
    </Card>
  )
}

const MISSED_SHOWN = 5

/** Cards rated Again in the last 7 days, newest first, each opening its problem (or chapter). */
export function MissedThisWeek({ deck, sd }: { deck: string; sd: boolean }) {
  const reviews = useReviews(deck)
  const settings = useSettings()
  const [all, setAll] = useState(false)
  const today = dayKey(Date.now(), settings.dayStartHour)
  const missed = missedThisWeek(reviews ?? [], today).filter((m) => missedKnown(m.slug, sd))
  if (!missed.length)
    return (
      <section className="flex flex-col gap-2">
        <SectionLabel className="px-4">Missed this week</SectionLabel>
        <p className="px-4 text-small text-text-muted">No misses this week.</p>
      </section>
    )
  const shown = all ? missed : missed.slice(0, MISSED_SHOWN)
  return (
    <RowGroup label="Missed this week" footer="Rated Again in the last 7 days.">
      {shown.map((m) => (
        <ListRow key={m.slug} to={missedLink(m.slug, sd)} title={missedTitle(m.slug, sd)} trailing={daysAgoLabel(m.day, today)} />
      ))}
      {missed.length > MISSED_SHOWN && (
        <ListRow tone="accent" onClick={() => setAll(!all)} title={all ? 'Show fewer' : `Show all ${missed.length}`} />
      )}
    </RowGroup>
  )
}

/**
 * The Revise page body below the header. Phone: the stack fills the free height, then the goal line,
 * the week and the misses. Laptop (lg): the stack on the left, the week and the misses beside it.
 */
export function ReviseLayout({ stack, goal, deck, sd }: { stack: ReactNode; goal?: ReactNode; deck: string; sd: boolean }) {
  return (
    <div className="flex flex-1 flex-col gap-6 lg:grid lg:grid-cols-5 lg:gap-8">
      <div className="flex flex-1 flex-col gap-2 lg:col-span-3">
        {stack}
        {goal}
      </div>
      <div className="flex flex-col gap-6 lg:col-span-2">
        <WeekStrip deck={deck} />
        <MissedThisWeek deck={deck} sd={sd} />
      </div>
    </div>
  )
}
