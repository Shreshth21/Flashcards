import { describe, expect, it } from 'vitest'
import type { CardState, RatingName } from '../data/types'
import { addDays, dayKey, endOfDay } from './day'
import { buildPlan, orderSession, spreadDays } from './queue'
import { applyRating, initialState } from './scheduler'

const DAY = 86_400_000
const NOW = new Date(2026, 11, 7, 9, 0).getTime()

function card(slug: string, opts: { dueInDays?: number; last?: RatingName; solvedAt?: number } = {}): CardState {
  const fsrs = initialState('solo', NOW - 30 * DAY)
  fsrs.due = NOW + (opts.dueInDays ?? 0) * DAY
  fsrs.scheduled_days = 5
  return {
    key: `d:${slug}`,
    deck: 'd',
    slug,
    solved: true,
    solvedAt: opts.solvedAt ?? NOW - 10 * DAY,
    fsrs,
    lastRating: opts.last,
    updatedAt: NOW,
  }
}

const eod = endOfDay(dayKey(NOW, 4), 4)

describe('day helpers', () => {
  it('counts early-morning time as the previous day', () => {
    const lateNight = new Date(2026, 11, 8, 2, 30).getTime()
    expect(dayKey(lateNight, 4)).toBe('2026-12-07')
    expect(dayKey(new Date(2026, 11, 8, 5).getTime(), 4)).toBe('2026-12-08')
  })
  it('adds days across month ends', () => {
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01')
  })
})

describe('buildPlan', () => {
  it('caps at cardsPerDay and reserves slots for new cards', () => {
    const cards = [
      ...Array.from({ length: 8 }, (_, i) => card(`r${i}`, { dueInDays: -i, last: 'good' })),
      card('n1', { solvedAt: NOW - 3 * DAY }),
      card('n2', { solvedAt: NOW - 5 * DAY }),
    ]
    const plan = buildPlan({ cards, now: NOW, endOfToday: eod, cardsPerDay: 5, newPerDay: 1 })
    expect(plan).toHaveLength(5)
    expect(plan[0]).toBe('n2') // oldest-solved new card
    expect(plan.filter((s) => s.startsWith('n'))).toHaveLength(1)
  })

  it('puts cards rated Again first, then the most overdue', () => {
    const cards = [card('a', { dueInDays: -1, last: 'good' }), card('b', { dueInDays: -9, last: 'good' }), card('c', { dueInDays: 0, last: 'again' })]
    const plan = buildPlan({ cards, now: NOW, endOfToday: eod, cardsPerDay: 3, newPerDay: 0 })
    expect(plan).toEqual(['c', 'b', 'a'])
  })

  it('ignores cards not due yet and unsolved cards', () => {
    const later = card('later', { dueInDays: 3, last: 'good' })
    const unsolved = { ...card('u', { last: 'good' }), solved: false }
    expect(buildPlan({ cards: [later, unsolved], now: NOW, endOfToday: eod, cardsPerDay: 5, newPerDay: 1 })).toEqual([])
  })

  it('gives spare slots to more new cards when few reviews are due', () => {
    const cards = [card('r', { last: 'good' }), card('n1'), card('n2'), card('n3')]
    expect(buildPlan({ cards, now: NOW, endOfToday: eod, cardsPerDay: 3, newPerDay: 1 })).toHaveLength(3)
  })
})

describe('orderSession', () => {
  it('warm-up opens and closes on strong cards and never starts weak', () => {
    const cs = [
      card('w1', { last: 'again' }),
      card('w2', { last: 'hard' }),
      card('s1', { last: 'easy' }),
      card('s2', { last: 'good' }),
      card('s3', { last: 'good' }),
    ]
    const map = new Map(cs.map((c) => [c.slug, c]))
    const order = orderSession(cs.map((c) => c.slug), map, 'warmup', NOW)
    expect(order).toHaveLength(5)
    expect(order[0].startsWith('s')).toBe(true)
    expect(order[4].startsWith('s')).toBe(true)
    // With plenty of strong cards, the session opens with two of them.
    const cs2 = [card('w9', { last: 'again' }), ...['a', 'b', 'c', 'd'].map((x) => card(`s${x}`, { last: 'good' }))]
    const order2 = orderSession(cs2.map((c) => c.slug), new Map(cs2.map((c) => [c.slug, c])), 'warmup', NOW)
    expect(order2.slice(0, 2).every((s) => s.startsWith('s'))).toBe(true)
    expect(order2[order2.length - 1].startsWith('s')).toBe(true)
    for (let i = 1; i < order.length; i++) expect(order[i].startsWith('w') && order[i - 1].startsWith('w')).toBe(false)
  })

  it('weakest puts Again first', () => {
    const cs = [card('s', { last: 'good' }), card('w', { last: 'again' })]
    const map = new Map(cs.map((c) => [c.slug, c]))
    expect(orderSession(['s', 'w'], map, 'weakest', NOW)[0]).toBe('w')
  })
})

describe('scheduler', () => {
  it('pushes Good further out than Again', () => {
    const s = initialState('solo', NOW)
    const good = applyRating(s, 'good', s.due)
    const again = applyRating(s, 'again', s.due)
    expect(good.due).toBeGreaterThan(again.due)
  })
  it('schedules a watched-solution solve sooner than a solo solve', () => {
    expect(initialState('watched', NOW).due).toBeLessThanOrEqual(initialState('solo', NOW).due)
  })
})

describe('spreadDays', () => {
  it('spreads a batch perDay at a time', () => {
    const m = spreadDays(Array.from({ length: 12 }, (_, i) => `p${i}`), 5)
    const counts = [0, 0, 0]
    m.forEach((d) => counts[d]++)
    expect(counts).toEqual([5, 5, 2])
  })
})
