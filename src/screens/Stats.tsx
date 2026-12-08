import { useCachedLiveQuery } from '../data/cache'
import { Link } from 'react-router-dom'
import { patternName } from '../content/patterns'
import { db } from '../data/db'
import { summariseDrill } from '../data/drill'
import { DRILL_DECK, ESTIMATE_DECK, practiceDeck } from '../data/practice'
import { summariseEstimates } from '../data/estimates'
import { Card, Page, ProgressBar } from '../components/ui'
import { DeckHeader } from '../components/DeckSwitcher'
import { GoalCard } from '../components/GoalCard'
import { ForecastCard } from '../components/Forecast'
import { categories, problemBySlug, problems } from '../content'
import { SD_DECK, allChapters, blocks, chapters, sdCardBySlug } from '../content/sd'
import { useDeck } from '../data/deck'
import { useCards, useReviews, useSettings } from '../data/hooks'
import type { ReviewLog } from '../data/types'
import { addDays, dayKey } from '../srs/day'

function sdTitle(slug: string) {
  const it = sdCardBySlug.get(slug)
  return it ? it.q : slug
}

const recalled = (r: ReviewLog) => r.rating === 'good' || r.rating === 'easy'
const SHADES = ['bg-surface-2', 'bg-[#2B3A6B]', 'bg-[#4E66C2]', 'bg-accent']

