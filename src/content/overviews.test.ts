import { describe, expect, it } from 'vitest'
import { categories } from './index'
import { overviews, patternsForCategory, readMinutes } from './overviews'

describe('category overviews', () => {
  it('covers every category, and nothing else', () => {
    expect(Object.keys(overviews).sort()).toEqual(categories.map((c) => c.id).sort())
  })

  it.each(categories.map((c) => c.id))('%s is short and complete', (id) => {
    const o = overviews[id]
    expect(o.intro.length).toBeLessThanOrEqual(170)
    expect(o.costs.length).toBeGreaterThanOrEqual(2)
    expect(o.remember.length).toBeGreaterThanOrEqual(4)
    for (const b of [...o.remember, ...(o.notes ?? [])]) expect(b.length).toBeLessThanOrEqual(150)
    for (const row of [...o.costs, ...(o.java ?? [])]) expect(row).toHaveLength(2)
    expect(readMinutes(o)).toBeLessThanOrEqual(2)
    expect(patternsForCategory(id).length).toBeGreaterThan(0)
  })
})
