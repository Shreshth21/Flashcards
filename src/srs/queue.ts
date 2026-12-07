import type { CardState, SessionOrder } from '../data/types'
import { DAY_MS, hash } from './day'
import { retrievability } from './scheduler'

export interface PlanInput {
  /** Solved cards that have written content (only these can be reviewed). */
  cards: CardState[]
  now: number
  /** Timestamp when "today" ends. Anything due before this counts as due today. */
  endOfToday: number
  cardsPerDay: number
  newPerDay: number
  /** Slugs to leave out (e.g. already reviewed today, or already in the plan). */
  exclude?: Set<string>
}

const isNew = (c: CardState) => c.lastRating === undefined

/** Review priority: Again first, then most overdue relative to interval, then least likely remembered. */
export function byPriority(now: number) {
  return (a: CardState, b: CardState) => {
    const aa = a.lastRating === 'again' ? 0 : 1
    const ba = b.lastRating === 'again' ? 0 : 1
    if (aa !== ba) return aa - ba
    const overdue = (c: CardState) => (now - c.fsrs!.due) / (Math.max(1, c.fsrs!.scheduled_days) * DAY_MS)
    const d = overdue(b) - overdue(a)
    if (Math.abs(d) > 1e-9) return d
    return retrievability(a.fsrs!, now) - retrievability(b.fsrs!, now)
  }
}

/** Pick which cards make today's list. */
export function buildPlan(input: PlanInput): string[] {
  const { cards, now, endOfToday, cardsPerDay, newPerDay, exclude } = input
  const due = cards.filter((c) => c.solved && c.fsrs && c.fsrs.due < endOfToday && !exclude?.has(c.slug))
  const fresh = due.filter(isNew).sort((a, b) => (a.solvedAt ?? 0) - (b.solvedAt ?? 0) || a.slug.localeCompare(b.slug))
  const reviews = due.filter((c) => !isNew(c)).sort(byPriority(now))

  const cap = Math.max(0, cardsPerDay)
  const takeNew = Math.min(fresh.length, Math.max(0, newPerDay), cap)
  const picked = fresh.slice(0, takeNew)
  picked.push(...reviews.slice(0, cap - picked.length))
  // Not enough reviews due: give the spare slots to more new cards.
  if (picked.length < cap) picked.push(...fresh.slice(takeNew, takeNew + (cap - picked.length)))
  return picked.map((c) => c.slug)
}

function seededShuffle<T>(arr: T[], seed: number): T[] {
  const out = arr.slice()
  let s = seed || 1
  for (let i = out.length - 1; i > 0; i--) {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0
    const j = s % (i + 1)
    ;[out[i], out[j]] = [out[j], out[i]]
  }
  return out
}

/**
 * Order a session. Priority decides *which* cards; this decides the sequence.
 * warmup: two wins first, alternate weak/strong, finish on a win.
 */
export function orderSession(slugs: string[], cards: Map<string, CardState>, mode: SessionOrder, now: number, seed = 1): string[] {
  const list = slugs.map((s) => cards.get(s)).filter((c): c is CardState => !!c && !!c.fsrs)
  if (mode === 'shuffle') return seededShuffle(list, seed).map((c) => c.slug)
  const sorted = list.slice().sort(byPriority(now))
  if (mode === 'weakest') return sorted.map((c) => c.slug)

  const strong = sorted.filter((c) => c.lastRating === 'good' || c.lastRating === 'easy').reverse() // strongest first
  const fresh = sorted.filter(isNew)
  const weak = sorted.filter((c) => c.lastRating === 'again' || c.lastRating === 'hard')
  const easyPool = [...strong, ...fresh]

  // Each weak card needs a strong card after it (to separate weak cards and to finish on a win).
  // Whatever strong cards are left over open the session, up to 2; at least 1 if there are any.
  let openers = Math.min(2, Math.max(0, easyPool.length - weak.length))
  if (openers === 0 && easyPool.length > 0) openers = 1
  const out: CardState[] = easyPool.splice(0, openers)
  while (weak.length) {
    out.push(weak.shift()!)
    if (easyPool.length) out.push(easyPool.shift()!)
  }
  out.push(...easyPool)
  return out.map((c) => c.slug)
}

/** Spread first reviews for a batch of newly marked problems across days, `perDay` at a time. */
export function spreadDays(slugs: string[], perDay: number): Map<string, number> {
  const shuffled = slugs.slice().sort((a, b) => hash(a) - hash(b))
  const out = new Map<string, number>()
  shuffled.forEach((s, i) => out.set(s, Math.floor(i / Math.max(1, perDay))))
  return out
}
