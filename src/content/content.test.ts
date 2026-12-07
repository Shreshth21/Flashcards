import { describe, expect, it } from 'vitest'
import catalog from '../../content/neetcode150/catalog.json'
import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import type { ProblemContent } from './types'

const dir = join(__dirname, '../../content/neetcode150/problems')
const files = readdirSync(dir).filter((f) => f.endsWith('.json'))
const slugs = new Set(catalog.problems.map((p) => p.slug))

describe('catalog', () => {
  it('has 150 unique problems and category counts that add up', () => {
    expect(slugs.size).toBe(150)
    for (const c of catalog.categories) expect(catalog.problems.filter((p) => p.category === c.id)).toHaveLength(c.count)
  })
})

describe.each(files)('%s', (file) => {
  const c = JSON.parse(readFileSync(join(dir, file), 'utf8')) as ProblemContent
  it('matches a catalog slug and its file name', () => {
    expect(slugs.has(c.slug)).toBe(true)
    expect(file).toBe(`${c.slug}.json`)
  })
  it('has the required fields', () => {
    expect(c.summary.length).toBeGreaterThan(20)
    expect(c.examples.length).toBeGreaterThan(0)
    expect(c.pattern.names.length).toBeGreaterThan(0)
    expect(c.tags.length).toBeGreaterThan(0)
  })
  it('has approaches with exactly one optimal', () => {
    expect(c.approaches.length).toBeGreaterThan(0)
    expect(c.approaches.filter((a) => a.optimal)).toHaveLength(1)
    for (const a of c.approaches) {
      expect(a.pseudocode.length).toBeGreaterThan(0)
      expect(a.java.length).toBeGreaterThan(0)
      expect(['notes', 'added']).toContain(a.source)
    }
  })
})
