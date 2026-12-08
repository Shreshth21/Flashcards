import { useLiveQuery } from 'dexie-react-hooks'
import { DECK } from '../content'
import { getSettings } from './actions'
import { db } from './db'
import { DEFAULT_SETTINGS, type CardState, type ReviewLog, type Settings } from './types'

export function useSettings(): Settings {
  return useLiveQuery(() => getSettings(), [], DEFAULT_SETTINGS)
}

/** All card states for the deck, keyed by slug. Undefined while loading. */
export function useCards(deck = DECK): Map<string, CardState> | undefined {
  return useLiveQuery(async () => {
    const rows = await db.cards.where('deck').equals(deck).toArray()
    return new Map(rows.map((r) => [r.slug, r]))
  }, [deck])
}

export function useCard(slug: string | undefined, deck = DECK): CardState | undefined | null {
  return useLiveQuery(async () => (slug ? ((await db.cards.get(`${deck}:${slug}`)) ?? null) : null), [slug, deck])
}

export function useReviews(deck = DECK): ReviewLog[] | undefined {
  return useLiveQuery(() => db.reviews.where('deck').equals(deck).toArray(), [deck])
}
