import catalogJson from '../../content/neetcode150/catalog.json'
import type { Approach, CatalogEntry, Category, Problem, ProblemContent } from './types'

export const DECK = 'neetcode150'

const contentFiles = import.meta.glob<ProblemContent>('../../content/neetcode150/problems/*.json', {
  eager: true,
  import: 'default',
})

const contentBySlug = new Map<string, ProblemContent>()
for (const c of Object.values(contentFiles)) contentBySlug.set(c.slug, c)

export const categories: Category[] = (catalogJson.categories as Category[]).slice().sort((a, b) => a.order - b.order)

export const categoryById = new Map(categories.map((c) => [c.id, c]))

export const problems: Problem[] = (catalogJson.problems as CatalogEntry[])
  .slice()
  .sort((a, b) => a.order - b.order)
  .map((p) => ({
    ...p,
    content: contentBySlug.get(p.slug),
    leetcodeUrl: `https://leetcode.com/problems/${p.slug}/`,
    videoUrl: `https://www.youtube.com/results?search_query=${encodeURIComponent(`neetcode ${p.title}`)}`,
  }))

export const problemBySlug = new Map(problems.map((p) => [p.slug, p]))

export function optimalApproach(c: ProblemContent): Approach {
  return c.approaches.find((a) => a.optimal) ?? c.approaches[c.approaches.length - 1]
}

export const allTags: string[] = Array.from(
  new Set(problems.flatMap((p) => p.content?.tags ?? [])),
).sort()

/** Approaches that have a walkthrough, in the write-up's order (worst to best). */
export function walkthroughs(c: ProblemContent): (Approach & { visual: NonNullable<Approach['visual']> })[] {
  return c.approaches.filter((a): a is Approach & { visual: NonNullable<Approach['visual']> } => !!a.visual)
}

export const hasWalkthrough = (c: ProblemContent) => c.approaches.some((a) => a.visual)
