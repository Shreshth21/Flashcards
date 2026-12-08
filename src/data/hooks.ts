import { remember, useCachedLiveQuery } from './cache'
import { DECK } from '../content'
import { getSettings } from './actions'
import { db } from './db'
import { DEFAULT_SETTINGS, type CardState, type ReviewLog, type Settings } from './types'

export function useSettings(): Settings {
  return useCachedLiveQuery('settings', () => getSettings(), []) ?? DEFAULT_SETTINGS
}

/** All card states for the deck, keyed by slug. Undefined while loading. */
export function useCards(deck = DECK): Map<string, CardState> | undefined {
  return useCachedLiveQuery(`cards:${deck}`, async () => {
    const rows = await db.cards.where('deck').equals(deck).toArray()
    return new Map(rows.map((r) => [r.slug, r]))
  }, [deck])
}

export function useCard(slug: string | undefined, deck = DECK): CardState | undefined | null {
  return useCachedLiveQuery(`card:${deck}:${slug}`, async () => (slug ? ((await db.cards.get(`${deck}:${slug}`)) ?? null) : null), [slug, deck])
}

export function useReviews(deck = DECK): ReviewLog[] | undefined {
  return useCachedLiveQuery(`reviews:${deck}`, () => db.reviews.where('deck').equals(deck).toArray(), [deck])
}

/** Fill the in-memory cache for both decks so the first visit to any tab renders at once. */
export async function prefetchCommon(decks: string[]) {
  remember('settings', await getSettings())
  for (const deck of decks) {
    const rows = await db.cards.where('deck').equals(deck).toArray()
    remember(`cards:${deck}`, new Map(rows.map((r) => [r.slug, r])))
    remember(`reviews:${deck}`, await db.reviews.where('deck').equals(deck).toArray())
  }
}
