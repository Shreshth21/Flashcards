/*
 * "Couldn't recall this week": the cards rated Again or Hard in the last 7 days, most misses first.
 * It used to be a Stats card; it is kept here for the Revise screen to reuse.
 */
import { problemBySlug } from '../content'
import { sdCardBySlug } from '../content/sd'
import { addDays } from '../srs/day'
import type { ReviewLog } from './types'

const recalled = (r: ReviewLog) => r.rating === 'good' || r.rating === 'easy'

/** [slug, misses] for every card missed (Again or Hard) from `today - 6` to today, most misses first. */
export function missedThisWeek(reviews: ReviewLog[], today: string): [string, number][] {
  const weekAgo = addDays(today, -6)
  const counts = new Map<string, number>()
  for (const r of reviews) if (r.day >= weekAgo && !recalled(r)) counts.set(r.slug, (counts.get(r.slug) ?? 0) + 1)
  return [...counts].sort((a, b) => b[1] - a[1])
}

/** Title of a missed card: the problem title (DSA) or the card's question (System Design). */
export function missedTitle(slug: string, sd: boolean): string {
  if (!sd) return problemBySlug.get(slug)?.title ?? slug
  return sdCardBySlug.get(slug)?.q ?? slug
}

/** Where a missed card opens: its problem's algorithm tab, or its chapter's cards. */
export function missedLink(slug: string, sd: boolean): string {
  return sd ? `/sd/${sdCardBySlug.get(slug)?.chapter.slug}?tab=cards` : `/p/${slug}?tab=algorithm`
}

/** A review session with exactly these cards, weakest first. */
export function missedReviewLink(missed: [string, number][], sd: boolean): string {
  return `${sd ? '/review/sd' : '/review'}?slugs=${missed.map(([s]) => s).join(',')}`
}
