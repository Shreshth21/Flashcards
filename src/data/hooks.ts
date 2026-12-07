import { useLiveQuery } from 'dexie-react-hooks'
import { DECK } from '../content'
import { getSettings } from './actions'
import { db } from './db'
import { DEFAULT_SETTINGS, type CardState, type ReviewLog, type Settings } from './types'

export function useSettings(): Settings {
  return useLiveQuery(() => getSettings(), [], DEFAULT_SETTINGS)
}

/** All card states for the deck, keyed by slug. Undefined while loading. */
export function useCards(): Map<string, CardState> | undefined {
  return useLiveQuery(async () => {
    const rows = await db.cards.where('deck').equals(DECK).toArray()
    return new Map(rows.map((r) => [r.slug, r]))
  }, [])
}

export function useCard(slug: string | undefined): CardState | undefined | null {
  return useLiveQuery(async () => (slug ? ((await db.cards.get(`${DECK}:${slug}`)) ?? null) : null), [slug])
}

export function useReviews(): ReviewLog[] | undefined {
  return useLiveQuery(() => db.reviews.where('deck').equals(DECK).toArray(), [])
}
