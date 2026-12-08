import { describe, expect, it } from 'vitest'
import { daysUntil, minLimits, suggestLimits } from './pacing'

describe('minLimits', () => {
  it('finds the smallest total, then the fewest new cards within it', async () => {
    // Needs at least 7 a day, and at least 3 of them new.
    const fits = (c: number, n: number) => c >= 7 && n >= 3
    expect(await minLimits(fits, 50)).toEqual({ cardsPerDay: 7, newPerDay: 3 })
  })
  it('returns null when even the maximum is not enough', async () => {
    expect(await minLimits(() => false, 30)).toBeNull()
  })
  it('handles goals that need nothing new', async () => {
    expect(await minLimits((c) => c >= 2, 30)).toEqual({ cardsPerDay: 2, newPerDay: 0 })
  })
  it('asks the forecast a small number of times', async () => {
    let calls = 0
    await minLimits((c, n) => {
      calls++
      return c >= 13 && n >= 5
    }, 50)
    expect(calls).toBeLessThanOrEqual(16)
  })
})

describe('daysUntil', () => {
  it('counts both ends', () => {
    expect(daysUntil('2026-12-08', '2026-12-08')).toBe(1)
    expect(daysUntil('2026-12-08', '2026-12-31')).toBe(24)
    expect(daysUntil('2026-12-08', '2027-03-01')).toBe(84)
    expect(daysUntil('2026-12-08', '2026-12-01')).toBeLessThan(1)
  })
})

describe('suggestLimits', () => {
  it('keeps the current total when only more new cards are needed', async () => {
    const fits = (c: number, n: number) => c >= 4 && n >= 3
    expect(await suggestLimits(fits, { cardsPerDay: 5, newPerDay: 1 }, 50)).toEqual({ cardsPerDay: 5, newPerDay: 3 })
  })
  it('raises the total when the current one cannot work', async () => {
    const fits = (c: number, n: number) => c >= 9 && n >= 2
    expect(await suggestLimits(fits, { cardsPerDay: 5, newPerDay: 1 }, 50)).toEqual({ cardsPerDay: 9, newPerDay: 2 })
  })
})
