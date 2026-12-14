import { useCachedLiveQuery } from '../data/cache'
import { patternName } from '../content/patterns'
import { db } from '../data/db'
import { summariseDrill } from '../data/drill'
import { DRILL_DECK, ESTIMATE_DECK, practiceDeck } from '../data/practice'
import { summariseEstimates } from '../data/estimates'
import { ButtonLink, Card, CardHeader, ListRow, Page, ProgressBar, SectionLabel, StatLine, Button } from '../components/ui'
import { accuracyTone, toneFill } from '../lib/tone'
import { DeckHeader } from '../components/DeckSwitcher'
import { PaceCard } from '../components/PaceCard'
import { useState, type ReactNode } from 'react'
import { streakFrom } from '../data/streak'
import { categories, problemBySlug, problems } from '../content'
import { SD_DECK } from '../content/sd'
import { chapterDeckOf } from '../content/chapterDecks'
import { DIFFICULTIES, lld } from '../content/lld'
import { TECH_GROUPS, tech } from '../content/tech'
import type { ChapterDeck } from '../content/chapterDeck'
import { useDeck } from '../data/deck'
import { useCards, useReviews, useSettings } from '../data/hooks'
import type { ReviewLog } from '../data/types'
import { addDays, dayKey } from '../srs/day'

const recalled = (r: ReviewLog) => r.rating === 'good' || r.rating === 'easy'
const SHADES = ['bg-surface-2', 'bg-heat-2', 'bg-heat-3', 'bg-heat-4']

