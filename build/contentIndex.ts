/**
 * Vite plugin: `virtual:content-index`, a small summary of all content built from the JSON files
 * at build time. Lists and scheduling use it, so the full write-ups and diagrams can be loaded
 * on demand instead of shipping in the main bundle.
 */
import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import type { Plugin } from 'vite'

const ID = 'virtual:content-index'
const RESOLVED = '\0' + ID

export function contentIndex(root: string): Plugin {
  const problemsDir = join(root, 'content/neetcode150/problems')
  const chaptersDir = join(root, 'content/system-design/chapters')
  const lldDir = join(root, 'content/lld/chapters')
  const techDir = join(root, 'content/tech/chapters')
  return {
    name: 'content-index',
    resolveId: (id) => (id === ID ? RESOLVED : undefined),
    load(id) {
      if (id !== RESOLVED) return
      const problems: Record<string, { tags: string[] }> = {}
      for (const f of readdirSync(problemsDir).filter((f) => f.endsWith('.json'))) {
        const path = join(problemsDir, f)
        this.addWatchFile(path)
        const d = JSON.parse(readFileSync(path, 'utf8'))
        problems[d.slug] = { tags: d.tags ?? [] }
      }
      const readChapters = (dir: string) => {
        type Card = { id: string; q: string; tags?: string[]; companies?: string[] }
        const out: Record<string, { blurb: string; readMinutes: number; cards: Card[]; hasDesign: boolean; hasAsk?: boolean; usedIn?: { chapter: string; note: string }[] }> = {}
        for (const f of readdirSync(dir).filter((f) => f.endsWith('.json'))) {
          const path = join(dir, f)
          this.addWatchFile(path)
          const d = JSON.parse(readFileSync(path, 'utf8'))
          out[d.slug] = {
            blurb: d.blurb,
            readMinutes: d.readMinutes,
            // Tech cards keep their tags, for the Browse filter and the focus setting.
            cards: d.cards.map((c: Card) => ({ id: c.id, q: c.q, ...(c.tags?.length ? { tags: c.tags } : {}), ...(c.companies?.length ? { companies: c.companies } : {}) })),
            hasDesign: !!d.design,
            ...(d.askFirst?.length ? { hasAsk: true } : {}),
            ...(d.usedIn ? { usedIn: d.usedIn } : {}),
          }
        }
        return out
      }
      const chapters = readChapters(chaptersDir)
      const lld = readChapters(lldDir)
      const tech = readChapters(techDir)
      return `export const problems = ${JSON.stringify(problems)};\nexport const chapters = ${JSON.stringify(chapters)};\nexport const lld = ${JSON.stringify(lld)};\nexport const tech = ${JSON.stringify(tech)};`
    },
  }
}
