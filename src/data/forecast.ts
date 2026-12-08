import { DECK, problems } from '../content'
import { SD_DECK, sdCards } from '../content/sd'
import { addDays, dayKey, hash, startOfDay } from '../srs/day'
import { daysToCover, mixFrom, type ForecastInput } from '../srs/forecast'
import { findBulkStamps, spreadDays } from '../srs/queue'
import { initialState, newState } from '../srs/scheduler'
import { getSettings, limitsFor, reviewableCards } from './actions'
import { db } from './db'
import { backlogCount, dsaNewOrder, effectiveNewPerDay } from './newOrder'
import type { CardState, ReviewLog } from './types'

export interface Forecast {
  /** Cards you have now (solved problems / cards from read chapters). */
  mine: { count: number; days: number | null }
  /** Everything in the deck, as if all of it were solved/read today. */
  all: { count: number; days: number | null }
  cardsPerDay: number
  newPerDay: number
  catchUp: boolean
  ownMix: boolean
}

const memo = new Map<string, Forecast>()

export async function computeForecast(deck: string, now = Date.now()): Promise<Forecast> {
  const settings = await getSettings()
  const limits = limitsFor(settings, deck)
  const cards = await reviewableCards(deck)
  const reviews = (await db.reviews.toArray()).filter((r) => (r.deck ?? DECK) === deck)
  const day = dayKey(now, settings.dayStartHour)
  const memoKey = JSON.stringify([deck, day, limits, settings.catchUp, settings.catchUpNewPerDay, settings.dayStartHour, cards.length, reviews.length, cards.reduce((m, c) => Math.max(m, c.updatedAt), 0)])
  const hit = memo.get(memoKey)
  if (hit) return hit

  const ownMix = reviews.length >= 30
  const mix = mixFrom(reviews.map((r) => r.rating))
  const isDsa = deck === DECK
  // Your weak patterns don't change during the simulation: work them out once.
  const ctx0 = isDsa ? dsaNewOrder(cards, reviews as ReviewLog[], day) : undefined
  const base = (list: CardState[], targets: Set<string>): ForecastInput => ({
    cards: list,
    targets,
    now,
    dayStartHour: settings.dayStartHour,
    limits: (cs) =>
      isDsa ? { ...limits, newPerDay: effectiveNewPerDay(settings, backlogCount(cs)) } : limits,
    newOrder: ctx0 ? (cs, d) => ({ ...ctx0, bulkStamps: findBulkStamps(cs), seed: hash(d) }) : undefined,
    mix,
  })

  const mine = { count: cards.length, days: daysToCover(base(cards, new Set(cards.map((c) => c.slug)))) }

  // Everything: add what isn't solved/read yet, the way it would arrive if marked today.
  const have = new Set(cards.map((c) => c.slug))
  let extra: CardState[]
  if (isDsa) {
    const missing = problems.filter((p) => p.hasContent && !have.has(p.slug)).map((p) => p.slug)
    const offsets = spreadDays(missing, limits.cardsPerDay)
    extra = missing.map((slug) => {
      const due = Math.max(now, startOfDay(addDays(day, offsets.get(slug) ?? 0), settings.dayStartHour))
      return { key: `${deck}:${slug}`, deck, slug, solved: true, solvedAt: now, solveQuality: 'solo', source: 'bulk', fsrs: initialState('solo', now, due), updatedAt: now }
    })
  } else {
    extra = sdCards.filter((c) => !have.has(c.slug)).map((c) => ({ key: `${SD_DECK}:${c.slug}`, deck, slug: c.slug, solved: true, solvedAt: now, fsrs: newState(now), updatedAt: now }))
  }
  const everything = [...cards, ...extra]
  const all = { count: everything.length, days: daysToCover(base(everything, new Set(everything.map((c) => c.slug)))) }

  const out: Forecast = { mine, all, cardsPerDay: limits.cardsPerDay, newPerDay: isDsa ? effectiveNewPerDay(settings, backlogCount(cards)) : limits.newPerDay, catchUp: isDsa && settings.catchUp, ownMix }
  memo.set(memoKey, out)
  return out
}
