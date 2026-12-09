import 'fake-indexeddb/auto'
import { beforeEach, describe, expect, it } from 'vitest'
import { problems } from '../content'
import { SD_DECK, sd } from '../content/sd'
import { markSolved, markSolvedBulk, resetAll, saveSettings } from './actions'
import { computeForecast, computePacing } from './forecast'
import { markChapterRead } from './sd'

const NOW = new Date('2026-12-08T10:00:00').getTime()
const withContent = problems.filter((p) => p.hasContent).map((p) => p.slug)

beforeEach(async () => {
  await resetAll()
})

describe('forecast', () => {
  it('covers 100 imported problems in weeks, faster with more new cards, and quickly', async () => {
    await markSolvedBulk(withContent.slice(0, 100), NOW, 'import')
    const t = performance.now()
    const slow = await computeForecast('neetcode150', NOW)
    const ms = performance.now() - t
    expect(slow.mine.count).toBe(100)
    expect(slow.mine.days).toBeGreaterThan(20)
    expect(slow.mine.days).toBeLessThan(90)
    expect(slow.all.count).toBe(withContent.length)
    expect(slow.all.days!).toBeGreaterThanOrEqual(slow.mine.days!)
    expect(ms).toBeLessThan(1500)
    await saveSettings({ catchUp: true, catchUpNewPerDay: 3 })
    const fast = await computeForecast('neetcode150', NOW)
    expect(fast.mine.days!).toBeLessThan(slow.mine.days!)
  })

  it('is 0 with nothing solved, and handles a few hand-solved problems', async () => {
    expect((await computeForecast('neetcode150', NOW)).mine.days).toBe(0)
    await markSolved('two-sum', 'solo', NOW)
    await markSolved('valid-anagram', 'hint', NOW)
    const f = await computeForecast('neetcode150', NOW)
    expect(f.mine.days).toBeGreaterThan(0)
    expect(f.mine.days).toBeLessThan(10)
  })

  it('works for System Design', async () => {
    await markChapterRead('consistent-hashing', sd, NOW)
    const f = await computeForecast(SD_DECK, NOW)
    expect(f.mine.count).toBeGreaterThan(5)
    expect(f.mine.days).toBeGreaterThan(0)
    expect(f.all.days).not.toBeNull()
  })
})

describe('goal pacing', () => {
  it('finds limits that finish 100 imports by a goal date, and they really do', async () => {
    await markSolvedBulk(withContent.slice(0, 100), NOW, 'import')
    const t = performance.now()
    const p = await computePacing('neetcode150', '2027-01-15', NOW)
    const ms = performance.now() - t
    expect(p.daysLeft).toBe(39)
    expect(p.mine.needed).not.toBeNull()
    expect(p.all.needed).not.toBeNull()
    // The whole list needs at least as much as your own cards.
    expect(p.all.needed!.cardsPerDay).toBeGreaterThanOrEqual(p.mine.needed!.cardsPerDay)
    // Using the suggested numbers puts you on track.
    await saveSettings({ cardsPerDay: p.mine.needed!.cardsPerDay, newPerDay: p.mine.needed!.newPerDay })
    const f = await computeForecast('neetcode150', NOW)
    expect(f.mine.days!).toBeLessThanOrEqual(p.daysLeft)
    expect(ms).toBeLessThan(15000)
  })

  it('says when the date has passed, and when you are already on track', async () => {
    await markSolved('two-sum', 'solo', NOW)
    expect((await computePacing('neetcode150', '2026-12-01', NOW)).daysLeft).toBeLessThan(1)
    const p = await computePacing('neetcode150', '2027-03-01', NOW)
    expect(p.mine.onTrack).toBe(true)
  })
})
