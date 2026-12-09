import 'fake-indexeddb/auto'
import { beforeEach, describe, expect, it } from 'vitest'
import { DECK } from '../content'
import { SD_DECK, sd } from '../content/sd'
import { getCard, markSolved, recordReview, resetAll, todaysPlan } from './actions'
import { db } from './db'
import { DRILL_DECK, practiceDeck, recordDrillAnswer, recordPractice } from './practice'
import { buildPracticeQueue, weakGroups } from './practiceSets'
import { markChapterRead } from './sd'

const NOW = new Date('2026-12-08T10:00:00').getTime()
const DAY = 86_400_000

beforeEach(async () => {
  await resetAll()
})

describe('extra practice never touches the schedule', () => {
  it('a practice rating leaves the card, today’s plan and the deck’s review log as they were', async () => {
    await markSolved('two-sum', 'solo', NOW - 5 * DAY)
    const before = await getCard('two-sum')
    const plan = await todaysPlan(NOW)
    await recordPractice('two-sum', 'again', 1000, 's1', DECK, 'random', NOW)
    expect(await getCard('two-sum')).toEqual(before)
    const after = await todaysPlan(NOW)
    expect(after.slugs).toEqual(plan.slugs)
    expect(after.done.size).toBe(0)
    expect(await db.reviews.where('deck').equals(DECK).count()).toBe(0)
    const logs = await db.reviews.where('deck').equals(practiceDeck(DECK)).toArray()
    expect(logs).toHaveLength(1)
    expect(logs[0]).toMatchObject({ slug: 'two-sum', rating: 'again', mode: 'random' })
  })

  it('drill answers are logged as good/again with the picked and expected pattern', async () => {
    await recordDrillAnswer({ slug: 'two-sum', answer: 'hashing', expected: 'hashing', durationMs: 4000, sessionId: 'd', now: NOW })
    await recordDrillAnswer({ slug: '3sum', answer: 'timeout', expected: 'two-pointers', durationMs: 30000, sessionId: 'd', now: NOW })
    const rows = await db.reviews.where('deck').equals(DRILL_DECK).toArray()
    expect(rows.map((r) => r.rating).sort()).toEqual(['again', 'good'])
    expect(rows.find((r) => r.slug === '3sum')).toMatchObject({ answer: 'timeout', expected: 'two-pointers' })
  })
})

describe('practice queues', () => {
  it('weak spots come from lapses and Again/Hard (scheduled or practice), grouped by pattern', async () => {
    for (const s of ['two-sum', 'valid-anagram', '3sum', 'binary-search']) await markSolved(s, 'solo', NOW - 10 * DAY)
    await recordReview('3sum', 'again', 1000, 'x', NOW - 2 * DAY)
    await recordPractice('two-sum', 'hard', 1000, 'y', DECK, 'random', NOW - DAY)
    const q = await buildPracticeQueue(DECK, 'weak', 10, {}, 1, NOW)
    expect(q).toEqual(['3sum', 'two-sum'])
    const g = await weakGroups(DECK, NOW)
    expect(g.groups.map((x) => x.id).sort()).toEqual(['hashing', 'two-pointers'])
  })

  it('random and interview respect size and filters; SD interview uses design cards', async () => {
    for (const s of ['two-sum', 'valid-anagram', 'group-anagrams', '3sum', 'trapping-rain-water', 'binary-search']) await markSolved(s, 'solo', NOW - 10 * DAY)
    const r = await buildPracticeQueue(DECK, 'random', 3, {}, 5, NOW)
    expect(r).toHaveLength(3)
    const hashing = await buildPracticeQueue(DECK, 'random', 10, { pattern: 'hashing' }, 5, NOW)
    expect(hashing.sort()).toEqual(['group-anagrams', 'two-sum', 'valid-anagram'])
    const iv = await buildPracticeQueue(DECK, 'interview', 3, {}, 5, NOW)
    expect(iv).toHaveLength(3)
    expect(iv.slice(0, 2).every((s) => ['group-anagrams', '3sum', 'trapping-rain-water'].includes(s))).toBe(true)
    await markChapterRead('url-shortener', sd, NOW)
    await markChapterRead('consistent-hashing', sd, NOW)
    expect(await buildPracticeQueue(SD_DECK, 'interview', 5, {}, 1, NOW)).toEqual(['url-shortener/design'])
    expect((await buildPracticeQueue(SD_DECK, 'random', 50, { chapter: 'consistent-hashing' }, 1, NOW)).every((s) => s.startsWith('consistent-hashing/'))).toBe(true)
  })
})