export default function Stats() {
  const deck = useDeck()
  const sd = deck === SD_DECK
  const reviews = useReviews(deck)
  const settings = useSettings()
  const today = dayKey(Date.now(), settings.dayStartHour)

  if (!reviews) return <Page><p className="text-muted">Loading…</p></Page>

  const byDay = new Map<string, ReviewLog[]>()
  for (const r of reviews) byDay.set(r.day, [...(byDay.get(r.day) ?? []), r])

  // Streak: consecutive days with a review, ending today (or yesterday if today isn't done yet).
  let streak = 0
  let d = byDay.has(today) ? today : addDays(today, -1)
  while (byDay.has(d)) {
    streak++
    d = addDays(d, -1)
  }

  const since30 = addDays(today, -29)
  const last30 = reviews.filter((r) => r.day >= since30)
  const recall30 = last30.length ? Math.round((last30.filter(recalled).length / last30.length) * 100) : null

  // Calendar: 16 weeks, columns are weeks (Mon-first), rows are weekdays.
  const weeks = 16
  const todayDate = new Date(`${today}T12:00:00`)
  const dow = (todayDate.getDay() + 6) % 7 // 0 = Monday
  const start = addDays(today, -(weeks - 1) * 7 - dow)
  const cells = Array.from({ length: weeks * 7 }, (_, i) => {
    const day = addDays(start, i)
    const n = byDay.get(day)?.length ?? 0
    const future = day > today
    const shade = future ? 'opacity-0' : SHADES[n === 0 ? 0 : n < 3 ? 1 : n < 6 ? 2 : 3]
    return { day, n, shade }
  })

  const last14 = Array.from({ length: 14 }, (_, i) => addDays(today, i - 13))
  const bars = last14.map((day) => {
    const rs = byDay.get(day) ?? []
    return { day, got: rs.filter(recalled).length, miss: rs.filter((r) => !recalled(r)).length }
  })
  const maxBar = Math.max(5, ...bars.map((b) => b.got + b.miss))

  // Weakest groups: categories for DSA, chapters for System Design.
  const groups = sd
    ? allChapters.map((c) => ({ id: c.slug, name: c.title, has: (slug: string) => sdCardBySlug.get(slug)?.chapter.slug === c.slug }))
    : categories.map((c) => ({ id: c.id, name: c.name, has: (slug: string) => problemBySlug.get(slug)?.category === c.id }))
  const catStats = groups
    .map((c) => {
      const rs = reviews.filter((r) => c.has(r.slug))
      return { c, n: rs.length, rate: rs.length ? rs.filter(recalled).length / rs.length : 1 }
    })
    .filter((x) => x.n >= 3)
    .sort((a, b) => a.rate - b.rate)
    .slice(0, 4)

  const weekAgo = addDays(today, -6)
  const missCounts = new Map<string, number>()
  for (const r of reviews) if (r.day >= weekAgo && !recalled(r)) missCounts.set(r.slug, (missCounts.get(r.slug) ?? 0) + 1)
  const missed = [...missCounts].sort((a, b) => b[1] - a[1])

  const fmt = (day: string) => new Date(`${day}T12:00:00`).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })

  return (
    <Page>
      <DeckHeader title="Stats" />

      <StatLine
        className="rounded-2xl border border-line bg-surface px-4 py-3"
        items={[
          [String(streak), 'day streak'],
          [recall30 === null ? '–' : `${recall30}%`, 'recall (30 days)', 'text-easy'],
          [String(reviews.length), 'reviews'],
        ]}
      />

      {reviews.length === 0 && (
        <p className="m-0 text-sm text-muted">Your stats fill in as you review. Finish a session and come back.</p>
      )}

      <ProgressCard sd={sd} />

      <div className="grid gap-4 md:grid-cols-2 md:items-start md:gap-6">
        <ForecastCard deck={deck} />
        <GoalOrHint deck={deck} />
      </div>

      <div className="grid gap-4 md:grid-cols-2 md:items-start md:gap-6">
      <Card className="flex flex-col gap-2.5">
        <div className="flex items-baseline justify-between">
          <h2 className="m-0 text-[15px] font-semibold">Days you showed up</h2>
          <span className="text-xs text-muted">last {weeks} weeks</span>
        </div>
        <div className="grid grid-flow-col grid-rows-7 gap-1" style={{ gridTemplateColumns: `repeat(${weeks}, minmax(0, 1fr))` }}>
          {cells.map((c) => (
            <span key={c.day} title={`${fmt(c.day)}: ${c.n}`} className={`aspect-square rounded-[3px] ${c.shade}`} />
          ))}
        </div>
        <div className="flex items-center justify-end gap-1 text-[11px] text-muted">
          Less {SHADES.map((s) => <span key={s} className={`h-2.5 w-2.5 rounded-sm ${s}`} />)} More
        </div>
      </Card>

      <Card className="flex flex-col gap-2.5">
        <div className="flex items-baseline justify-between">
          <h2 className="m-0 text-[15px] font-semibold">Reviews per day</h2>
          <div className="flex gap-2.5 text-[11px] text-muted">
            <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-sm bg-easy" />Recalled</span>
            <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-sm bg-hard" />Missed</span>
          </div>
        </div>
        <div className="flex h-[110px] items-end gap-[5px]" role="img" aria-label="Reviews per day for the last 14 days">
          {bars.map((b) => (
            <div key={b.day} className="flex h-full flex-1 flex-col justify-end gap-[2px]">
              {b.miss > 0 && <div className="rounded-t-[3px] bg-hard" style={{ height: `${(b.miss / maxBar) * 100}%` }} />}
              {b.got > 0 && <div className={`bg-easy ${b.miss ? '' : 'rounded-t-[3px]'}`} style={{ height: `${(b.got / maxBar) * 100}%` }} />}
              {b.got + b.miss === 0 && <div className="h-[2px] bg-line" />}
            </div>
          ))}
        </div>
        <div className="flex justify-between text-[11px] text-muted">
          <span>{fmt(last14[0])}</span>
          <span>Today</span>
        </div>
      </Card>

      {catStats.length > 0 && (
        <Card className="flex flex-col gap-2.5">
          <h2 className="m-0 text-[15px] font-semibold">{sd ? 'Weakest chapters' : 'Weakest categories'}</h2>
          {catStats.map(({ c, rate }) => (
            <div key={c.id} className="flex items-center gap-2.5 text-sm">
              <span className="flex-1 text-ink-2">{c.name}</span>
              <ProgressBar value={rate} color={rate < 0.65 ? 'bg-hard' : rate < 0.8 ? 'bg-medium' : 'bg-easy'} className="h-1.5 w-[100px]" />
              <span className="w-9 text-right font-mono text-xs text-muted">{Math.round(rate * 100)}%</span>
            </div>
          ))}
        </Card>
      )}

      {missed.length > 0 && (
        <Card className="flex flex-col gap-1">
          <div className="flex items-baseline justify-between">
            <h2 className="m-0 text-[15px] font-semibold">Couldn't recall this week</h2>
            <span className="text-xs text-muted">{missed.length}</span>
          </div>
          {missed.map(([slug, n]) => (
            <Link
              key={slug}
              to={sd ? `/sd/${sdCardBySlug.get(slug)?.chapter.slug}?tab=cards` : `/p/${slug}?tab=algorithm`}
              className="-mx-2 flex min-h-10 items-center justify-between gap-2 rounded-lg px-2 text-sm text-ink hover:bg-surface-2"
            >
              <span className="min-w-0">{sd ? sdTitle(slug) : problemBySlug.get(slug)?.title}</span>
              <span className="flex-none text-xs text-muted">missed {n}×</span>
            </Link>
          ))}
          <Link
            to={`${sd ? '/review/sd' : '/review'}?slugs=${missed.map(([s]) => s).join(',')}`}
            className="mt-1 flex h-11 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent"
          >
            Drill these {missed.length} now
          </Link>
        </Card>
      )}
      <PracticeStats deck={deck} sd={sd} since30={since30} />
      </div>
    </Page>
  )
}

