/** Which deck the Today, Browse and Stats screens show. Remembered per device. */
import { useSyncExternalStore } from 'react'
import { DECK } from '../content'
import { SD_DECK } from '../content/sd'

export type DeckId = typeof DECK | typeof SD_DECK
export const DECKS: { id: DeckId; label: string; short: string }[] = [
  { id: DECK, label: 'NeetCode 150', short: 'DSA' },
  { id: SD_DECK, label: 'System Design', short: 'System Design' },
]

const STORAGE = 'flashcards.deck'
const listeners = new Set<() => void>()

function read(): DeckId {
  try {
    const v = localStorage.getItem(STORAGE)
    return v === SD_DECK ? SD_DECK : DECK
  } catch {
    return DECK
  }
}

let current: DeckId = typeof window === 'undefined' ? DECK : read()

export function setDeck(d: DeckId) {
  current = d
  try {
    localStorage.setItem(STORAGE, d)
  } catch {
    /* storage unavailable: keep it in memory */
  }
  listeners.forEach((l) => l())
}

export function useDeck(): DeckId {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l)
      return () => listeners.delete(l)
    },
    () => current,
    () => DECK,
  )
}
