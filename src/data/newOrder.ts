import { DECK, problemBySlug } from '../content'
import type { ChapterDeck } from '../content/chapterDeck'
import { patternOf } from '../content/patterns'
import { hash } from '../srs/day'
import { findBulkStamps, isBacklogCard, isNew, type NewCardContext } from '../srs/queue'
import type { CardState, ReviewLog, Settings } from './types'

/** Prior weight: a pattern needs a few reviews before its own miss rate outweighs your overall one. */
const PRIOR = 3

/** Pattern → share of reviews you pressed Again on, shrunk towards your overall Again rate. */
export function patternWeakness(reviews: ReviewLog[]): Map<string, number> {
  const per = new Map<string, { again: number; n: number }>()
  let again = 0
  let n = 0
  for (const r of reviews) {
    if ((r.deck ?? DECK) !== DECK) continue
    const p = patternOf(r.slug)?.primary
    if (!p) continue
    const e = per.get(p) ?? { again: 0, n: 0 }
    e.n++
    n++
    if (r.rating === 'again') {
      e.again++
      again++
    }
    per.set(p, e)
  }
  const overall = n ? again / n : 0
  const out = new Map<string, number>()
  for (const [p, e] of per) out.set(p, (e.again + PRIOR * overall) / (e.n + PRIOR))
  return out
}

/** New DSA cards: spread across categories and patterns, the ones you miss most first. */
export function dsaNewOrder(reviews: ReviewLog[], day: string): NewCardContext {
  const weakness = patternWeakness(reviews)
  // Patterns you haven't reviewed yet count as average, not as your strongest.
  const dsa = reviews.filter((r) => (r.deck ?? DECK) === DECK)
  const average = dsa.length ? dsa.filter((r) => r.rating === 'again').length / dsa.length : 0
  return {
    topicsOf: (slug) => [`category:${problemBySlug.get(slug)?.category}`, `pattern:${patternOf(slug)?.primary}`],
    difficultyOf: (slug) => problemBySlug.get(slug)?.difficulty,
    weaknessOf: (slug) => weakness.get(patternOf(slug)?.primary ?? '') ?? average,
    seed: hash(day),
  }
}

/** New HLD, LLD and Tech cards: spread across the chapters, problems or topics you've marked, each in its own card order. */
export const chapterNewOrder = (deck: ChapterDeck): NewCardContext => ({
  topicsOf: (slug) => [deck.cardBySlug.get(slug)?.chapter.slug ?? slug],
})

/** Imported/bulk-marked problems still waiting for their first review. */
export function backlogCount(cards: CardState[]): number {
  const stamps = findBulkStamps(cards)
  return cards.filter((c) => c.solved && c.fsrs && isNew(c) && isBacklogCard(c, stamps)).length
}

/** New cards allowed per day for DSA, with catch-up applied. */
export function effectiveNewPerDay(settings: Settings, backlog: number): number {
  return settings.catchUp && backlog > 0 ? Math.max(settings.newPerDay, settings.catchUpNewPerDay) : settings.newPerDay
}
