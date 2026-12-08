import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { buildDrill, DEFAULT_DRILL, summariseDrill } from '../data/drill'
import type { ReviewLog } from '../data/types'
import { problems } from './index'
import { patternById, patternGroups, patternOf, patterns, slugsForPattern, type PatternTemplate } from './patterns'

const dir = join(__dirname, '../../content/patterns/templates')

describe('pattern catalogue', () => {
  it('has 20–30 patterns, each in a known group, with valid look-alikes and at least one problem', () => {
    expect(patterns.length).toBeGreaterThanOrEqual(20)
    expect(patterns.length).toBeLessThanOrEqual(30)
    for (const p of patterns) {
      expect(patternGroups).toContain(p.group)
      expect(p.related.length).toBeGreaterThanOrEqual(3)
      for (const r of p.related) expect(patternById.has(r) && r !== p.id).toBe(true)
      const { primary, secondary } = slugsForPattern(p.id)
      expect(primary.length + secondary.length).toBeGreaterThan(0)
      expect(p.count).toBe(primary.length)
    }
  })

  it('files every problem under one primary pattern and an optional different secondary one', () => {
    for (const pr of problems) {
      const m = patternOf(pr.slug)
      expect(m, pr.slug).toBeDefined()
      expect(patternById.has(m!.primary)).toBe(true)
      if (m!.secondary) {
        expect(patternById.has(m!.secondary)).toBe(true)
        expect(m!.secondary).not.toBe(m!.primary)
      }
    }
  })

  it('has a complete template page for every pattern', () => {
    const files = readdirSync(dir).filter((f) => f.endsWith('.json'))
    expect(files.map((f) => f.replace('.json', '')).sort()).toEqual(patterns.map((p) => p.id).sort())
    for (const f of files) {
      const t = JSON.parse(readFileSync(join(dir, f), 'utf8')) as PatternTemplate
      expect(t.when.length).toBeGreaterThan(0)
      expect(t.signals.length).toBeGreaterThan(0)
      expect(t.traps.length).toBeGreaterThan(0)
      expect(t.pseudocode.length).toBeGreaterThan(2)
      expect(t.java.length).toBeGreaterThan(40)
      expect(t.complexity).toBeTruthy()
    }
  })
})

describe('pattern drill', () => {
  it('builds 10 distinct questions, 4 options each, answer included, secondary never offered', () => {
    for (let seed = 1; seed < 20; seed++) {
      const qs = buildDrill(DEFAULT_DRILL, new Set(), seed)
      expect(qs).toHaveLength(10)
      expect(new Set(qs.map((q) => q.slug)).size).toBe(10)
      for (const q of qs) {
        expect(q.options).toHaveLength(4)
        expect(new Set(q.options).size).toBe(4)
        expect(q.options).toContain(q.correct)
        if (q.secondary) expect(q.options).not.toContain(q.secondary)
      }
    }
  })

  it('respects the pool and the focus pattern', () => {
    const solved = new Set(['two-sum', 'valid-anagram', '3sum'])
    expect(buildDrill({ ...DEFAULT_DRILL, pool: 'solved' }, solved, 3).map((q) => q.slug).sort()).toEqual([...solved].sort())
    const cat = buildDrill({ ...DEFAULT_DRILL, pool: 'category', category: 'trees' }, solved, 3)
    expect(cat.every((q) => problems.find((p) => p.slug === q.slug)?.category === 'trees')).toBe(true)
    const focus = buildDrill(DEFAULT_DRILL, solved, 5, 'sliding-window')
    expect(focus.filter((q) => q.correct === 'sliding-window').length).toBeGreaterThanOrEqual(3)
    expect(focus.some((q) => q.correct !== 'sliding-window')).toBe(true)
  })

  it('summarises accuracy, sessions, most missed and slowest patterns', () => {
    const l = (id: string, ok: boolean, expected: string, ms: number, s = 'a'): ReviewLog => ({
      id, deck: 'drill:patterns', slug: id, rating: ok ? 'good' : 'again', reviewedAt: Number(id.slice(1)), day: '', durationMs: ms, sessionId: s, expected,
    })
    const s = summariseDrill([l('x1', true, 'dp-1d', 9000), l('x2', false, 'dp-1d', 30000), l('x3', true, 'hashing', 2000, 'b'), l('x4', false, 'greedy', 5000, 'b'), l('x5', false, 'greedy', 4000, 'b')])
    expect(s.correct).toBe(2)
    expect(s.sessions.map((x) => [x.id, x.correct, x.total])).toEqual([['a', 1, 2], ['b', 1, 3]])
    expect(s.missed.map((m) => m.id)).toEqual(['greedy', 'dp-1d'])
    expect(s.slowest[0].id).toBe('dp-1d')
  })

  it('leaves answers given with the title shown out of accuracy, but counts them', () => {
    const l = (id: string, ok: boolean, expected: string, ms: number): ReviewLog => ({
      id, deck: 'drill:patterns', slug: id, rating: ok ? 'good' : 'again', reviewedAt: Number(id.slice(1)), day: '', durationMs: ms, sessionId: 'a', expected,
    })
    const shown = { ...l('y1', true, 'hashing', 1000), titleShown: true }
    const s = summariseDrill([l('x1', false, 'dp-1d', 9000), shown])
    expect(s.answers).toBe(1)
    expect(s.correct).toBe(0)
    expect(s.titleShown).toBe(1)
  })
})