/** Pattern drill history (DSA) and extra-practice counts (both decks). Kept apart from recall and streaks. */
function PracticeStats({ deck, sd, since30 }: { deck: string; sd: boolean; since30: string }) {
  const practice = useCachedLiveQuery(`stats:practice:${deck}`, () => db.reviews.where('deck').equals(practiceDeck(deck)).toArray(), [deck])
  const drill = useCachedLiveQuery(`stats:drill:${sd}`, async (): Promise<ReviewLog[]> => (sd ? [] : db.reviews.where('deck').equals(DRILL_DECK).toArray()), [sd])
  const estimates = useCachedLiveQuery(`stats:estimate:${sd}`, async (): Promise<ReviewLog[]> => (sd ? db.reviews.where('deck').equals(ESTIMATE_DECK).toArray() : []), [sd])
  if (!practice || !drill || !estimates) return null
  const est = summariseEstimates(estimates)
  const estRecent = est.sessions.slice(-10)
  const p30 = practice.filter((r) => r.day >= since30)
  const s = summariseDrill(drill)
  const recent = s.sessions.slice(-10)
  return (
    <>
      {!sd && s.answers > 0 && (
        <Card className="flex flex-col gap-3">
          <div className="flex items-baseline justify-between gap-2">
            <h2 className="m-0 text-[15px] font-semibold">Pattern drill</h2>
            <Link to="/practice/patterns" className="text-xs font-semibold text-accent">
              Drill now
            </Link>
          </div>
          <StatLine
            items={[
              [`${Math.round((s.correct / s.answers) * 100)}%`, 'accuracy'],
              [`${(s.avgMs / 1000).toFixed(1)}s`, 'avg'],
              [String(s.sessions.length), s.sessions.length === 1 ? 'drill' : 'drills'],
            ]}
          />
          {s.titleShown > 0 && (
            <p className="m-0 text-xs text-muted">
              {s.titleShown} answer{s.titleShown === 1 ? '' : 's'} given with the title shown {s.titleShown === 1 ? 'is' : 'are'} not counted.
            </p>
          )}
          <div className="flex flex-col gap-1.5">
            <span className="text-[11px] text-muted">Recent drills</span>
            <div className="flex h-7 max-w-[220px] items-end gap-[3px]" role="img" aria-label="Accuracy of recent drills">
              {recent.map((x) => {
                const rate = x.correct / x.total
                return (
                  <div key={x.id} title={`${x.correct}/${x.total}`} className="flex h-full max-w-4 flex-1 flex-col justify-end overflow-hidden rounded-[3px] bg-line">
                    <div className={`rounded-t-[3px] ${rate >= 0.8 ? 'bg-easy' : rate >= 0.5 ? 'bg-medium' : 'bg-hard'}`} style={{ height: `${Math.max(4, rate * 100)}%` }} />
                  </div>
                )
              })}
            </div>
          </div>
          {s.missed.length > 0 && (
            <div className="flex flex-col gap-1">
              <span className="text-[11px] font-semibold tracking-[0.06em] text-muted uppercase">Most missed</span>
              {s.missed.slice(0, 3).map((m) => (
                <Link key={m.id} to={`/pattern/${m.id}`} className="-mx-2 flex min-h-8 items-center justify-between gap-2 rounded-lg px-2 text-[13px] text-ink-2 hover:bg-surface-2">
                  <span className="min-w-0 leading-snug">{patternName(m.id)}</span>
                  <span className="flex-none font-mono text-xs text-hard">
                    {m.misses}/{m.attempts} missed
                  </span>
                </Link>
              ))}
            </div>
          )}
          {s.slowest.length > 1 && (
            <div className="flex flex-col gap-1">
              <span className="text-[11px] font-semibold tracking-[0.06em] text-muted uppercase">Slowest to spot</span>
              {s.slowest.slice(0, 3).map((m) => (
                <Link key={m.id} to={`/pattern/${m.id}`} className="-mx-2 flex min-h-8 items-center justify-between gap-2 rounded-lg px-2 text-[13px] text-ink-2 hover:bg-surface-2">
                  <span className="min-w-0 leading-snug">{patternName(m.id)}</span>
                  <span className="flex-none font-mono text-xs text-muted">{(m.avgMs / 1000).toFixed(1)}s</span>
                </Link>
              ))}
            </div>
          )}
        </Card>
      )}
      {sd && est.answers > 0 && (
        <Card className="flex flex-col gap-3">
          <div className="flex items-baseline justify-between gap-2">
            <h2 className="m-0 text-[15px] font-semibold">Estimation drill</h2>
            <Link to="/practice/estimation" className="text-xs font-semibold text-accent">
              Drill now
            </Link>
          </div>
          <StatLine
            items={[
              [`${Math.round((est.green / est.answers) * 100)}%`, 'within 2×', 'text-easy'],
              [`${Math.round(((est.green + est.amber) / est.answers) * 100)}%`, 'within 10×'],
              [String(est.sessions.length), est.sessions.length === 1 ? 'drill' : 'drills'],
            ]}
          />
          <div className="flex flex-col gap-1.5">
            <span className="text-[11px] text-muted">Recent drills (within 2×)</span>
            <div className="flex h-7 max-w-[220px] items-end gap-[3px]" role="img" aria-label="Share of answers within 2× in recent drills">
              {estRecent.map((x) => {
                const rate = x.green / x.total
                return (
                  <div key={x.id} title={`${x.green}/${x.total}`} className="flex h-full max-w-4 flex-1 flex-col justify-end overflow-hidden rounded-[3px] bg-line">
                    <div className={`rounded-t-[3px] ${rate >= 0.8 ? 'bg-easy' : rate >= 0.5 ? 'bg-medium' : 'bg-hard'}`} style={{ height: `${Math.max(4, rate * 100)}%` }} />
                  </div>
                )
              })}
            </div>
          </div>
          <div className="flex flex-col gap-1">
            <span className="text-[11px] font-semibold tracking-[0.06em] text-muted uppercase">Weakest question types</span>
            {est.types.slice(0, 4).map((t) => (
              <div key={t.id} className="flex min-h-8 items-center justify-between gap-3 text-[13px]">
                <span className="min-w-0 leading-snug text-ink-2">{t.title}</span>
                <span className="flex-none font-mono text-xs text-muted">
                  {t.green}/{t.answers} within 2×
                </span>
              </div>
            ))}
          </div>
        </Card>
      )}
      {practice.length > 0 && (
        <Card className="flex flex-col gap-1.5">
          <h2 className="m-0 text-[15px] font-semibold">Extra practice</h2>
          <p className="m-0 text-sm text-ink-2">
            {p30.length} card{p30.length === 1 ? '' : 's'} in Weak spots, Random or Interview in the last 30 days
            {p30.length > 0 && <> ({Math.round((p30.filter(recalled).length / p30.length) * 100)}% recalled)</>}. These don't count towards
            your streak or recall above.
          </p>
        </Card>
      )}
    </>
  )
}