export default function Stats() {
  const deck = useDeck()
  const cd = chapterDeckOf(deck)
  const sd = !!cd
  const reviews = useReviews(deck)
  const settings = useSettings()
  const today = dayKey(Date.now(), settings.dayStartHour)
  // Tapped day, shared by the calendar and the bar chart (phones can't hover). Nothing is picked at first; tap it again to clear.
  const [sel, setSel] = useState<string | null>(null)
  const pick = (day: string) => setSel((cur) => (cur === day ? null : day))

  if (!reviews) return <Page><p className="text-body text-text-muted">Loading…</p></Page>

  const byDay = new Map<string, ReviewLog[]>()
  for (const r of reviews) byDay.set(r.day, [...(byDay.get(r.day) ?? []), r])

  // Streak: consecutive days with a review, ending today (or yesterday if today isn't done yet).
  const streak = streakFrom(new Set(byDay.keys()), today)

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

  // Weakest groups: categories for DSA, chapters for HLD, problems and patterns for LLD.
  const groups = cd
    ? cd.allChapters.map((c) => ({ id: c.slug, name: c.title, has: (slug: string) => cd.cardBySlug.get(slug)?.chapter.slug === c.slug }))
    : categories.map((c) => ({ id: c.id, name: c.name, has: (slug: string) => problemBySlug.get(slug)?.category === c.id }))
  const catStats = groups
    .map((c) => {
      const rs = reviews.filter((r) => c.has(r.slug))
      return { c, n: rs.length, rate: rs.length ? rs.filter(recalled).length / rs.length : 1 }
    })
    .filter((x) => x.n >= 3)
    .sort((a, b) => a.rate - b.rate)
    .slice(0, 4)

  const fmt = (day: string) => new Date(`${day}T12:00:00`).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })
  const dayLabel = (day: string) =>
    day === today ? 'Today' : new Date(`${day}T12:00:00`).toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })
  const reviewCount = (n: number) => `${n} review${n === 1 ? '' : 's'}`

  return (
    <Page>
      <DeckHeader title="Stats" />

      <StatLine
          items={[
            { value: String(streak), label: 'day streak' },
            { value: recall30 === null ? '–' : `${recall30}%`, label: 'recall (30 days)', accuracy: recall30 === null ? undefined : recall30 / 100 },
            { value: String(reviews.length), label: 'reviews' },
          ]}
        />

      {reviews.length === 0 && <p className="text-body text-text-muted">Your stats fill in as you review. Rate a card and come back.</p>}

      {/* Laptops: one three-column grid (Pace and Progress span two). The inner pairs dissolve into it. */}
      <div className="flex flex-col gap-4 lg:grid lg:grid-cols-3 lg:gap-6">
      <PaceCard deck={deck} className="lg:col-span-2" />

      <div className="grid gap-4 md:grid-cols-2 md:items-start md:gap-6 lg:contents">
        <Card className="flex flex-col gap-3">
          <CardHeader title="Days you showed up" right={`last ${weeks} weeks`} />
          <div className="grid grid-flow-col grid-rows-7 gap-1" style={{ gridTemplateColumns: `repeat(${weeks}, minmax(0, 1fr))` }}>
            {cells.map((c) => (
              <button
                key={c.day}
                type="button"
                disabled={c.day > today}
                onClick={() => pick(c.day)}
                aria-pressed={c.day === sel}
                aria-label={`${fmt(c.day)}: ${reviewCount(c.n)}`}
                title={`${fmt(c.day)}: ${c.n}`}
                className={`aspect-square rounded-chart ${c.shade} ${c.day === sel ? 'ring-2 ring-accent ring-offset-1 ring-offset-surface' : ''}`}
              />
            ))}
          </div>
          <div className="flex items-center justify-between gap-2 text-micro text-text-muted">
            <span aria-live="polite">
              {sel && (
                <>
                  <span className="text-text">{dayLabel(sel)}</span> · {reviewCount(byDay.get(sel)?.length ?? 0)}
                </>
              )}
            </span>
            <span className="flex items-center gap-1">
              Less {SHADES.map((s) => <span key={s} className={`h-2.5 w-2.5 rounded-chart ${s}`} />)} More
            </span>
          </div>
        </Card>

        <Card className="flex flex-col gap-3">
          <CardHeader
            title="Reviews per day"
            right={
              <span className="flex gap-3 text-micro">
                <span className="flex items-center gap-1">
                  <span className="h-2 w-2 rounded-chart bg-success" />
                  Recalled
                </span>
                <span className="flex items-center gap-1">
                  <span className="h-2 w-2 rounded-chart bg-danger" />
                  Missed
                </span>
              </span>
            }
          />
          <div className="flex h-28 items-end gap-1">
            {bars.map((b) => {
              const on = b.day === sel
              const dim = sel && last14.includes(sel) && !on ? 'opacity-40' : ''
              return (
                // A div, not a <button>: iOS Safari collapses percentage-height children of a flex button.
                <div
                  key={b.day}
                  role="button"
                  tabIndex={0}
                  onClick={() => pick(b.day)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault()
                      pick(b.day)
                    }
                  }}
                  aria-pressed={on}
                  aria-label={`${fmt(b.day)}: ${b.got} recalled, ${b.miss} missed`}
                  title={`${fmt(b.day)}: ${b.got} recalled, ${b.miss} missed`}
                  className={`flex h-full flex-1 flex-col justify-end gap-0.5 ${dim}`}
                >
                  {b.miss > 0 && <span className="block rounded-t-chart bg-danger" style={{ height: `${(b.miss / maxBar) * 100}%` }} />}
                  {b.got > 0 && <span className={`block bg-success ${b.miss ? '' : 'rounded-t-chart'}`} style={{ height: `${(b.got / maxBar) * 100}%` }} />}
                  {b.got + b.miss === 0 && <span className={`block h-0.5 ${on ? 'bg-accent' : 'bg-border'}`} />}
                </div>
              )
            })}
          </div>
          <div className="flex justify-between text-micro text-text-muted">
            <span>{fmt(last14[0])}</span>
            <span>Today</span>
          </div>
          {sel && last14.includes(sel) && (
            <p className="text-micro text-text-muted" aria-live="polite">
              <span className="text-text">{dayLabel(sel)}</span> · <span className="text-success">{bars.find((b) => b.day === sel)?.got ?? 0} recalled</span>
              {' · '}
              <span className="text-danger">{bars.find((b) => b.day === sel)?.miss ?? 0} missed</span>
            </p>
          )}
        </Card>
      </div>

      <ProgressCard deck={cd} />

      <div className="grid gap-4 md:grid-cols-2 md:items-start md:gap-6 lg:contents">
        {catStats.length > 0 && (
          <Card className="flex flex-col gap-1">
            <CardHeader title={cd === lld ? 'Weakest problems and patterns' : cd === tech ? 'Weakest topics' : sd ? 'Weakest chapters' : 'Weakest categories'} />
            <div className="flex flex-col">
              {catStats.map(({ c, rate }) => (
                <ListRow
                  key={c.id}
                  compact
                  flush
                  title={c.name}
                  trailing={
                    <>
                      <span className="w-20">
                        <ProgressBar value={rate} tone={accuracyTone(rate)} label={`${c.name} recall`} />
                      </span>
                      <span className="w-9 text-right">{Math.round(rate * 100)}%</span>
                    </>
                  }
                />
              ))}
            </div>
          </Card>
        )}

        <PracticeStats deck={deck} sd={sd} since30={since30} />
      </div>
      </div>
    </Page>
  )
}

