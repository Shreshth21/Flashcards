/*
 * DEV ONLY. Three directions for the DSA Revise screen, built only from design tokens and
 * components/ui. Static sample data; nothing here reads or writes the database.
 * Open /dev/revise in `npm run dev` (the route and this chunk do not exist in production builds).
 *   /dev/revise?d=A&s=mid      d = A | B | C, s = before | mid | done
 */
import { useState, type ReactNode } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { IconArrow, IconCheck } from '../components/icons'
import { Badge, Button, ButtonLink, Card, ListRow, Page, PageHeader, ProgressRing, RowGroup, Segmented, SectionLabel } from '../components/ui'
import type { Difficulty } from '../content/types'

type State = 'before' | 'mid' | 'done'
type Direction = 'A' | 'B' | 'C'

/* ---------- sample data ---------- */

const TOTAL = 5
const DONE: Record<State, number> = { before: 0, mid: 2, done: 5 }
/** Cards reviewed on each of the six days before today, oldest first. */
const PAST = [4, 0, 6, 5, 0, 5]
const TODAY_MIX: Difficulty[] = ['Medium', 'Easy', 'Hard', 'Medium', 'Medium']
const MISSES: { title: string; d: Difficulty; when: string; slug: string }[] = [
  { title: 'Trapping Rain Water', d: 'Hard', when: 'Mon', slug: 'trapping-rain-water' },
  { title: 'Koko Eating Bananas', d: 'Medium', when: 'Sun', slug: 'koko-eating-bananas' },
  { title: 'Course Schedule II', d: 'Medium', when: 'Fri', slug: 'course-schedule-ii' },
]
const COMING = [6, 4, 8]

interface Day {
  key: string
  short: string
  date: number
  count: number
  today: boolean
}

function lastSevenDays(doneToday: number): Day[] {
  const now = new Date()
  return Array.from({ length: 7 }, (_, i) => {
    const d = new Date(now)
    d.setDate(now.getDate() - (6 - i))
    return {
      key: d.toISOString().slice(0, 10),
      short: d.toLocaleDateString('en-GB', { weekday: 'short' }).slice(0, 2),
      date: d.getDate(),
      count: i === 6 ? doneToday : PAST[i],
      today: i === 6,
    }
  })
}

function streakOf(days: Day[]) {
  let n = 0
  for (let i = days.length - 1; i >= 0; i--) {
    if (days[i].count > 0) n++
    else if (!days[i].today) break
  }
  return n
}

const dayAfter = (n: number) => {
  const d = new Date()
  d.setDate(d.getDate() + n)
  return n === 1 ? 'Tomorrow' : d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' })
}

/* ---------- shared pieces ---------- */

function Header() {
  const [deck, setDeck] = useState<'dsa' | 'sd'>('dsa')
  const date = new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' })
  return (
    <PageHeader
      title="Revise"
      subtitle={date}
      aside={
        <Segmented
          size="sm"
          label="Deck"
          value={deck}
          onChange={setDeck}
          options={[
            { value: 'dsa', label: 'DSA' },
            { value: 'sd', label: 'System Design' },
          ]}
        />
      }
    />
  )
}

function MainAction({ state, label }: { state: State; label?: string }) {
  if (state === 'done')
    return (
      <Button variant="secondary" size="md" block>
        Keep going: 5 more
      </Button>
    )
  return (
    <ButtonLink to="/review" size="lg" block>
      {label ?? (state === 'mid' ? 'Continue review' : 'Start review')} <IconArrow size={18} />
    </ButtonLink>
  )
}

/** Week as seven date cells: two-letter weekday over the date, a dot if you reviewed, today rightmost and raised. */
function WeekCells({ days }: { days: Day[] }) {
  return (
    <ol className="grid grid-cols-7 gap-1" aria-label="Last 7 days">
      {days.map((d) => (
        <li
          key={d.key}
          className={`flex flex-col items-center gap-1 rounded-control py-2 ${d.today ? 'bg-surface-2' : ''}`}
          aria-label={`${d.short} ${d.date}: ${d.count ? `${d.count} reviewed` : 'no reviews'}${d.today ? ', today' : ''}`}
        >
          <span className={`text-micro ${d.today ? 'text-text' : 'text-text-muted'}`}>{d.today ? 'Today' : d.short}</span>
          <span className={`text-body tabular-nums ${d.today ? 'font-bold text-text' : 'text-text-2'}`}>{d.date}</span>
          <span className={`h-1.5 w-1.5 rounded-full ${d.count > 0 ? (d.today ? 'bg-accent' : 'bg-text-muted') : 'bg-transparent'}`} />
        </li>
      ))}
    </ol>
  )
}

/* ---------- A: Ring stage ---------- */