/** The goal card, or a short pointer to Settings when no goal date is set. */
function GoalOrHint({ deck }: { deck: string }) {
  const settings = useSettings()
  const goal = deck === SD_DECK ? settings.sdGoalDate : settings.goalDate
  if (goal) return <GoalCard deck={deck} />
  return (
    <Card className="flex flex-col gap-1.5">
      <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Goal</span>
      <p className="m-0 text-sm leading-relaxed text-ink-2">
        Set a target date in{' '}
        <Link to="/settings" className="font-semibold text-accent">
          Settings
        </Link>{' '}
        to see whether your daily limits get you there in time.
      </p>
    </Card>
  )
}

/** One quiet row of numbers: "12 day streak · 84% recall · 230 reviews". */
function StatLine({ items, className = '' }: { items: [string, string, string?][]; className?: string }) {
  return (
    <div className={`flex flex-wrap items-baseline gap-x-4 gap-y-1 ${className}`}>
      {items.map(([v, k, cls]) => (
        <span key={k} className="flex items-baseline gap-1.5">
          <span className={`text-[15px] font-semibold tabular-nums ${cls ?? 'text-ink'}`}>{v}</span>
          <span className="text-xs text-muted">{k}</span>
        </span>
      ))}
    </div>
  )
}

/** Overall progress, compact: solved per category (DSA), or chapters and blocks read (System Design). */
function ProgressCard({ sd }: { sd: boolean }) {
  const cards = useCards(sd ? SD_DECK : undefined)
  const done = (slug: string) => !!cards?.get(slug)?.solved
  const rows = sd
    ? [
        { id: 'ch', name: 'Chapters read', done: chapters.filter((c) => done(c.slug)).length, total: chapters.length, to: '/browse' },
        { id: 'bl', name: 'Building blocks read', done: blocks.filter((b) => done(b.slug)).length, total: blocks.length, to: '/browse?view=blocks' },
      ]
    : categories.map((c) => {
        const inCat = problems.filter((p) => p.category === c.id)
        return { id: c.id, name: c.name, done: inCat.filter((p) => done(p.slug)).length, total: inCat.length, to: `/browse?cat=${c.id}` }
      })
  const total = sd ? undefined : problems.filter((p) => done(p.slug)).length
  return (
    <Card className="flex flex-col gap-2">
      <div className="flex items-baseline justify-between">
        <h2 className="m-0 text-[15px] font-semibold">Progress</h2>
        {total !== undefined && (
          <span className="text-xs text-muted">
            {total} / {problems.length} solved
          </span>
        )}
      </div>
      <div className="grid gap-x-6 md:grid-cols-2">
        {rows.map((r) => (
          <Link key={r.id} to={r.to} className="-mx-1.5 flex min-h-8 items-center gap-3 rounded-md px-1.5 text-[13px] transition-colors hover:bg-surface-2">
            <span className="min-w-0 flex-1 text-ink-2">{r.name}</span>
            <ProgressBar value={r.total ? r.done / r.total : 0} color={r.done === r.total ? 'bg-easy' : 'bg-accent'} className="h-1 w-[72px]" />
            <span className="w-10 text-right font-mono text-[11px] text-muted">
              {r.done}/{r.total}
            </span>
          </Link>
        ))}
      </div>
    </Card>
  )
}
