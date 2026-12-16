/** One-minute recap per DSA category (content/neetcode150/overviews.json). */
import overviewsJson from '../../content/neetcode150/overviews.json'
import { problems } from './index'
import { patternById, patternOf, type PatternInfo } from './patterns'

export interface TopicOverview {
  intro: string
  /** Operation → cost. */
  costs: string[][]
  remember: string[]
  /** Points taken from the owner's handwritten notes (corrected where needed). */
  notes?: string[]
  /** What it's for → Java. */
  java?: string[][]
}

export const overviews = overviewsJson as Record<string, TopicOverview>

/** Whole minutes to read it, at about 180 words a minute. */
export function readMinutes(o: TopicOverview): number {
  const text = [o.intro, ...o.costs.flat(), ...o.remember, ...(o.notes ?? []), ...(o.java ?? []).flat()].join(' ')
  return Math.max(1, Math.round(text.split(/\s+/).length / 180))
}

/** The patterns a category's problems are filed under, most used first. */
export function patternsForCategory(id: string): PatternInfo[] {
  const count = new Map<string, number>()
  for (const p of problems) {
    const primary = p.category === id ? patternOf(p.slug)?.primary : undefined
    if (primary) count.set(primary, (count.get(primary) ?? 0) + 1)
  }
  return [...count].sort((a, b) => b[1] - a[1]).map(([pid]) => patternById.get(pid)!)
}