function DirectionA({ state }: { state: State }) {
  const done = DONE[state]
  const days = lastSevenDays(done)
  const left = TOTAL - done
  return (
    <Page width="medium" className="min-h-tab-page">
      <Header />
      <section className="flex flex-1 flex-col items-center justify-center gap-6 py-4 md:flex-row md:gap-12">
        <ProgressRing done={done} total={TOTAL} size={216} stroke={14} segments>
          {state === 'done' ? (
            <span className="flex flex-col items-center gap-2 text-success">
              <IconCheck size={44} strokeWidth={2.4} />
              <span className="text-small text-text-muted">all {TOTAL} reviewed</span>
            </span>
          ) : (
            <>
              <span className="text-numeral text-text tabular-nums">
                {state === 'before' ? TOTAL : done}
                {state === 'mid' && <span className="text-title text-text-muted">/{TOTAL}</span>}
              </span>
              <span className="mt-1 text-small text-text-muted">{state === 'before' ? 'cards due' : 'cards done'}</span>
            </>
          )}
        </ProgressRing>
        <div className="flex w-full max-w-sm flex-col items-center gap-4 md:items-start">
          <p className="text-center text-body text-text-2 md:text-left">
            {state === 'done' ? 'Done for today. Tomorrow has 6 due.' : state === 'mid' ? `About ${left * 3} min to finish` : `About ${TOTAL * 3} min, one card at a time`}
          </p>
          <MainAction state={state} />
        </div>
      </section>
      <Card className="flex flex-col gap-3">
        <div className="flex items-baseline justify-between">
          <SectionLabel>Last 7 days</SectionLabel>
          <span className="text-small text-text-muted">
            <span className="font-semibold text-text tabular-nums">{streakOf(days)}</span>-day streak
          </span>
        </div>
        <WeekCells days={days} />
      </Card>
    </Page>
  )
}

/* ---------- B: The stack ---------- */

function CardStack({ state }: { state: State }) {
  const done = DONE[state]
  const left = TOTAL - done
  const layers = Math.min(3, Math.max(0, left - 1))
  if (state === 'done')
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-3 rounded-card border border-dashed border-border-strong px-6 py-10 text-center">
        <span className="flex h-12 w-12 items-center justify-center rounded-full bg-success-soft text-success">
          <IconCheck size={26} strokeWidth={2.4} />
        </span>
        <p className="text-heading text-text">Stack cleared</p>
        <p className="text-small text-text-muted">Next stack: 6 cards tomorrow</p>
      </div>
    )
  return (
    <div className="relative flex flex-1 flex-col pb-6">
      {/* the cards still waiting, peeking out under the top one */}
      {Array.from({ length: layers }, (_, i) => (
        <div
          key={i}
          aria-hidden
          className={`absolute inset-x-0 top-0 rounded-card border border-border bg-surface ${['bottom-0 mx-6 opacity-40', 'bottom-2 mx-4 opacity-60', 'bottom-4 mx-2 opacity-80'][3 - layers + i]}`}
        />
      ))}
      <Link
        to="/review"
        className="relative flex min-h-48 flex-1 flex-col justify-between gap-6 rounded-card border border-border-strong bg-surface-2 p-5 transition-colors hover:border-accent"
      >
        <div className="flex items-center justify-between">
          <span className="text-small text-text-muted">{state === 'before' ? 'First card' : `Card ${done + 1}`}</span>
          <Badge difficulty={TODAY_MIX[done]} />
        </div>
        <p className="text-title text-text">Which pattern solves it?</p>
        <div className="flex items-center justify-between">
          <span className="text-small text-text-muted">About {left * 3} min for the rest</span>
          <span className="flex h-11 w-11 items-center justify-center rounded-full bg-accent text-on-accent">
            <IconArrow size={20} />
          </span>
        </div>
      </Link>
    </div>
  )
}

function DirectionB({ state }: { state: State }) {
  const done = DONE[state]
  const days = lastSevenDays(done)
  return (
    <Page width="medium" className="min-h-tab-page">
      <Header />
      <div className="flex items-baseline justify-between gap-3 pt-2">
        <h2 className="text-heading text-text">{state === 'done' ? 'Today' : state === 'mid' ? `${done} of ${TOTAL} done` : `${TOTAL} cards today`}</h2>
        <div className="flex gap-1" aria-hidden>
          {Array.from({ length: TOTAL }, (_, i) => (
            <span key={i} className={`h-1.5 w-5 rounded-full ${i < done ? (state === 'done' ? 'bg-success' : 'bg-accent') : 'bg-border-strong'}`} />
          ))}
        </div>
      </div>
      <CardStack state={state} />
      <div className="flex flex-col gap-6">
        <RowGroup label="Missed this week" footer="Rated Again in the last 7 days. They come back sooner on their own.">
          {MISSES.map((m) => (
            <ListRow key={m.slug} to={`/p/${m.slug}`} title={m.title} trailing={<><Badge difficulty={m.d} />{m.when}</>} />
          ))}
        </RowGroup>
        <div className="flex items-center justify-between gap-4 px-1">
          <ol className="flex gap-3" aria-label="Last 7 days">
            {days.map((d) => (
              <li key={d.key} className="flex flex-col items-center gap-1.5">
                <span className={`h-3 w-3 rounded-full ${d.count > 0 ? 'bg-accent' : 'bg-border-strong'} ${d.today ? 'outline-2 outline-offset-2 outline-accent' : ''}`} />
                <span className={`text-micro ${d.today ? 'text-text' : 'text-text-muted'}`}>{d.short}</span>
              </li>
            ))}
          </ol>
          <span className="text-small text-text-muted">
            <span className="font-semibold text-text tabular-nums">{streakOf(days)}</span>-day streak
          </span>
        </div>
      </div>
    </Page>
  )
}

