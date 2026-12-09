import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import catalog from '../../content/lld/catalog.json'
import drill from '../../content/lld/drill.json'
import { LLD_GROUPS } from './lld'

const dir = join(__dirname, '../../content/lld/chapters')
const bySlug = new Map(catalog.chapters.map((c) => [c.slug, c]))
const files = readdirSync(dir).filter((f) => f.endsWith('.json'))
const chapters = files.map((f) => JSON.parse(readFileSync(join(dir, f), 'utf8')))

describe('LLD content', () => {
  it('lists twenty problems (Easy, Medium, Hard) before the patterns, with unique slugs', () => {
    const problems = catalog.chapters.filter((c) => c.kind !== 'block')
    expect(problems).toHaveLength(20)
    expect(problems.every((p) => ['easy', 'medium', 'hard'].includes(p.difficulty ?? ''))).toBe(true)
    expect(new Set(catalog.chapters.map((c) => c.slug)).size).toBe(catalog.chapters.length)
    const blocks = catalog.chapters.filter((c) => c.kind === 'block')
    expect(blocks.every((b) => b.number > 100 && LLD_GROUPS.includes(b.group ?? ''))).toBe(true)
  })

  it('has a write-up only for catalog entries, with matching title and kind', () => {
    for (const c of chapters) {
      const entry = bySlug.get(c.slug)
      expect(entry, c.slug).toBeDefined()
      expect(c.title).toBe(entry!.title)
      expect(c.kind).toBe(entry!.kind)
      expect(new Set(c.cards.map((k: { id: string }) => k.id)).size).toBe(c.cards.length)
      const diagrams = new Set(c.diagrams.map((d: { id: string }) => d.id))
      for (const k of c.cards) if (k.diagram) expect(diagrams.has(k.diagram), `${c.slug}/${k.id}`).toBe(true)
      for (const u of c.usedIn ?? []) expect(bySlug.get(u.chapter)?.kind, u.chapter).toBe('design')
    }
  })

  it('gives Parking lot its questions, diagrams and a runnable solution with key files', () => {
    const p = chapters.find((c) => c.slug === 'parking-lot')
    expect(p.askFirst.length).toBeGreaterThanOrEqual(4)
    expect(p.askFirst.every((a: { q: string; why: string }) => a.q && a.why)).toBe(true)
    expect(p.code.files.some((f: { path: string }) => f.path === 'Main.java')).toBe(true)
    expect(p.code.files.filter((f: { key?: boolean }) => f.key).length).toBe(3)
    expect(p.diagrams.some((d: { visual: { steps: { panels: { kind: string }[] }[] } }) => d.visual.steps[0].panels[0].kind === 'classes')).toBe(true)
  })

  it('gives every problem a runnable Java solution with three key files', () => {
    for (const c of chapters.filter((x) => x.kind === 'design')) {
      expect(c.code?.language, c.slug).toBe('Java')
      expect(c.code.run, c.slug).toMatch(/java -cp out \w+\.Main$/)
      expect(c.code.files.some((f: { path: string }) => f.path === 'Main.java'), c.slug).toBe(true)
      expect(c.code.files.filter((f: { key?: boolean; about?: string }) => f.key && f.about).length, c.slug).toBe(3)
    }
  })

  it('drill questions have one answer among their options, all naming catalog entries', () => {
    for (const q of drill.questions) {
      expect(q.options).toContain(q.answer)
      expect(new Set(q.options).size, q.id).toBe(q.options.length)
      for (const o of q.options) expect(bySlug.has(o), `${q.id}: ${o}`).toBe(true)
      expect(bySlug.get(q.answer)?.kind).toBe('block')
    }
    expect(new Set(drill.questions.map((q) => q.id)).size).toBe(drill.questions.length)
  })
})
