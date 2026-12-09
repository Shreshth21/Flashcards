import { describe, expect, it } from 'vitest'
import { initialState } from '../srs/scheduler'
import { daysAgoLabel, missedThisWeek } from './missed'
import { nextCard, stackLayers, stackMix, tomorrowCount } from './revise'
import { lastSevenDays } from './streak'
import type { CardState, RatingName, ReviewLog } from './types'

const DAY = 86_400_000
const NOW = new Date(2026, 11, 9, 9, 0).getTime() // Wed 9 Dec 2026, after the 4am day start
const TODAY = '2026-12-09'

function card(slug: string, dueInDays: number, last?: RatingName): CardState {
  const fsrs = initialState('solo', NOW - 30 * DAY)
  fsrs.due = NOW + dueInDays * DAY
  fsrs.scheduled_days = 5
  return { key: `d:${slug}`, deck: 'd', slug, solved: true, solvedAt: NOW - 10 * DAY, fsrs, lastRating: last, updatedAt: NOW }
}

const log = (slug: string, rating: RatingName, day: string, at = 0): ReviewLog => ({ id: `${slug}${day}${at}`, deck: 'd', slug, rating, day, reviewedAt: at, durationMs: 1, sessionId: 's' })

describe('lastSevenDays', () => {
  it('rolls back six days from today, today last, with two-letter weekdays and dates', () => {
    const days = lastSevenDays(new Set(['2026-12-03', '2026-12-09']), TODAY)
    expect(days.map((d) => d.day)).toEqual(['2026-12-03', '2026-12-04', '2026-12-05', '2026-12-06', '2026-12-07', '2026-12-08', '2026-12-09'])
    expect(days.map((d) => d.weekday)).toEqual(['Th', 'Fr', 'Sa', 'Su', 'Mo', 'Tu', 'We'])
    expect(days.map((d) => d.date)).toEqual([3, 4, 5, 6, 7, 8, 9])
    expect(days.map((d) => d.done)).toEqual([true, false, false, false, false, false, true])
    expect(days.filter((d) => d.today).map((d) => d.day)).toEqual([TODAY])
  })
  it('crosses month and year ends', () => {
    const days = lastSevenDays(new Set(), '2027-01-02')
    expect(days[0]).toMatchObject({ day: '2026-12-27', weekday: 'Su', date: 27 })
    expect(days[6]).toMatchObject({ day: '2027-01-02', weekday: 'Sa', date: 2, today: true })
  })
})

describe('missedThisWeek', () => {
  it('lists cards rated Again in the last 7 days at their latest Again, newest first', () => {
    const reviews = [
      log('a', 'again', '2026-12-03', 1), // 6 days ago: still in
      log('b', 'again', '2026-12-02', 2), // 7 days ago: dropped
      log('c', 'hard', '2026-12-08', 3), // Hard is not a miss
      log('d', 'again', '2026-12-05', 4),
      log('d', 'again', '2026-12-08', 5), // d's latest Again
      log('e', 'again', TODAY, 6),
      log('f', 'good', TODAY, 7),
    ]
    expect(missedThisWeek(reviews, TODAY)).toEqual([
      { slug: 'e', day: TODAY, at: 6 },
      { slug: 'd', day: '2026-12-08', at: 5 },
      { slug: 'a', day: '2026-12-03', at: 1 },
    ])
  })
  it('labels how long ago', () => {
    expect(daysAgoLabel(TODAY, TODAY)).toBe('today')
    expect(daysAgoLabel('2026-12-08', TODAY)).toBe('yesterday')
    expect(daysAgoLabel('2026-12-03', TODAY)).toBe('6 days ago')
    expect(daysAgoLabel('2026-02-27', '2026-03-02')).toBe('3 days ago')
  })
})

describe('stack', () => {
  it('draws one layer per further card, at most three', () => {
    expect([0, 1, 2, 3, 4, 9].map((n) => stackLayers(n))).toEqual([0, 0, 1, 2, 3, 3])
  })
  it("sizes tomorrow's stack from what is due by the end of tomorrow, capped by the daily limit", () => {
    const cards = [card('a', 0.5), card('b', 1), card('c', 1.2), card('d', 3)]
    expect(tomorrowCount(cards, TODAY, 4, { cardsPerDay: 10, newPerDay: 2 })).toBe(3)
    expect(tomorrowCount(cards, TODAY, 4, { cardsPerDay: 2, newPerDay: 2 })).toBe(2)
  })
  it('names the next card: the saved session first, else the review order, unknown when shuffled', () => {
    const cards = new Map(['x', 'y', 'z'].map((s, i) => [s, card(s, -i, i === 2 ? 'again' : 'good')]))
    const remaining = ['x', 'y', 'z']
    expect(nextCard(remaining, cards, 'weakest', NOW)).toBe('z')
    expect(nextCard(remaining, cards, 'weakest', NOW, { queue: ['q', 'y', 'x'], index: 1 })).toBe('y')
    expect(nextCard(remaining, cards, 'shuffle', NOW)).toBeNull()
    expect(nextCard([], cards, 'warmup', NOW)).toBeNull()
  })
})

describe('stackMix', () => {
  it('names new and due cards, leaving out a zero', () => {
    expect(stackMix(1, 5)).toBe('1 new · 4 due')
    expect(stackMix(0, 5)).toBe('5 due')
    expect(stackMix(3, 3)).toBe('3 new')
    expect(stackMix(0, 0)).toBe('')
  })
})
