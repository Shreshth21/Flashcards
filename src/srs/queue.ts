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
  /** How to order new cards. Without it they go oldest-marked first (enough when only the count matters). */
  newOrder?: NewCardContext
}

export type Difficulty = 'Easy' | 'Medium' | 'Hard'

export interface NewCardContext {
  /** What the card is about, for spreading: category and pattern for DSA, the chapter for the other decks. */
  topicsOf: (slug: string) => string[]
  difficultyOf?: (slug: string) => Difficulty | undefined
  /** How often you miss cards like this one (0..1). Higher goes first. */
  weaknessOf?: (slug: string) => number
  /** Changes the tie-break order from day to day, deterministically. Without it ties keep the order cards were marked in. */
  seed?: number
}

/** A topic sits out this many new cards after it comes up, whenever there are other topics to pick from. */
export const TOPIC_GAP = 5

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
 * Order cards so neighbouring ones are about different things. Each pick goes to the topic that:
 * 1. doesn't put two Hards in a row,
 * 2. hasn't come up in the last TOPIC_GAP cards (if all have, the one seen longest ago),
 * 3. you miss most often,
 * 4. you've seen the fewest cards of,
 * then by the day's tie-break. `seen` (cards already reviewed, oldest first) carries the rotation across days.
 * Cards of one topic keep the order they come in. Stops after `limit` cards.
 */
export function spreadByTopic(list: CardState[], ctx: NewCardContext, seen: string[], limit = list.length): CardState[] {
  const groups = new Map<string, { topics: string[]; cards: CardState[]; next: number; tie: number }>()
  for (const c of list) {
    const topics = ctx.topicsOf(c.slug)
    const id = topics.join('|')
    const g = groups.get(id)
    if (g) g.cards.push(c)
    else groups.set(id, { topics, cards: [c], next: 0, tie: ctx.seed === undefined ? groups.size : hash(`${id}:${ctx.seed}`) })
  }
  const count = new Map<string, number>()
  const lastAt = new Map<string, number>()
  let at = 0
  const note = (topics: string[]) => {
    for (const t of topics) {
      count.set(t, (count.get(t) ?? 0) + 1)
      lastAt.set(t, at)
    }
    at++
  }
  for (const slug of seen) note(ctx.topicsOf(slug))

  const isHard = (c: CardState) => ctx.difficultyOf?.(c.slug) === 'Hard'
  const out: CardState[] = []
  const total = Math.min(limit, list.length)
  while (out.length < total) {
    const afterHard = out.length > 0 && isHard(out[out.length - 1])
    let best: { g: { topics: string[]; cards: CardState[]; next: number }; rank: number[] } | undefined
    for (const g of groups.values()) {
      const c = g.cards[g.next]
      if (!c) continue
      const last = Math.max(...g.topics.map((t) => lastAt.get(t) ?? -Infinity))
      const rank = [
        afterHard && isHard(c) ? 1 : 0,
        Math.max(0, TOPIC_GAP + 1 - (at - last)),
        -(ctx.weaknessOf?.(c.slug) ?? 0),
        g.topics.reduce((n, t) => n + (count.get(t) ?? 0), 0),
        g.tie,
      ]
      if (!best || isLower(rank, best.rank)) best = { g, rank }
    }
    const { g } = best!
    out.push(g.cards[g.next++])
    note(g.topics)
  }
  return out
}

function isLower(a: number[], b: number[]): boolean {
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] < b[i]
  return false
}

/**
 * Order new cards:
 * 1. problems you marked solved yourself (DSA), earliest first review due first, so they're reviewed on time;
 * 2. then everything else (the imported backlog, or cards of read chapters), spread across topics.
 */
export function orderNewCards(fresh: CardState[], ctx: NewCardContext, seen: string[] = [], limit = fresh.length, stamps = findBulkStamps(fresh)): CardState[] {
  const tie = (c: CardState) => (ctx.seed === undefined ? 0 : hash(`${c.slug}:${ctx.seed}`))
  const isOwn = (c: CardState) => c.solveQuality !== undefined && !isBacklogCard(c, stamps)
  const own = fresh.filter(isOwn).sort((a, b) => a.fsrs!.due - b.fsrs!.due || (b.solvedAt ?? 0) - (a.solvedAt ?? 0) || tie(a) - tie(b))
  const rank = { Easy: 0, Medium: 1, Hard: 2 }
  const level = (c: CardState) => rank[ctx.difficultyOf?.(c.slug) ?? 'Medium']
  // Inside a topic: easier first, so a weak pattern starts with something you can win. Chapters keep their card order.
  const rest = fresh
    .filter((c) => !isOwn(c))
    .sort((a, b) => level(a) - level(b) || tie(a) - tie(b) || (a.solvedAt ?? 0) - (b.solvedAt ?? 0) || a.slug.localeCompare(b.slug))
  return [...own, ...spreadByTopic(rest, ctx, [...seen, ...own.map((c) => c.slug)], Math.max(0, limit - own.length))]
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

/** What you've already seen, oldest first, then cards already on today's list but not reviewed yet. */
function seenOrder(cards: CardState[], exclude?: Set<string>): string[] {
  const reviewed = cards.filter((c) => !isNew(c)).sort((a, b) => (a.fsrs?.last_review ?? 0) - (b.fsrs?.last_review ?? 0))
  const planned = exclude ? cards.filter((c) => isNew(c) && exclude.has(c.slug)) : []
  return [...reviewed, ...planned].map((c) => c.slug)
}

/** Pick which cards make today's list. */
export function buildPlan(input: PlanInput): string[] {
  const { cards, now, endOfToday, cardsPerDay, newPerDay, exclude, newOrder } = input
  // Imported and bulk-marked problems may start on any day: their due dates only space out the queue,
  // and waiting for them would leave a day's picks to chance instead of spreading them across topics.
  const stamps = findBulkStamps(cards)
  const waiting = (c: CardState) => isNew(c) && isBacklogCard(c, stamps)
  const due = cards.filter((c) => c.solved && c.fsrs && (c.fsrs.due < endOfToday || waiting(c)) && !exclude?.has(c.slug))
  const cap = Math.max(0, cardsPerDay)
  const newDue = due.filter(isNew)
  const fresh = newOrder
    ? orderNewCards(newDue, newOrder, seenOrder(cards, exclude), cap, stamps)
    : newDue.sort((a, b) => (a.solvedAt ?? 0) - (b.solvedAt ?? 0) || a.slug.localeCompare(b.slug))
  const reviews = due.filter((c) => !isNew(c)).sort(byPriority(now))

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
