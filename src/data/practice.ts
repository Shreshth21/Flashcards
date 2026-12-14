/**
 * Extra practice that must not touch the spaced-repetition schedule.
 *
 * Practice ratings (Weak spots / Random / Interview revision) and pattern-drill answers are stored
 * as ordinary review-log rows under their own decks, so they sync exactly like reviews (no server
 * change) but never count towards a deck's plan, streak or recall:
 *   practice:<deck>   self-ratings from non-default revision modes
 *   drill:patterns    pattern-drill answers (rating good = correct, again = wrong or timed out)
 *   drill:estimation  estimation-drill answers, one row per number asked
 *                     (slug `<type>:<ask>`; rating good = within 2×, hard = within 10×, again = further off)
 */
import { dayKey } from '../srs/day'
import { getSettings } from './actions'
import { emitLocalChange } from './changes'
import { db } from './db'
import type { RatingName, ReviewLog } from './types'

export const practiceDeck = (deck: string) => `practice:${deck}`
export const DRILL_DECK = 'drill:patterns'
export const ESTIMATE_DECK = 'drill:estimation'
export const LLD_DRILL_DECK = 'drill:lld'

export type ReviseMode = 'weak' | 'random' | 'interview'
export const REVISE_MODES: { id: ReviseMode; label: string }[] = [
  { id: 'weak', label: 'Weak spots' },
  { id: 'random', label: 'Random' },
  { id: 'interview', label: 'Interview' },
]
export const modeLabel = (m: ReviseMode, filter?: string) => [REVISE_MODES.find((x) => x.id === m)?.label, filter].filter(Boolean).join(' · ')

/** Where a practice session for `deck` lives, with its query. */
export function practiceUrl(deck: string, mode: ReviseMode, n: number, filter: { pattern?: string; chapter?: string } = {}) {
  const q = new URLSearchParams({ mode, n: String(n) })
  if (filter.pattern) q.set('pattern', filter.pattern)
  if (filter.chapter) q.set('chapter', filter.chapter)
  return `${deck === 'system-design' ? '/review/sd' : deck === 'lld' ? '/review/lld' : deck === 'tech' ? '/review/tech' : '/review'}?${q}`
}

export const isReviseMode = (m: string | null): m is ReviseMode => m === 'weak' || m === 'random' || m === 'interview'

async function addLog(row: Omit<ReviewLog, 'id' | 'day'>) {
  const settings = await getSettings()
  await db.reviews.add({ ...row, id: crypto.randomUUID(), day: dayKey(row.reviewedAt, settings.dayStartHour) })
  emitLocalChange()
}

/** A self-rating from a practice session. Card schedules are left untouched. */
export function recordPractice(slug: string, rating: RatingName, durationMs: number, sessionId: string, deck: string, mode: ReviseMode, now = Date.now()) {
  return addLog({ deck: practiceDeck(deck), slug, rating, reviewedAt: now, durationMs, sessionId, mode })
}

/** One pattern-drill answer. `answer` is the pattern picked, or 'timeout'. */
export function recordDrillAnswer(a: { slug: string; answer: string; expected: string; durationMs: number; sessionId: string; titleShown?: boolean; now?: number }) {
  return addLog({
    deck: DRILL_DECK,
    slug: a.slug,
    rating: a.answer === a.expected ? 'good' : 'again',
    reviewedAt: a.now ?? Date.now(),
    durationMs: a.durationMs,
    sessionId: a.sessionId,
    mode: 'pattern-drill',
    answer: a.answer,
    expected: a.expected,
    ...(a.titleShown ? { titleShown: true } : {}),
  })
}

/** One LLD-drill answer: `answer` and `expected` are pattern or principle slugs. */
export function recordLldAnswer(a: { id: string; answer: string; expected: string; durationMs: number; sessionId: string; now?: number }) {
  return addLog({
    deck: LLD_DRILL_DECK,
    slug: a.id,
    rating: a.answer === a.expected ? 'good' : 'again',
    reviewedAt: a.now ?? Date.now(),
    durationMs: a.durationMs,
    sessionId: a.sessionId,
    mode: 'lld-drill',
    answer: a.answer,
    expected: a.expected,
  })
}

/** One estimation-drill answer (one of the numbers a question asks for). */
export function recordEstimate(a: { type: string; ask: string; grade: 'green' | 'amber' | 'red'; value: number; expected: number; durationMs: number; sessionId: string; now?: number }) {
  return addLog({
    deck: ESTIMATE_DECK,
    slug: `${a.type}:${a.ask}`,
    rating: a.grade === 'green' ? 'good' : a.grade === 'amber' ? 'hard' : 'again',
    reviewedAt: a.now ?? Date.now(),
    durationMs: a.durationMs,
    sessionId: a.sessionId,
    mode: 'estimation',
    answer: String(a.value),
    expected: String(a.expected),
  })
}

/** Session size for practice modes, remembered per device. */
const SIZE_KEY = 'practice-size'
export const SIZES = [5, 10, 20] as const
export function loadSize(): number {
  try {
    const v = Number(localStorage.getItem(SIZE_KEY))
    return (SIZES as readonly number[]).includes(v) ? v : 10
  } catch {
    return 10
  }
}
export function saveSize(n: number) {
  try {
    localStorage.setItem(SIZE_KEY, String(n))
  } catch {
    /* ignore */
  }
}
