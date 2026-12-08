import { useEffect, useState } from 'react'
import { problems as index } from 'virtual:content-index'
import catalogJson from '../../content/neetcode150/catalog.json'
import type { Approach, CatalogEntry, Category, Problem, ProblemContent } from './types'

export const DECK = 'neetcode150'

/** Write-ups load on demand (one chunk each) so the app starts fast; the service worker keeps them all offline. */
const loaders = import.meta.glob<ProblemContent>('../../content/neetcode150/problems/*.json', { import: 'default' })
const loaderBySlug = new Map(Object.entries(loaders).map(([path, load]) => [path.split('/').pop()!.replace(/\.json$/, ''), load]))

const cache = new Map<string, ProblemContent>()
const pending = new Map<string, Promise<ProblemContent | undefined>>()

/** The write-up for a problem, or undefined if it has none. Cached after the first load. */
export function loadProblem(slug: string): Promise<ProblemContent | undefined> {
  const hit = cache.get(slug)
  if (hit) return Promise.resolve(hit)
  const inFlight = pending.get(slug)
  if (inFlight) return inFlight
  const load = loaderBySlug.get(slug)
  if (!load) return Promise.resolve(undefined)
  const p = load().then((c) => {
    cache.set(slug, c)
    pending.delete(slug)
    return c
  })
  pending.set(slug, p)
  return p
}

/** Synchronous access to an already-loaded write-up. */
export const cachedProblem = (slug: string) => cache.get(slug)

/** Start loading write-ups in the background (e.g. today's cards) so they open instantly. */
export function preloadProblems(slugs: Iterable<string>) {
  for (const s of slugs) void loadProblem(s).catch(() => undefined)
}

/** The write-up for `slug`: undefined while loading, null if there is none. */
export function useProblemContent(slug: string | undefined): ProblemContent | null | undefined {
  const [state, setState] = useState<{ slug?: string; content: ProblemContent | null | undefined }>(() => ({
    slug,
    content: slug ? (cache.get(slug) ?? (problemBySlug.get(slug)?.hasContent ? undefined : null)) : null,
  }))
  useEffect(() => {
    if (!slug) return
    let live = true
    loadProblem(slug).then(
      (c) => live && setState({ slug, content: c ?? null }),
      () => live && setState({ slug, content: null }),
    )
    return () => {
      live = false
    }
  }, [slug])
  if (state.slug !== slug) return slug ? (cache.get(slug) ?? (problemBySlug.get(slug)?.hasContent ? undefined : null)) : null
  return state.content
}

export const categories: Category[] = (catalogJson.categories as Category[]).slice().sort((a, b) => a.order - b.order)

export const categoryById = new Map(categories.map((c) => [c.id, c]))

export const problems: Problem[] = (catalogJson.problems as CatalogEntry[])
  .slice()
  .sort((a, b) => a.order - b.order)
  .map((p) => ({
    ...p,
    hasContent: !!index[p.slug],
    tags: index[p.slug]?.tags ?? [],
    leetcodeUrl: `https://leetcode.com/problems/${p.slug}/`,
    videoUrl: `https://www.youtube.com/results?search_query=${encodeURIComponent(`neetcode ${p.title}`)}`,
  }))

export const problemBySlug = new Map(problems.map((p) => [p.slug, p]))

export function optimalApproach(c: ProblemContent): Approach {
  return c.approaches.find((a) => a.optimal) ?? c.approaches[c.approaches.length - 1]
}

export const allTags: string[] = Array.from(new Set(problems.flatMap((p) => p.tags))).sort()

/** Approaches that have a walkthrough, in the write-up's order (worst to best). */
export function walkthroughs(c: ProblemContent): (Approach & { visual: NonNullable<Approach['visual']> })[] {
  return c.approaches.filter((a): a is Approach & { visual: NonNullable<Approach['visual']> } => !!a.visual)
}

export const hasWalkthrough = (c: ProblemContent) => c.approaches.some((a) => a.visual)
