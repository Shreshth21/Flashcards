import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import catalog from '../../content/system-design/catalog.json'
import type { ChapterContent } from './sd'

const dir = join(__dirname, '../../content/system-design/chapters')
const files = readdirSync(dir).filter((f) => f.endsWith('.json'))
const KINDS = ['array', 'map', 'stack', 'list', 'tree', 'grid', 'text', 'graph', 'intervals', 'ring', 'flow']

describe('system design catalog', () => {
  it('lists chapters in book order with unique slugs', () => {
    const nums = catalog.chapters.map((c) => c.number)
    expect([...nums].sort((a, b) => a - b)).toEqual(nums)
    expect(new Set(catalog.chapters.map((c) => c.slug)).size).toBe(catalog.chapters.length)
  })
  it('has the twenty-seven building blocks after the book chapters', () => {
    const blocks = catalog.chapters.filter((c) => c.kind === 'block')
    expect(blocks.length).toBe(27)
    const lastBook = Math.max(...catalog.chapters.filter((c) => c.kind !== 'block').map((c) => c.number))
    for (const b of blocks) expect(b.number).toBeGreaterThan(lastBook)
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
    const block = c.kind === 'block'
    expect(c.recap.length).toBeGreaterThanOrEqual(block ? 2 : 3)
    for (const s of c.recap) expect((s.body?.length ?? 0) + (s.bullets?.length ?? 0)).toBeGreaterThan(0)
    if (block) {
      expect(c.cards.length).toBeGreaterThanOrEqual(3)
      expect(c.cards.length).toBeLessThanOrEqual(6)
    } else expect(c.cards.length).toBeGreaterThanOrEqual(5)
    const ids = c.cards.map((k) => k.id)
    expect(new Set(ids).size).toBe(ids.length)
    for (const k of c.cards) {
      expect(k.id).toMatch(/^c\d\d$/)
      expect(k.q.length).toBeGreaterThan(10)
      expect(k.a.length).toBeGreaterThan(10)
      if (k.followUp) {
        expect(Object.keys(k.followUp).sort()).toEqual(['a', 'q'])
        expect(k.followUp.q.length).toBeGreaterThan(10)
        expect(k.followUp.q.length).toBeLessThanOrEqual(70)
        expect(k.followUp.a.length).toBeGreaterThan(20)
        expect(k.followUp.a.length).toBeLessThanOrEqual(200)
        expect(k.followUp.q + k.followUp.a).not.toMatch(/<[a-z/]/i)
      }
    }
  })
  it('credits adapted content with a source link', () => {
    if (!c.credit) return
    expect(c.kind).toBe('block')
    expect(c.credit.text).toBe('Adapted from system-design-mastery (MIT)')
    expect(c.credit.url).toBe('https://github.com/mannietech15/system-design-mastery')
    // Adapted text never points at the source's chapters, demos or code.
    const all = JSON.stringify([c.recap, c.cards])
    expect(all).not.toMatch(/\b(chapter|demo|ch\.?\s?\d|\.py\b|\.go\b|line \d)/i)
  })
  it('building blocks (and only they) list the book chapters that use them', () => {
    if (c.kind !== 'block') return expect(c.usedIn).toBeUndefined()
    expect(c.slug).toMatch(/^block-/)
    expect(entry.number).toBeGreaterThan(100)
    // Original blocks are each used by 3+ chapters; adapted ones only where they genuinely apply (may be none).
    expect(c.usedIn!.length).toBeGreaterThanOrEqual(c.credit ? 0 : 3)
    const seen = new Set<string>()
    for (const u of c.usedIn!) {
      const target = catalog.chapters.find((e) => e.slug === u.chapter)
      expect(target, u.chapter).toBeTruthy()
      expect(target!.kind).not.toBe('block')
      expect(seen.has(u.chapter)).toBe(false)
      seen.add(u.chapter)
      expect(u.note.length).toBeGreaterThan(10)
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
  it('flow diagrams show exactly one numbered hop per player step', () => {
    for (const d of c.diagrams) {
      const flows = d.visual.steps.map((st) => st.panels.find((p) => p.kind === 'flow'))
      if (!flows.some(Boolean)) continue
      // Architecture overviews (no hops at all) are static pictures, not numbered flows.
      if (flows.every((f) => !f || (f.kind === 'flow' && f.hops.length === 0))) continue
      flows.forEach((f, i) => {
        expect(f, `${d.id} step ${i}`).toBeTruthy()
        if (f?.kind !== 'flow') return
        expect(f.current).toBe(i)
        expect(f.hops.map((h) => h.n)).toEqual(f.hops.map((_, j) => j + 1))
        const ids = new Set(f.nodes.map((n) => n.id))
        for (const h of f.hops) expect(ids.has(h.from) && ids.has(h.to)).toBe(true)
        if (i > 0) expect(st(d, i)).toMatch(new RegExp(`^${i} · `))
      })
      expect(flows.length - 1).toBe((flows[0] as { hops: unknown[] }).hops.length)
    }
  })
})

const st = (d: ChapterContent['diagrams'][number], i: number) => d.visual.steps[i].caption
