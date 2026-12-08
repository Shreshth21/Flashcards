import { describe, expect, it } from 'vitest'
import type { CardState, ReviewLog } from '../data/types'
import { drillOptions, pickInterview, pickRandom, rng, weakCards } from './modes'

const card = (slug: string, extra: Partial<CardState> = {}, lapses = 0): CardState => ({
  key: `d:${slug}`,
  deck: 'd',
  slug,
  solved: true,
  updatedAt: 0,
  fsrs: { due: 0, stability: 5, difficulty: 5, elapsed_days: 0, scheduled_days: 0, learning_steps: 0, reps: 1, lapses, state: 2 },
  ...extra,
})
const log = (slug: string, rating: ReviewLog['rating'], at: number): ReviewLog => ({ id: slug + at, deck: 'd', slug, rating, reviewedAt: at, day: '', durationMs: 0, sessionId: '' })
const NOW = 100 * 86_400_000

describe('weakCards', () => {
  it('ranks lapses, last Again/Hard and recent misses; ignores clean cards and old misses', () => {
    const cards = [card('clean'), card('lapsed', {}, 2), card('lastHard', { lastRating: 'hard' }), card('recent'), card('old')]
    const logs = [log('recent', 'again', NOW - 2 * 86_400_000), log('old', 'again', NOW - 60 * 86_400_000), log('clean', 'good', NOW)]
    const w = weakCards(cards, logs, NOW)
    expect(w.map((e) => e.slug)).toEqual(['lapsed', 'recent', 'lastHard'])
  })
})

describe('pickRandom / pickInterview', () => {
  it('pickRandom returns n distinct slugs and is seedable', () => {
    const s = ['a', 'b', 'c', 'd', 'e', 'f']
    const a = pickRandom(s, 4, rng(7))
    expect(new Set(a).size).toBe(4)
    expect(pickRandom(s, 4, rng(7))).toEqual(a)
  })
  it('pickInterview prefers medium/hard and spreads patterns before repeating one', () => {
    const info: Record<string, { hard: boolean; pattern: string }> = {
      a1: { hard: true, pattern: 'A' }, a2: { hard: true, pattern: 'A' }, a3: { hard: true, pattern: 'A' },
      b1: { hard: true, pattern: 'B' }, c1: { hard: true, pattern: 'C' }, e1: { hard: false, pattern: 'E' },
    }
    const out = pickInterview(Object.keys(info), 3, (s) => info[s], rng(3))
    expect(new Set(out.map((s) => info[s].pattern)).size).toBe(3)
    const all = pickInterview(Object.keys(info), 6, (s) => info[s], rng(3))
    expect(all.at(-1)).toBe('e1')
  })
})

describe('drillOptions', () => {
  const related = (id: string) => ({ x: ['y', 'z', 's', 'w'] })[id] ?? []
  it('has the answer, 3 distinct distractors, never the secondary pattern', () => {
    for (let seed = 0; seed < 30; seed++) {
      const o = drillOptions('x', 's', related, ['x', 'y', 'z', 's', 'w', 'v'], rng(seed))
      expect(o).toHaveLength(4)
      expect(new Set(o).size).toBe(4)
      expect(o).toContain('x')
      expect(o).not.toContain('s')
    }
  })
})
