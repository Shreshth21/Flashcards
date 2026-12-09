import { describe, expect, it } from 'vitest'
import catalog from '../../content/system-design/catalog.json'
import { availableTypes, buildSession, fmtBytes, fmtRate, grade, parseNumber, TYPES, type Ask } from './engine'

const rand = (seed: number) => {
  let s = seed
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0
    return s / 2 ** 32
  }
}

describe('estimation generators', () => {
  it('every type produces sane questions whose own answers grade green', () => {
    for (const t of TYPES) {
      for (let i = 1; i <= 40; i++) {
        const q = t.make(rand(i * 7919))
        expect(q.type).toBe(t.id)
        expect(q.facts.length).toBeGreaterThan(0)
        expect(q.asks.length).toBeGreaterThan(0)
        expect(q.asks.length).toBeLessThanOrEqual(3)
        expect(q.steps.length).toBeGreaterThan(0)
        for (const a of q.asks) {
          expect(Number.isFinite(a.answer) && a.answer > 0, `${t.id}.${a.key}`).toBe(true)
          expect(grade(a, a.answer).grade).toBe('green')
        }
        for (const s of q.steps) expect(s).not.toMatch(/NaN|undefined|Infinity/)
      }
    }
  })

  it('a quick ÷10⁵ instead of ÷86,400 still counts as correct', () => {
    const q = TYPES.find((t) => t.id === 'qps')!.make(rand(3))
    const a = q.asks[0]
    expect(grade(a, a.answer * (86_400 / 1e5)).grade).toBe('green')
  })

  it('url code length is graded exactly', () => {
    const q = TYPES.find((t) => t.id === 'url-code')!.make(rand(11))
    const len = q.asks.find((a) => a.key === 'length')!
    expect(62 ** len.answer).toBeGreaterThanOrEqual(q.asks[0].answer)
    expect(62 ** (len.answer - 1)).toBeLessThan(q.asks[0].answer)
    expect(grade(len, len.answer + 1).grade).toBe('amber')
    expect(grade(len, len.answer + 2).grade).toBe('red')
  })

  it('chapter types unlock only when their chapter is read', () => {
    const general = availableTypes(new Set())
    expect(general.every((t) => !t.chapter)).toBe(true)
    const withChat = availableTypes(new Set(['chat-system']))
    expect(withChat.some((t) => t.id === 'chat')).toBe(true)
    expect(withChat.some((t) => t.id === 'video')).toBe(false)
  })

  it('every Volume 2 chapter has an estimation question', () => {
    const v2 = catalog.chapters.filter((c) => c.number >= 16 && c.number <= 28).map((c) => c.slug)
    expect(v2).toHaveLength(13)
    for (const slug of v2) expect(TYPES.some((t) => t.chapter === slug), slug).toBe(true)
  })

  it('a session has five questions without repeating a type when enough are available', () => {
    const qs = buildSession(new Set(), 42)
    expect(qs).toHaveLength(5)
    expect(new Set(qs.map((q) => q.type)).size).toBe(5)
  })
})

describe('grading', () => {
  const ask: Ask = { key: 'x', label: 'x', kind: 'rate', answer: 50_000, factors: [{ value: 3, hint: 'peak factor' }] }
  it('green within 2×, amber within 10×, red beyond', () => {
    expect(grade(ask, 90_000).grade).toBe('green')
    expect(grade(ask, 26_000).grade).toBe('green')
    expect(grade(ask, 200_000).grade).toBe('amber')
    expect(grade(ask, 6_000).grade).toBe('amber')
    expect(grade(ask, 50_000_000).grade).toBe('red')
    expect(grade(ask, 0).grade).toBe('red')
  })
  it('explains common slips', () => {
    expect(grade(ask, 50_000_000).hint).toMatch(/1000/)
    expect(grade(ask, 50_000 * 86_400).hint).toMatch(/per day vs per second/)
    expect(grade(ask, 150_000).hint).toMatch(/peak factor/)
    const bytes: Ask = { key: 'b', label: 'b', kind: 'bandwidth', answer: 1e9 }
    expect(grade(bytes, 8e9).hint).toMatch(/bits vs bytes/)
    const plain: Ask = { key: 'c', label: 'c', kind: 'count', answer: 1e6 }
    expect(grade(plain, 8e6).hint).toBeUndefined()
  })
  it('reads numbers people type', () => {
    expect(parseNumber('1,500')).toBe(1500)
    expect(parseNumber(' 2.5 ')).toBe(2.5)
    expect(parseNumber('2e5')).toBe(200000)
    expect(Number.isNaN(parseNumber(''))).toBe(true)
    expect(Number.isNaN(parseNumber('abc'))).toBe(true)
  })
  it('formats', () => {
    expect(fmtRate(57_870)).toBe('57.9K/s')
    expect(fmtBytes(2_000)).toBe('2 KB')
    expect(fmtBytes(3.65e15)).toBe('3.65 PB')
  })
})
