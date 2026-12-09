import 'fake-indexeddb/auto'
import { beforeEach, describe, expect, it } from 'vitest'
import { DECK } from '../content'
import { SD_DECK, cardsOf, chapterBySlug, sd } from '../content/sd'
import { getSettings, markSolved, recordReview, resetAll, reviewableCards, todaysPlan } from './actions'
import { db } from './db'
import { addMissingChapterCards, markChapterRead, unmarkChapterRead } from './sd'

const NOW = new Date('2026-12-08T10:00:00').getTime()
const ch = chapterBySlug.get('consistent-hashing')!

beforeEach(async () => {
  await resetAll()
})

describe('system design deck', () => {
  it('marking a chapter read adds one new card per concept and design card', async () => {
    await markChapterRead('url-shortener', sd, NOW)
    const rows = await db.cards.where('deck').equals(SD_DECK).toArray()
    const own = cardsOf(chapterBySlug.get('url-shortener')!)
    expect(rows.find((r) => r.slug === 'url-shortener')?.solved).toBe(true)
    expect(rows.find((r) => r.slug === 'url-shortener')?.fsrs).toBeUndefined()
    expect((await reviewableCards(SD_DECK)).map((c) => c.slug).sort()).toEqual(own.map((c) => c.slug).sort())
    expect(own.at(-1)?.slug).toBe('url-shortener/design')
    // Design chapters start with the "Ask first" card.
    expect(own[0]?.slug).toBe('url-shortener/ask')
  })

  it('adds cards that arrived after a chapter was read (e.g. a new Ask first card)', async () => {
    await markChapterRead('url-shortener', sd, NOW)
    await db.cards.delete(`${SD_DECK}:url-shortener/ask`)
    expect(await addMissingChapterCards(NOW + 1)).toBe(1)
    expect((await db.cards.get(`${SD_DECK}:url-shortener/ask`))?.fsrs).toBeDefined()
    expect(await addMissingChapterCards(NOW + 2)).toBe(0)
  })

  it('builds its own daily plan with its own limit, without touching the DSA plan', async () => {
    await markChapterRead('consistent-hashing', sd, NOW)
    await markSolved('two-sum', 'solo', NOW - 5 * 86_400_000)
    const s = await getSettings()
    const sdPlan = await todaysPlan(NOW, SD_DECK)
    expect(sdPlan.slugs).toHaveLength(s.sdCardsPerDay)
    expect(sdPlan.slugs.every((x) => x.startsWith('consistent-hashing/'))).toBe(true)
    expect(sdPlan.slugs[0]).toBe('consistent-hashing/c01')
    const dsa = await todaysPlan(NOW, DECK)
    expect(dsa.slugs.every((x) => !x.includes('/'))).toBe(true)
  })

  it('a System Design review counts only toward its own deck', async () => {
    await markChapterRead('consistent-hashing', sd, NOW)
    const first = cardsOf(ch)[0].slug
    await recordReview(first, 'good', 1000, 's', NOW + 1000, SD_DECK)
    const r = await db.reviews.toArray()
    expect(r[0].deck).toBe(SD_DECK)
    expect((await todaysPlan(NOW + 2000, SD_DECK)).done.has(first)).toBe(true)
    expect((await todaysPlan(NOW + 2000, DECK)).done.size).toBe(0)
    const card = await db.cards.get(`${SD_DECK}:${first}`)
    expect(card?.lastRating).toBe('good')
    expect(card!.fsrs!.due).toBeGreaterThan(NOW + 86_400_000)
  })

  it('unmarking takes cards out of review but keeps their history', async () => {
    await markChapterRead('consistent-hashing', sd, NOW)
    const first = cardsOf(ch)[0].slug
    await recordReview(first, 'easy', 1000, 's', NOW, SD_DECK)
    await unmarkChapterRead('consistent-hashing', sd, NOW + 1)
    expect(await reviewableCards(SD_DECK)).toHaveLength(0)
    await markChapterRead('consistent-hashing', sd, NOW + 2)
    expect((await db.cards.get(`${SD_DECK}:${first}`))?.lastRating).toBe('easy')
  })
})
