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
  /** How to order new cards (DSA). Without it new cards go oldest-solved first (System Design: chapter order). */
  newOrder?: NewCardContext
}

export type Difficulty = 'Easy' | 'Medium' | 'Hard'

export interface NewCardContext {
  patternOf: (slug: string) => string | undefined
  difficultyOf: (slug: string) => Difficulty | undefined
  /** Pattern → how often you miss it (0..1). Higher goes first. */
  weakness: Map<string, number>
  /** solvedAt stamps shared by a bulk batch (for older cards that don't record their source). */
  bulkStamps: Set<number>
  /** Changes the tie-break order from day to day, deterministically. */
  seed: number
}

/** Bulk-marked or imported and never reviewed in the app yet. */
export function isBacklogCard(c: CardState, bulkStamps: Set<number>): boolean {
  if (c.source) return c.source !== 'app'
  return c.solveQuality === 'solo' && c.solvedAt !== undefined && bulkStamps.has(c.solvedAt)
}

/** solvedAt stamps shared by 20+ never-reviewed 'solo' cards: those came from one bulk mark or import. */
export function findBulkStamps(cards: CardState[]): Set<number> {
  const counts = new Map<number, number>()
  for (const c of cards) {
    if (c.source || c.solvedAt === undefined || c.solveQuality !== 'solo' || c.lastRating !== undefined) continue
    counts.set(c.solvedAt, (counts.get(c.solvedAt) ?? 0) + 1)
  }
  return new Set([...counts].filter(([, n]) => n >= 20).map(([t]) => t))
}

/**
 * Order new cards (DSA):
 * 1. problems you marked solved yourself, earliest first review due first, so they're reviewed on time;
 * 2. then the bulk/imported backlog: weakest patterns first, one pattern at a time in rotation,
 *    no two Hards in a row when it can be avoided. Ties break by a per-day hash, never by name.
 */
export function orderNewCards(fresh: CardState[], ctx: NewCardContext): CardState[] {
  const tie = (c: CardState) => hash(`${c.slug}:${ctx.seed}`)
  const own = fresh
    .filter((c) => !isBacklogCard(c, ctx.bulkStamps))
    .sort((a, b) => a.fsrs!.due - b.fsrs!.due || (b.solvedAt ?? 0) - (a.solvedAt ?? 0) || tie(a) - tie(b))
  const backlog = fresh.filter((c) => isBacklogCard(c, ctx.bulkStamps))

  const groups = new Map<string, CardState[]>()
  for (const c of backlog) {
    const p = ctx.patternOf(c.slug) ?? 'other'
    if (!groups.has(p)) groups.set(p, [])
    groups.get(p)!.push(c)
  }
  const rank = { Easy: 0, Medium: 1, Hard: 2 }
  for (const list of groups.values()) {
    // Inside a pattern: easier first, so a weak pattern starts with something you can win.
    list.sort((a, b) => (rank[ctx.difficultyOf(a.slug) ?? 'Medium'] - rank[ctx.difficultyOf(b.slug) ?? 'Medium']) || tie(a) - tie(b))
  }
  const order = [...groups.keys()].sort(
    (a, b) => (ctx.weakness.get(b) ?? 0) - (ctx.weakness.get(a) ?? 0) || hash(`${a}:${ctx.seed}`) - hash(`${b}:${ctx.seed}`),
  )
  const rotated: CardState[] = []
  for (let round = 0; rotated.length < backlog.length; round++) {
    for (const p of order) {
      const c = groups.get(p)![round]
      if (c) rotated.push(c)
    }
  }
  // Avoid back-to-back Hards: pull the next non-Hard forward.
  const isHard = (c: CardState) => ctx.difficultyOf(c.slug) === 'Hard'
  for (let i = 1; i < rotated.length; i++) {
    if (isHard(rotated[i]) && isHard(rotated[i - 1])) {
      const j = rotated.findIndex((c, k) => k > i && !isHard(c))
      if (j > 0) rotated.splice(i, 0, rotated.splice(j, 1)[0])
    }
  }
  return [...own, ...rotated]
}

export const isNew = (c: CardState) => c.lastRating === undefined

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
  const { cards, now, endOfToday, cardsPerDay, newPerDay, exclude, newOrder } = input
  const due = cards.filter((c) => c.solved && c.fsrs && c.fsrs.due < endOfToday && !exclude?.has(c.slug))
  const newDue = due.filter(isNew)
  const fresh = newOrder
    ? orderNewCards(newDue, newOrder)
    : newDue.sort((a, b) => (a.solvedAt ?? 0) - (b.solvedAt ?? 0) || a.slug.localeCompare(b.slug))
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
