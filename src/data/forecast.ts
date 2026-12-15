import { DECK, problems } from '../content'
import { chapterDeckOf } from '../content/chapterDecks'
import { addDays, dayKey, hash, startOfDay } from '../srs/day'
import { daysToCover, mixFrom, type ForecastInput } from '../srs/forecast'
import { daysUntil, suggestLimits } from '../srs/pacing'
import { spreadDays } from '../srs/queue'
import { initialState, newState } from '../srs/scheduler'
import { getSettings, limitsFor, planCards, reviewableCards } from './actions'
import { db } from './db'
import { backlogCount, chapterNewOrder, dsaNewOrder, effectiveNewPerDay } from './newOrder'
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

/** Everything a forecast run needs for a deck, built once. */
async function prepare(deck: string, now: number) {
  const settings = await getSettings()
  const limits = limitsFor(settings, deck)
  // Tech: only the cards in the Settings focus, like the daily plan.
  const cards = planCards(settings, deck, await reviewableCards(deck))
  const reviews = (await db.reviews.toArray()).filter((r) => (r.deck ?? DECK) === deck)
  const day = dayKey(now, settings.dayStartHour)
  const ownMix = reviews.length >= 30
  const mix = mixFrom(reviews.map((r) => r.rating))
  const isDsa = deck === DECK
  // Your weak patterns don't change during the simulation: work them out once.
  const chapters = chapterDeckOf(deck)
  const ctx = chapters ? chapterNewOrder(chapters) : dsaNewOrder(reviews as ReviewLog[], day)
  /** Inputs for one run. Without `fixed`, the current settings apply (with catch-up switching itself off). */
  const base = (list: CardState[], targets: Set<string>, fixed?: { cardsPerDay: number; newPerDay: number }, maxDays?: number): ForecastInput => ({
    cards: list,
    targets,
    now,
    dayStartHour: settings.dayStartHour,
    limits: fixed ? () => fixed : (cs) => (isDsa ? { ...limits, newPerDay: effectiveNewPerDay(settings, backlogCount(cs)) } : limits),
    newOrder: (_cs, d) => (isDsa ? { ...ctx, seed: hash(d) } : ctx),
    mix,
    maxDays,
  })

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
    extra = (chapterDeckOf(deck)?.cards ?? []).filter((c) => !have.has(c.slug)).map((c) => ({ key: `${deck}:${c.slug}`, deck, slug: c.slug, solved: true, solvedAt: now, fsrs: newState(now), updatedAt: now }))
  }
  const everything = [...cards, ...planCards(settings, deck, extra)]
  const stamp = JSON.stringify([deck, day, limits, settings.techFocus, settings.catchUp, settings.catchUpNewPerDay, settings.dayStartHour, cards.length, reviews.length, cards.reduce((m, c) => Math.max(m, c.updatedAt), 0)])
  return { settings, limits, cards, everything, base, isDsa, ownMix, day, stamp }
}

export async function computeForecast(deck: string, now = Date.now()): Promise<Forecast> {
  const p = await prepare(deck, now)
  const hit = memo.get(p.stamp)
  if (hit) return hit
  const { cards, everything, base, limits, settings, isDsa } = p
  const mine = { count: cards.length, days: daysToCover(base(cards, new Set(cards.map((c) => c.slug)))) }
  const all = { count: everything.length, days: daysToCover(base(everything, new Set(everything.map((c) => c.slug)))) }
  const out: Forecast = { mine, all, cardsPerDay: limits.cardsPerDay, newPerDay: isDsa ? effectiveNewPerDay(settings, backlogCount(cards)) : limits.newPerDay, catchUp: isDsa && settings.catchUp, ownMix: p.ownMix }
  memo.set(p.stamp, out)
  return out
}

/** The highest daily total the settings allow, per deck (matches the Settings steppers). */
export const MAX_CARDS = { dsa: 50, sd: 30, lld: 30, tech: 30 }

export interface PaceTarget {
  count: number
  /** Days the current settings take (null: over the horizon). */
  days: number | null
  onTrack: boolean
  /** Limits that finish by the goal with the smallest change: today's total if it can work (only new cards raised),
   *  else the smallest total that can. Null when even the maximum is not enough. */
  needed: { cardsPerDay: number; newPerDay: number } | null
}

export interface Pacing {
  goal: string
  /** Days left, counting today and the goal day. Below 1: the date has passed. */
  daysLeft: number
  mine: PaceTarget
  all: PaceTarget
}

const paceMemo = new Map<string, Pacing>()
const pause = () => new Promise((r) => setTimeout(r, 0))

/**
 * What it takes to reach a goal date: for your cards and for the whole deck, whether the current
 * settings finish in time and the smallest daily limits that would. Runs several forecasts, yielding
 * between them so the screen stays responsive.
 */
export async function computePacing(deck: string, goal: string, now = Date.now()): Promise<Pacing> {
  const p = await prepare(deck, now)
  const key = `${p.stamp}|${goal}`
  const hit = paceMemo.get(key)
  if (hit) return hit
  const daysLeft = daysUntil(p.day, goal)
  const maxCards = p.isDsa ? MAX_CARDS.dsa : MAX_CARDS.sd
  const target = async (list: CardState[]): Promise<PaceTarget> => {
    const targets = new Set(list.map((c) => c.slug))
    const days = daysToCover(p.base(list, targets))
    if (daysLeft < 1) return { count: list.length, days, onTrack: false, needed: null }
    const cache = new Map<string, boolean>()
    // Each check is one forecast run, cut short at the goal date.
    const fits = async (c: number, n: number) => {
      const k = `${c}/${n}`
      if (!cache.has(k)) {
        await pause()
        const d = daysToCover(p.base(list, targets, { cardsPerDay: c, newPerDay: Math.min(n, c) }, daysLeft))
        cache.set(k, d !== null && d <= daysLeft)
      }
      return cache.get(k)!
    }
    const needed = list.length === 0 ? { cardsPerDay: 1, newPerDay: 0 } : await suggestLimits(fits, { cardsPerDay: p.limits.cardsPerDay, newPerDay: p.limits.newPerDay }, maxCards)
    return { count: list.length, days, onTrack: days !== null && days <= daysLeft, needed }
  }
  const mine = await target(p.cards)
  await pause()
  const all = await target(p.everything)
  const out: Pacing = { goal, daysLeft, mine, all }
  paceMemo.set(key, out)
  return out
}
