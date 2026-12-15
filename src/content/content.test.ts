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
  it('has 1–4 short edge cases that do not repeat a pitfall', () => {
    expect(c.edgeCases.length).toBeGreaterThan(0)
    expect(c.edgeCases.length).toBeLessThanOrEqual(4)
    for (const e of c.edgeCases) {
      expect(e.name.length).toBeGreaterThan(0)
      expect(e.why.length).toBeGreaterThan(0)
      expect(e.io).toContain('→')
      expect(e.io.length).toBeLessThanOrEqual(45)
      expect(c.pitfalls).not.toContain(e.why)
    }
    expect(new Set(c.edgeCases.map((e) => e.name)).size).toBe(c.edgeCases.length)
  })
  it('has well-formed walkthroughs on its approaches', () => {
    expect((c as unknown as { visual?: unknown }).visual).toBeUndefined()
    const visuals = c.approaches.filter((a) => a.visual)
    expect(visuals.length).toBeGreaterThan(0)
    const kinds = ['array', 'map', 'stack', 'list', 'tree', 'grid', 'text', 'graph', 'intervals']
    for (const a of visuals) {
      expect(a.visual!.input.length).toBeGreaterThan(0)
      expect(a.visual!.steps.length).toBeGreaterThan(1)
      for (const s of a.visual!.steps) {
        expect(s.caption.length).toBeGreaterThan(3)
        expect(s.panels.length).toBeGreaterThan(0)
        for (const p of s.panels) expect(kinds).toContain(p.kind)
      }
    }
  })
  it('has a well-formed example diagram where the input is structural', () => {
    const structural = ['linked-list', 'trees', 'graphs', 'advanced-graphs', 'intervals']
    const entry = catalog.problems.find((p) => p.slug === c.slug)!
    const d = c.exampleDiagram
    const exempt = ['find-the-duplicate-number', 'lru-cache', 'word-ladder', 'alien-dictionary']
    if (structural.includes(entry.category) && !exempt.includes(c.slug)) expect(d).toBeDefined()
    if (!d) return
    const kinds = ['list', 'tree', 'grid', 'text', 'graph', 'intervals']
    expect(d.panels.length).toBeGreaterThan(0)
    for (const p of d.panels) expect(kinds).toContain(p.kind)
    expect(d.panels.some((p) => p.kind !== 'text')).toBe(true)
    if (d.caption) expect(d.caption.length).toBeGreaterThan(3)
  })
  it('has approaches with exactly one optimal', () => {
    expect(c.approaches.length).toBeGreaterThan(0)
    expect(c.approaches.filter((a) => a.optimal)).toHaveLength(1)
    for (const a of c.approaches) {
      expect(a.pseudocode.length).toBeGreaterThan(0)
      expect(a.java.length).toBeGreaterThan(0)
      expect(['notes', 'added']).toContain(a.source)
      expect(['you', 'claude']).toContain(a.codeBy)
      if (a.codeBy === 'claude') expect(a.fixes).toBeUndefined()
      if (a.source === 'added') expect(a.codeBy).toBe('claude')
      for (const f of a.fixes ?? []) expect(f.length).toBeGreaterThan(10)
    }
  })
})
