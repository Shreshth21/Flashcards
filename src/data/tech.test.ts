import 'fake-indexeddb/auto'
import { beforeEach, describe, expect, it } from 'vitest'
import { TECH_DECK, inFocus, tech } from '../content/tech'
import { extendPlan, limitsFor, resetAll, saveSettings, getSettings, todaysPlan } from './actions'
import { db } from './db'
import { markChapterRead } from './sd'

const NOW = new Date('2026-12-14T10:00:00').getTime()

beforeEach(async () => {
  await resetAll()
})

describe('tech deck', () => {
  it('defaults to 3 cards a day, at least 1 new', async () => {
    expect(limitsFor(await getSettings(), TECH_DECK)).toEqual({ cardsPerDay: 3, newPerDay: 1 })
  })

  it('marking a topic read adds its cards, and the plan uses the Tech limit', async () => {
    await markChapterRead('java-concurrency', tech, NOW)
    await markChapterRead('spring-boot', tech, NOW)
    const rows = await db.cards.where('deck').equals(TECH_DECK).toArray()
    expect(rows.filter((r) => r.fsrs)).toHaveLength(20 + 6)
    const plan = await todaysPlan(NOW, TECH_DECK)
    expect(plan.slugs).toHaveLength(3)
  })

  it('the daily plan only picks cards in the focus company type', async () => {
    await markChapterRead('java-concurrency', tech, NOW)
    await markChapterRead('spring-boot', tech, NOW)
    await saveSettings({ techFocus: 'service', techCardsPerDay: 30, techNewPerDay: 30 })
    const plan = await todaysPlan(NOW, TECH_DECK)
    expect(plan.slugs.length).toBeGreaterThan(0)
    expect(plan.slugs.every((s) => inFocus(tech.cardBySlug.get(s), 'service'))).toBe(true)
    // Fintech-only concurrency cards are left out, not lost.
    const left = tech.cards.filter((c) => c.chapter.slug === 'java-concurrency' && !inFocus(c, 'service'))
    expect(left.length).toBeGreaterThan(0)
    expect(plan.slugs.some((s) => left.some((c) => c.slug === s))).toBe(false)
    expect(await extendPlan(5, NOW, TECH_DECK)).toEqual([])
    // Back to all: tomorrow's (rebuilt) plan can use them again.
    await saveSettings({ techFocus: 'all' })
    const all = await todaysPlan(NOW, TECH_DECK)
    expect(all.slugs.some((s) => left.some((c) => c.slug === s))).toBe(true)
  })
})
