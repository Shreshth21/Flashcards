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
        const out: Record<string, { blurb: string; readMinutes: number; cards: { id: string; q: string }[]; hasDesign: boolean; hasAsk?: boolean; usedIn?: { chapter: string; note: string }[] }> = {}
        for (const f of readdirSync(dir).filter((f) => f.endsWith('.json'))) {
          const path = join(dir, f)
          this.addWatchFile(path)
          const d = JSON.parse(readFileSync(path, 'utf8'))
          out[d.slug] = {
            blurb: d.blurb,
            readMinutes: d.readMinutes,
            cards: d.cards.map((c: { id: string; q: string }) => ({ id: c.id, q: c.q })),
            hasDesign: !!d.design,
            ...(d.askFirst?.length ? { hasAsk: true } : {}),
            ...(d.usedIn ? { usedIn: d.usedIn } : {}),
          }
        }
        return out
      }
      const chapters = readChapters(chaptersDir)
      const lld = readChapters(lldDir)
      return `export const problems = ${JSON.stringify(problems)};\nexport const chapters = ${JSON.stringify(chapters)};\nexport const lld = ${JSON.stringify(lld)};`
    },
  }
}
