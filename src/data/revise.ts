/* Small pure helpers behind the Revise screen's stack. */
import { addDays, endOfDay, startOfDay } from '../srs/day'
import { buildPlan, orderSession } from '../srs/queue'
import type { CardState, SessionOrder } from './types'

/** Today's date under the Revise title. */
export const reviseDate = (now = Date.now()) => new Date(now).toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })

/** Face-down layers drawn under the top card: one per further card, at most `max`. */
export function stackLayers(remaining: number, max = 3): number {
  return Math.max(0, Math.min(max, remaining - 1))
}

/** The stack's mix line: how many of the cards still waiting are new and how many are reviews. */
export function stackMix(newCount: number, total: number): string {
  const due = total - newCount
  return [newCount && `${newCount} new`, due && `${due} due`].filter(Boolean).join(' · ')
}

/** Size of tomorrow's stack if nothing else changes: the plan builder run for tomorrow's day. */
export function tomorrowCount(cards: CardState[], today: string, dayStartHour: number, limits: { cardsPerDay: number; newPerDay: number }): number {
  const tomorrow = addDays(today, 1)
  return buildPlan({
    cards,
    now: startOfDay(tomorrow, dayStartHour),
    endOfToday: endOfDay(tomorrow, dayStartHour),
    cardsPerDay: limits.cardsPerDay,
    newPerDay: limits.newPerDay,
  }).length
}

/**
 * The card the review will show first: the saved session's current card when one is in progress,
 * else what the review's ordering puts first. Unknown (null) for shuffled sessions, whose order is
 * only decided when the review opens.
 */
export function nextCard(remaining: string[], cards: Map<string, CardState>, order: SessionOrder, now: number, saved?: { queue: string[]; index: number } | null): string | null {
  if (!remaining.length) return null
  const resumed = saved?.queue[saved.index]
  if (resumed && remaining.includes(resumed)) return resumed
  if (order === 'shuffle') return null
  return orderSession(remaining, cards, order, now)[0] ?? null
}