/** A slim row of bars, one per recent drill, coloured by the shared accuracy rule. */
function DrillBars({ label, items }: { label: string; items: { id: string; ok: number; total: number }[] }) {
  return (
    <div className="flex flex-col gap-2">
      <SectionLabel as="p">{label}</SectionLabel>
      <div className="flex h-7 max-w-56 items-end gap-1" role="img" aria-label={label}>
        {items.map((x) => {
          const rate = x.ok / x.total
          return (
            <div key={x.id} title={`${x.ok}/${x.total}`} className="flex h-full max-w-4 flex-1 flex-col justify-end overflow-hidden rounded-chart bg-border">
              <div className={`rounded-t-chart ${toneFill[accuracyTone(rate)]}`} style={{ height: `${Math.max(4, rate * 100)}%` }} />
            </div>
          )
        })}
      </div>
    </div>
  )
}

/** A labelled short list of read-only rows inside a card ("Most missed", "Slowest to spot"). */
function MiniList({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex flex-col">
      <SectionLabel as="p">{label}</SectionLabel>
      {children}
    </div>
  )
}

/** Pattern drill history (DSA) and extra-practice counts (both decks). Kept apart from recall and streaks. */
function PracticeStats({ deck, sd: chapterDeck, since30 }: { deck: string; sd: boolean; since30: string }) {
  // Pattern drill: DSA only. Estimation drill: HLD only. (The LLD drill's score is on Practice.)
  const sd = deck === SD_DECK
  const practice = useCachedLiveQuery(`stats:practice:${deck}`, () => db.reviews.where('deck').equals(practiceDeck(deck)).toArray(), [deck])
  const drill = useCachedLiveQuery(`stats:drill:${chapterDeck}`, async (): Promise<ReviewLog[]> => (chapterDeck ? [] : db.reviews.where('deck').equals(DRILL_DECK).toArray()), [chapterDeck])
  const estimates = useCachedLiveQuery(`stats:estimate:${sd}`, async (): Promise<ReviewLog[]> => (sd ? db.reviews.where('deck').equals(ESTIMATE_DECK).toArray() : []), [sd])
  if (!practice || !drill || !estimates) return null
  const est = summariseEstimates(estimates)
  const estRecent = est.sessions.slice(-10)
  const p30 = practice.filter((r) => r.day >= since30)
  const s = summariseDrill(drill)
  const recent = s.sessions.slice(-10)
  const drillNow = (to: string) => (
    <ButtonLink to={to} variant="ghost" size="sm" className="-my-2 -mr-3">
      Drill now
    </ButtonLink>
  )
  return (
    <>
      {!chapterDeck && s.answers > 0 && (
        <Card className="flex flex-col gap-4">
          <CardHeader title="Pattern drill" right={drillNow('/practice/patterns')} />
          <StatLine
            items={[
              { value: `${Math.round((s.correct / s.answers) * 100)}%`, label: 'accuracy', accuracy: s.correct / s.answers },
              { value: `${(s.avgMs / 1000).toFixed(1)} s`, label: 'avg' },
              { value: String(s.sessions.length), label: s.sessions.length === 1 ? 'drill' : 'drills' },
            ]}
          />
          {s.titleShown > 0 && (
            <p className="text-small text-text-muted">
              {s.titleShown} answer{s.titleShown === 1 ? '' : 's'} given with the title shown {s.titleShown === 1 ? 'is' : 'are'} not counted.
            </p>
          )}
          <DrillBars label="Recent drills" items={recent.map((x) => ({ id: x.id, ok: x.correct, total: x.total }))} />
          {s.missed.length > 0 && (
            <MiniList label="Most missed">
              {s.missed.slice(0, 3).map((m) => (
                <ListRow
                  key={m.id}
                  compact
                  flush
                  title={patternName(m.id)}
                  trailing={
                    <span className="text-danger">
                      {m.misses}/{m.attempts} missed
                    </span>
                  }
                />
              ))}
            </MiniList>
          )}
          {s.slowest.length > 1 && (
            <MiniList label="Slowest to spot">
              {s.slowest.slice(0, 3).map((m) => (
                <ListRow key={m.id} compact flush title={patternName(m.id)} trailing={`${(m.avgMs / 1000).toFixed(1)} s`} />
              ))}
            </MiniList>
          )}
        </Card>
      )}
      {sd && est.answers > 0 && (
        <Card className="flex flex-col gap-4">
          <CardHeader title="Estimation drill" right={drillNow('/practice/estimation')} />
          <StatLine
            items={[
              { value: `${Math.round((est.green / est.answers) * 100)}%`, label: 'within 2×', accuracy: est.green / est.answers },
              { value: `${Math.round(((est.green + est.amber) / est.answers) * 100)}%`, label: 'within 10×' },
              { value: String(est.sessions.length), label: est.sessions.length === 1 ? 'drill' : 'drills' },
            ]}
          />
          <DrillBars label="Recent drills (within 2×)" items={estRecent.map((x) => ({ id: x.id, ok: x.green, total: x.total }))} />
          <MiniList label="Weakest question types">
            {est.types.slice(0, 4).map((t) => (
              <ListRow key={t.id} compact flush title={t.title} trailing={`${t.green}/${t.answers} within 2×`} />
            ))}
          </MiniList>
        </Card>
      )}
      {practice.length > 0 && (
        <Card className="flex flex-col gap-2">
          <CardHeader title="Extra practice" />
          <p className="text-body text-text-2">
            {p30.length} card{p30.length === 1 ? '' : 's'} in Weak spots, Random or Interview in the last 30 days
            {p30.length > 0 && <> ({Math.round((p30.filter(recalled).length / p30.length) * 100)}% recalled)</>}. These don't count towards
            your streak or recall above.
          </p>
        </Card>
      )}
    </>
  )
}

