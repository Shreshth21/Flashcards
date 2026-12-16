import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import catalog from '../../content/tech/catalog.json'
import type { ChapterContent } from './chapterDeck'
import { COMPANIES, TECH_GROUPS, VERSION_TAGS, inFocus, tech } from './tech'

const dir = join(__dirname, '../../content/tech/chapters')
const files = readdirSync(dir).filter((f) => f.endsWith('.json'))
const chapters = files.map((f) => JSON.parse(readFileSync(join(dir, f), 'utf8')) as ChapterContent & { group: string })
const companyIds: string[] = COMPANIES.map((c) => c.id)

describe('Tech content', () => {
  it('lists every topic once, in Browse order, each with a file', () => {
    expect(new Set(catalog.chapters.map((c) => c.slug)).size).toBe(catalog.chapters.length)
    const groupOrder = catalog.chapters.map((c) => TECH_GROUPS.indexOf(c.group))
    expect(groupOrder.every((g) => g >= 0)).toBe(true)
    expect([...groupOrder].sort((a, b) => a - b)).toEqual(groupOrder)
    expect(files.sort()).toEqual(catalog.chapters.map((c) => `${c.slug}.json`).sort())
  })

  it('stays concise: about 350 cards', () => {
    const total = chapters.reduce((n, c) => n + c.cards.length, 0)
    expect(total).toBeGreaterThanOrEqual(340)
    expect(total).toBeLessThanOrEqual(360)
    expect(tech.cards).toHaveLength(total)
  })

  it('gives every topic an overview, a cheat sheet and cards', () => {
    for (const c of chapters) {
      const entry = catalog.chapters.find((e) => e.slug === c.slug)!
      expect(c.title, c.slug).toBe(entry.title)
      expect(c.group, c.slug).toBe(entry.group)
      expect(c.recap.length, c.slug).toBeGreaterThanOrEqual(2)
      expect(c.cheat?.length ?? 0, c.slug).toBeGreaterThanOrEqual(5)
      expect(c.cards.length, c.slug).toBeGreaterThanOrEqual(3)
      expect(new Set(c.cards.map((k) => k.id)).size, c.slug).toBe(c.cards.length)
    }
  })

  it('tags every card with at least one company type and only known version tags', () => {
    for (const c of chapters)
      for (const k of c.cards) {
        expect(k.companies?.length, `${c.slug}/${k.id}`).toBeGreaterThan(0)
        for (const co of k.companies ?? []) expect(companyIds, `${c.slug}/${k.id}`).toContain(co)
        for (const t of k.tags ?? []) expect(VERSION_TAGS, `${c.slug}/${k.id}`).toContain(t)
        if (k.code) expect(['java', 'sql', 'ts']).toContain(k.code.lang)
        expect(k.q.length).toBeGreaterThan(0)
        expect(k.a.length).toBeGreaterThan(0)
      }
  })

  it('keeps the tags in the build-time index, for filters and the focus setting', () => {
    const ref = tech.cardBySlug.get('java-concurrency/c01')!
    expect(ref.companies?.length).toBeGreaterThan(0)
    const fintech = tech.cards.filter((c) => inFocus(c, 'fintech'))
    expect(fintech.length).toBeGreaterThan(0)
    expect(fintech.length).toBeLessThan(tech.cards.length)
    expect(tech.cards.filter((c) => inFocus(c, 'all'))).toHaveLength(tech.cards.length)
  })
})
