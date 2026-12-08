/** Card selection for the extra revision modes (Weak spots, Random, Interview) and drills. Pure and seedable. */
import type { CardState, ReviewLog } from '../data/types'

const DAY = 86_400_000

/** Small seedable PRNG so a session can be rebuilt identically in tests. */
export function rng(seed: number): () => number {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

export function shuffle<T>(items: readonly T[], rand: () => number): T[] {
  const a = [...items]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

export interface WeakEntry {
  slug: string
  score: number
}

/**
 * Cards worth extra practice, weakest first: forgotten before (lapses), last rated Again/Hard,
 * or rated Again/Hard in the last `windowDays` (scheduled reviews and practice alike).
 */
export function weakCards(cards: CardState[], logs: ReviewLog[], now: number, windowDays = 30): WeakEntry[] {
  const since = now - windowDays * DAY
  const recent = new Map<string, number>()
  for (const l of logs) {
    if (l.reviewedAt < since) continue
    const w = l.rating === 'again' ? 3 : l.rating === 'hard' ? 1.5 : 0
    if (w) recent.set(l.slug, (recent.get(l.slug) ?? 0) + w)
  }
  return cards
    .map((c) => {
      const last = c.lastRating === 'again' ? 3 : c.lastRating === 'hard' ? 1.5 : 0
      return { slug: c.slug, score: (c.fsrs?.lapses ?? 0) * 2 + last + (recent.get(c.slug) ?? 0), stability: c.fsrs?.stability ?? 0 }
    })
    .filter((e) => e.score > 0)
    .sort((a, b) => b.score - a.score || a.stability - b.stability)
    .map(({ slug, score }) => ({ slug, score }))
}

export function pickRandom(slugs: readonly string[], n: number, rand: () => number): string[] {
  return shuffle(slugs, rand).slice(0, n)
}

/**
 * An interview-style set: medium and hard problems spread across as many patterns as possible
 * (round-robin over patterns in random order), topped up with anything else if there are too few.
 */
export function pickInterview(
  slugs: readonly string[],
  n: number,
  info: (slug: string) => { hard: boolean; pattern: string },
  rand: () => number,
): string[] {
  const pool = shuffle(slugs, rand)
  const byPattern = new Map<string, string[]>()
  for (const s of pool) {
    const i = info(s)
    if (!i.hard) continue
    byPattern.set(i.pattern, [...(byPattern.get(i.pattern) ?? []), s])
  }
  const out: string[] = []
  const lanes = shuffle([...byPattern.values()], rand)
  while (out.length < n && lanes.some((l) => l.length)) {
    for (const lane of lanes) {
      const s = lane.shift()
      if (s && out.length < n) out.push(s)
    }
  }
  for (const s of pool) if (out.length < n && !out.includes(s)) out.push(s)
  return out
}

/**
 * Four answer options for a pattern-drill question: the correct pattern plus three plausible
 * distractors (its "related" patterns first, then others). The problem's secondary pattern is
 * never offered, since it would also be a fair answer.
 */
export function drillOptions(
  correct: string,
  secondary: string | undefined,
  related: (id: string) => string[],
  all: readonly string[],
  rand: () => number,
): string[] {
  const banned = new Set([correct, secondary].filter(Boolean) as string[])
  const picks: string[] = []
  for (const r of shuffle(related(correct), rand)) {
    if (picks.length < 3 && !banned.has(r) && !picks.includes(r)) picks.push(r)
  }
  for (const r of shuffle(all, rand)) {
    if (picks.length < 3 && !banned.has(r) && !picks.includes(r)) picks.push(r)
  }
  return shuffle([correct, ...picks], rand)
}
