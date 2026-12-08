/**
 * Keeps an in-progress review session in sessionStorage, so leaving the review
 * (LeetCode, a video, the problem page) and coming back restores the same card
 * and reveal step. One slot per deck, day and mode; other days are dropped.
 */
import type { RatingName } from './types'

export interface SavedSession {
  queue: string[]
  index: number
  stage: number
  results: { slug: string; rating: RatingName }[]
  /** Cards of today's plan already rated before this session started. */
  offset: number
  sessionId: string
  /** Screen-specific UI state (e.g. which panels are open). */
  ui?: Record<string, unknown>
}

const PREFIX = 'review-session:'
const keyOf = (deck: string, day: string, mode: string) => `${PREFIX}${deck}:${day}:${mode}`

function store(): Storage | null {
  try {
    return typeof sessionStorage === 'undefined' ? null : sessionStorage
  } catch {
    return null
  }
}

export function loadSession(deck: string, day: string, mode: string): SavedSession | null {
  const s = store()
  if (!s) return null
  try {
    // Drop sessions left over from earlier days.
    for (let i = s.length - 1; i >= 0; i--) {
      const k = s.key(i)
      if (k?.startsWith(`${PREFIX}${deck}:`) && !k.startsWith(`${PREFIX}${deck}:${day}:`)) s.removeItem(k)
    }
    const raw = s.getItem(keyOf(deck, day, mode))
    if (!raw) return null
    const v = JSON.parse(raw) as SavedSession
    if (!Array.isArray(v.queue) || typeof v.index !== 'number' || v.index >= v.queue.length) return null
    return v
  } catch {
    return null
  }
}

export function saveSession(deck: string, day: string, mode: string, v: SavedSession) {
  try {
    store()?.setItem(keyOf(deck, day, mode), JSON.stringify(v))
  } catch {
    /* storage full or unavailable: the session just won't survive a reload */
  }
}

export function clearSession(deck: string, day: string, mode: string) {
  try {
    store()?.removeItem(keyOf(deck, day, mode))
  } catch {
    /* ignore */
  }
}
