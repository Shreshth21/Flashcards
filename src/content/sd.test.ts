import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import catalog from '../../content/system-design/catalog.json'
import type { ChapterContent } from './sd'

const dir = join(__dirname, '../../content/system-design/chapters')
const files = readdirSync(dir).filter((f) => f.endsWith('.json'))
const KINDS = ['array', 'map', 'stack', 'list', 'tree', 'grid', 'text', 'graph', 'intervals', 'ring', 'boxes']

describe('system design catalog', () => {
  it('lists chapters in book order with unique slugs', () => {
    const nums = catalog.chapters.map((c) => c.number)
    expect([...nums].sort((a, b) => a - b)).toEqual(nums)
    expect(new Set(catalog.chapters.map((c) => c.slug)).size).toBe(catalog.chapters.length)
  })
  it('has a content file for every chapter', () => {
    for (const c of catalog.chapters) expect(files).toContain(`${c.slug}.json`)
  })
})

describe.each(files)('%s', (file) => {
  const c = JSON.parse(readFileSync(join(dir, file), 'utf8')) as ChapterContent
  const entry = catalog.chapters.find((e) => e.slug === c.slug)!
  it('matches its catalog entry', () => {
    expect(file).toBe(`${c.slug}.json`)
    expect(c.title).toBe(entry.title)
    expect(c.kind).toBe(entry.kind)
  })
  it('has a recap and cards', () => {
    expect(c.recap.length).toBeGreaterThanOrEqual(3)
    for (const s of c.recap) expect((s.body?.length ?? 0) + (s.bullets?.length ?? 0)).toBeGreaterThan(0)
    expect(c.cards.length).toBeGreaterThanOrEqual(5)
    const ids = c.cards.map((k) => k.id)
    expect(new Set(ids).size).toBe(ids.length)
    for (const k of c.cards) {
      expect(k.id).toMatch(/^c\d\d$/)
      expect(k.q.length).toBeGreaterThan(10)
      expect(k.a.length).toBeGreaterThan(10)
    }
  })
  it('only design chapters have a design card, with stages', () => {
    if (c.kind === 'design') {
      expect(c.design?.stages.length).toBeGreaterThanOrEqual(3)
      for (const s of c.design!.stages) expect(s.prompt.length).toBeGreaterThan(5)
    } else expect(c.design).toBeUndefined()
  })
  it('has well-formed diagrams that cards and stages point to', () => {
    const ids = new Set(c.diagrams.map((d) => d.id))
    expect(ids.size).toBeGreaterThan(0)
    for (const k of c.cards) if (k.diagram) expect(ids.has(k.diagram)).toBe(true)
    for (const s of c.design?.stages ?? []) if (s.diagram) expect(ids.has(s.diagram)).toBe(true)
    for (const d of c.diagrams) {
      expect(d.visual.steps.length).toBeGreaterThan(2)
      for (const st of d.visual.steps) {
        expect(st.caption.length).toBeGreaterThan(3)
        for (const p of st.panels) expect(KINDS).toContain(p.kind)
      }
    }
  })
})