/** Overall progress, compact: solved per category (DSA), chapters and blocks read (HLD), problems by difficulty and patterns (LLD). */
function ProgressCard({ deck }: { deck?: ChapterDeck }) {
  const sd = !!deck
  const cards = useCards(deck?.id)
  const done = (slug: string) => !!cards?.get(slug)?.solved
  const rows = deck === tech
    ? TECH_GROUPS.map((g) => {
        const items = tech.chapters.filter((c) => c.group === g)
        return { id: g, name: `${g} topics read`, done: items.filter((c) => done(c.slug)).length, total: items.length }
      })
    : deck === lld
    ? [
        ...DIFFICULTIES.map((d) => {
          const items = lld.chapters.filter((c) => c.difficulty === d.id)
          return { id: d.id, name: `${d.label} problems`, done: items.filter((c) => done(c.slug)).length, total: items.length }
        }),
        { id: 'pt', name: 'Patterns read', done: lld.blocks.filter((b) => done(b.slug)).length, total: lld.blocks.length },
      ]
    : deck
    ? [
        { id: 'ch', name: 'Chapters read', done: deck.chapters.filter((c) => done(c.slug)).length, total: deck.chapters.length },
        { id: 'bl', name: 'Building blocks read', done: deck.blocks.filter((b) => done(b.slug)).length, total: deck.blocks.length },
      ]
    : categories.map((c) => {
        const inCat = problems.filter((p) => p.category === c.id)
        return { id: c.id, name: c.name, done: inCat.filter((p) => done(p.slug)).length, total: inCat.length }
      })
  const total = sd ? undefined : problems.filter((p) => done(p.slug)).length
  const [all, setAll] = useState(false)
  const TOP = 6
  const shown = all ? rows : rows.slice(0, TOP)
  return (
    <Card className="flex flex-col gap-1 lg:col-span-2">
      <CardHeader title={sd ? 'Progress' : 'Progress by category'} right={total !== undefined ? `${total} / ${problems.length} solved` : undefined} />
      <div className="grid gap-x-6 md:grid-cols-2">
        {shown.map((r) => (
          <div key={r.id} className="flex flex-col">
            <ListRow
              compact
              flush
              title={r.name}
              trailing={
                <>
                  <span className="w-18">
                    <ProgressBar size="sm" value={r.total ? r.done / r.total : 0} tone={r.done === r.total ? 'success' : 'accent'} label={`${r.name} progress`} />
                  </span>
                  <span className="w-10 text-right">
                    {r.done}/{r.total}
                  </span>
                </>
              }
            />
          </div>
        ))}
      </div>
      {rows.length > TOP && (
        <Button variant="ghost" size="sm" onClick={() => setAll(!all)} className="-ml-3 self-start">
          {all ? 'Show less' : `Show all ${rows.length}`}
        </Button>
      )}
    </Card>
  )
}
