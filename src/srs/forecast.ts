/**
 * Forecast: how many days until a set of cards has each been reviewed at least once,
 * by playing the real daily plan forward with FSRS and a given mix of answers.
 * Pure and synchronous; callers decide when to run it.
 */
import type { CardState, RatingName } from '../data/types'
import { addDays, dayKey, endOfDay, startOfDay } from './day'
import { buildPlan, type NewCardContext } from './queue'
import { applyRating } from './scheduler'

export interface RatingMix {
  again: number
  hard: number
  good: number
  easy: number
}

export const DEFAULT_MIX: RatingMix = { again: 0.1, hard: 0.2, good: 0.7, easy: 0 }

export interface ForecastInput {
  cards: CardState[]
  /** Cards that must each come up once. */
  targets: Set<string>
  now: number
  dayStartHour: number
  /** Limits for a simulated day, given the cards as they stand (lets catch-up switch off). */
  limits: (cards: CardState[]) => { cardsPerDay: number; newPerDay: number }
  newOrder?: (cards: CardState[], day: string) => NewCardContext | undefined
  mix: RatingMix
  maxDays?: number
}

/** Days (1 = today) until every target has come up once; null if not within `maxDays`. 0 if nothing to do. */
export function daysToCover(input: ForecastInput): number | null {
  const { targets, now, dayStartHour, limits, newOrder, mix } = input
  const maxDays = input.maxDays ?? 366
  if (targets.size === 0) return 0
  const cards = new Map(input.cards.map((c) => [c.slug, { ...c, fsrs: c.fsrs ? { ...c.fsrs } : undefined }]))
  const left = new Set([...targets].filter((s) => cards.has(s)))
  if (left.size === 0) return 0
  let seed = 0x9e3779b9
  const rnd = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 2 ** 32
  }
  const pick = (): RatingName => {
    const r = rnd()
    if (r < mix.again) return 'again'
    if (r < mix.again + mix.hard) return 'hard'
    if (r < mix.again + mix.hard + mix.good) return 'good'
    return 'easy'
  }
  const today = dayKey(now, dayStartHour)
  for (let d = 0; d < maxDays; d++) {
    const day = addDays(today, d)
    const t = d === 0 ? now : startOfDay(day, dayStartHour) + 3_600_000
    const list = [...cards.values()]
    const { cardsPerDay, newPerDay } = limits(list)
    const plan = buildPlan({ cards: list, now: t, endOfToday: endOfDay(day, dayStartHour), cardsPerDay, newPerDay, newOrder: newOrder?.(list, day) })
    for (const slug of plan) {
      const c = cards.get(slug)!
      const rating = pick()
      cards.set(slug, { ...c, lastRating: rating, fsrs: applyRating(c.fsrs!, rating, t) })
      left.delete(slug)
    }
    if (left.size === 0) return d + 1
  }
  return null
}

/** Answer mix from your own reviews; the default until there are `min` of them. */
export function mixFrom(ratings: RatingName[], min = 30): RatingMix {
  if (ratings.length < min) return DEFAULT_MIX
  const n = ratings.length
  const count = (r: RatingName) => ratings.filter((x) => x === r).length / n
  return { again: count('again'), hard: count('hard'), good: count('good'), easy: count('easy') }
}
