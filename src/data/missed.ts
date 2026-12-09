/*
 * "Missed this week" on Revise: the cards rated Again in the last 7 days (today and the six days
 * before), most recent miss first. A card leaves the list 7 days after its latest Again.
 */
import { problemBySlug } from '../content'
import { chapterDeckOf } from '../content/chapterDecks'
import { addDays } from '../srs/day'
import type { ReviewLog } from './types'

export interface Miss {
  slug: string
  /** Day of the latest Again rating (YYYY-MM-DD). */
  day: string
  /** Time of that rating, for ordering misses on the same day. */
  at: number
}

/** Every card rated Again from `today - 6` to today, one entry per card at its latest Again, newest first. */
export function missedThisWeek(reviews: ReviewLog[], today: string): Miss[] {
  const weekAgo = addDays(today, -6)
  const latest = new Map<string, Miss>()
  for (const r of reviews) {
    if (r.rating !== 'again' || r.day < weekAgo || r.day > today) continue
    const seen = latest.get(r.slug)
    if (!seen || r.reviewedAt > seen.at) latest.set(r.slug, { slug: r.slug, day: r.day, at: r.reviewedAt })
  }
  return [...latest.values()].sort((a, b) => b.at - a.at)
}

/** Whole days from `day` to `today` (both YYYY-MM-DD). */
export function daysBetween(day: string, today: string): number {
  const [y1, m1, d1] = day.split('-').map(Number)
  const [y2, m2, d2] = today.split('-').map(Number)
  return Math.round((Date.UTC(y2, m2 - 1, d2) - Date.UTC(y1, m1 - 1, d1)) / 86_400_000)
}

/** "today", "yesterday" or "N days ago". */
export function daysAgoLabel(day: string, today: string): string {
  const n = daysBetween(day, today)
  return n <= 0 ? 'today' : n === 1 ? 'yesterday' : `${n} days ago`
}

/** Whether a missed slug still names a card in the deck (content can be renamed or removed). */
export function missedKnown(slug: string, deck: string): boolean {
  const cd = chapterDeckOf(deck)
  return cd ? cd.cardBySlug.has(slug) : problemBySlug.has(slug)
}

/** Title of a missed card: the problem title (DSA) or the card's question (HLD, LLD). */
export function missedTitle(slug: string, deck: string): string {
  const cd = chapterDeckOf(deck)
  if (!cd) return problemBySlug.get(slug)?.title ?? slug
  return cd.cardBySlug.get(slug)?.q ?? slug
}

/** Where a missed card opens: its problem page, or its chapter's cards. */
export function missedLink(slug: string, deck: string): string {
  const cd = chapterDeckOf(deck)
  return cd ? cd.chapterPath(cd.cardBySlug.get(slug)?.chapter.slug ?? '', 'cards') : `/p/${slug}`
}