/* ---------- C: Week ledger ---------- */

function Ledger({ days, state }: { days: Day[]; state: State }) {
  const max = Math.max(TOTAL, ...days.map((d) => d.count))
  return (
    <ol className="grid min-h-48 flex-1 grid-cols-7 gap-2" aria-label="Cards reviewed, last 7 days">
      {days.map((d) => {
        const h = `${((d.today ? TOTAL : d.count) / max) * 100}%`
        return (
          <li key={d.key} className="flex flex-col items-center gap-2">
            <span className="text-micro text-text-muted tabular-nums">{d.today || !d.count ? '' : d.count}</span>
            <span className="flex w-full flex-1 flex-col justify-end">
              {d.today ? (
                // Today: one block per card, filled as they are done, so the column is today's progress.
                <span className="flex w-full flex-col-reverse gap-1" style={{ height: h }}>
                  {Array.from({ length: TOTAL }, (_, i) => (
                    <span
                      key={i}
                      className={`flex-1 rounded-inner ${i < DONE[state] ? (state === 'done' ? 'bg-success' : 'bg-accent') : 'border-2 border-dashed border-border-strong'}`}
                    />
                  ))}
                </span>
              ) : d.count ? (
                <span className="w-full rounded-inner bg-heat-3" style={{ height: h }} />
              ) : (
                <span className="h-1 w-full rounded-full bg-border" />
              )}
            </span>
            <span className="flex flex-col items-center">
              <span className={`text-micro ${d.today ? 'text-accent' : 'text-text-muted'}`}>{d.today ? 'Today' : d.short}</span>
              <span className={`text-small tabular-nums ${d.today ? 'font-semibold text-text' : 'text-text-muted'}`}>{d.date}</span>
            </span>
          </li>
        )
      })}
    </ol>
  )
}

function DirectionC({ state }: { state: State }) {
  const done = DONE[state]
  const days = lastSevenDays(done)
  return (
    <Page width="medium" className="min-h-tab-page">
      <Header />
      <Card className="flex flex-1 flex-col gap-5">
        <div className="flex items-start justify-between gap-3">
          <div className="flex flex-col gap-1">
            <h2 className="text-title text-text">{state === 'done' ? 'All done today' : state === 'mid' ? `${done} of ${TOTAL} done` : `${TOTAL} cards due`}</h2>
            <p className="flex gap-3 text-small text-text-muted">
              {state !== 'done' && <span>About {(TOTAL - done) * 3} min</span>}
              <span>
                <span className="font-semibold text-text tabular-nums">{streakOf(days)}</span>-day streak
              </span>
            </p>
          </div>
        </div>
        <Ledger days={days} state={state} />
        <MainAction state={state} />
      </Card>
      <RowGroup label="Coming up">
        {COMING.map((n, i) => (
          <ListRow key={i} compact title={dayAfter(i + 1)} trailing={`${n} cards`} />
        ))}
      </RowGroup>
    </Page>
  )
}

/* ---------- page ---------- */

const DIRECTIONS: Record<Direction, { name: string; why: string; View: (p: { state: State }) => ReactNode }> = {
  A: { name: 'Ring stage', why: 'One segmented ring, one count, centred in the free space.', View: DirectionA },
  B: { name: 'The stack', why: 'Today as a physical stack of cards; misses from the week below.', View: DirectionB },
  C: { name: 'Week ledger', why: 'The week is the hero; today is a column you fill card by card.', View: DirectionC },
}

export default function ReviseMockups() {
  const [params] = useSearchParams()
  const d = params.get('d') as Direction | null
  const s = (params.get('s') as State | null) ?? 'mid'
  if (d && DIRECTIONS[d]) {
    const { View } = DIRECTIONS[d]
    return <View state={s} />
  }
  return (
    <Page width="medium">
      <PageHeader title="Revise mockups" subtitle="Dev only. Static data, not wired to the app." />
      {(Object.keys(DIRECTIONS) as Direction[]).map((k) => (
        <RowGroup key={k} label={`${k}: ${DIRECTIONS[k].name}`} footer={DIRECTIONS[k].why}>
          {(['before', 'mid', 'done'] as State[]).map((st) => (
            <ListRow key={st} to={`/dev/revise?d=${k}&s=${st}`} title={st === 'before' ? 'Before starting' : st === 'mid' ? 'Mid-way' : 'All done'} />
          ))}
        </RowGroup>
      ))}
    </Page>
  )
}
