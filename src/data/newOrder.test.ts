import 'fake-indexeddb/auto'
import { beforeEach, describe, expect, it } from 'vitest'
import { DECK, problemBySlug, problems } from '../content'
import { patternOf } from '../content/patterns'
import { dayKey } from '../srs/day'
import { orderNewCards } from '../srs/queue'
import { getCard, getSettings, markSolved, markSolvedBulk, recordReview, resetAll, reviewableCards, saveSettings, todaysPlan } from './actions'
import { db } from './db'
import { backlogCount, dsaNewOrder, patternWeakness } from './newOrder'
import type { ReviewLog } from './types'

const NOW = new Date('2026-12-08T10:00:00').getTime()
const DAY = 86_400_000
const withContent = problems.filter((p) => p.hasContent).map((p) => p.slug)

beforeEach(async () => {
  await resetAll()
})

describe('new-card order', () => {
  it('a problem you solved yourself beats 80 imports waiting in the backlog', async () => {
    const imported = withContent.filter((s) => s !== 'two-sum').slice(0, 80)
    await markSolvedBulk(imported, NOW - 40 * DAY, 'import') // all overdue by now
    await markSolved('two-sum', 'hint', NOW - 3 * DAY) // first review due by today
    await saveSettings({ catchUpOffer: false })
    const plan = await todaysPlan(NOW)
    expect(plan.slugs[0]).toBe('two-sum')
    expect((await getCard('two-sum'))?.source).toBe('app')
    expect((await getCard(imported[0]))?.source).toBe('import')
  })

  it('rotates through patterns instead of going alphabetically, and never puts two Hards together if avoidable', async () => {
    await markSolvedBulk(withContent, NOW - 60 * DAY, 'import')
    const cards = await reviewableCards()
    const ctx = dsaNewOrder(cards, [], dayKey(NOW, 4))
    const order = orderNewCards(cards, ctx).map((c) => c.slug)
    const sorted = [...order].sort()
    expect(order).not.toEqual(sorted)
    const firstTen = order.slice(0, 10).map((s) => patternOf(s)?.primary)
    expect(new Set(firstTen).size).toBe(10)
    for (let i = 1; i < 40; i++) {
      const both = problemBySlug.get(order[i])?.difficulty === 'Hard' && problemBySlug.get(order[i - 1])?.difficulty === 'Hard'
      expect(both).toBe(false)
    }
  })

  it('puts the patterns you miss most first', async () => {
    await markSolvedBulk(withContent, NOW - 60 * DAY, 'import')
    const cards = await reviewableCards()
    const weak = 'sliding-window'
    const weakSlug = withContent.find((s) => patternOf(s)?.primary === weak)!
    const okSlug = withContent.find((s) => patternOf(s)?.primary === 'hashing')!
    const log = (slug: string, rating: ReviewLog['rating'], i: number): ReviewLog => ({
      id: `${slug}-${i}`, deck: DECK, slug, rating, reviewedAt: NOW, day: '2026-12-01', durationMs: 1, sessionId: 's',
    })
    const reviews = [
      ...Array.from({ length: 6 }, (_, i) => log(weakSlug, 'again', i)),
      ...Array.from({ length: 6 }, (_, i) => log(okSlug, 'good', i)),
    ]
    const w = patternWeakness(reviews)
    expect(w.get(weak)!).toBeGreaterThan(w.get('hashing')!)
    const order = orderNewCards(cards, dsaNewOrder(cards, reviews, '2026-12-08'))
    expect(patternOf(order[0].slug)?.primary).toBe(weak)
  })

  it('treats older bulk-marked cards (no source recorded) as backlog', async () => {
    await markSolvedBulk(withContent.slice(0, 25), NOW - 10 * DAY)
    const rows = await db.cards.toArray()
    await db.cards.bulkPut(rows.map(({ source: _s, ...c }) => c))
    expect(backlogCount(await reviewableCards())).toBe(25)
  })
})

describe('catch-up', () => {
  it('offers itself after a big import, raises new cards while the backlog lasts, then switches off', async () => {
    const batch = withContent.slice(0, 30)
    await markSolvedBulk(batch, NOW - 60 * DAY, 'import')
    expect((await getSettings()).catchUpOffer).toBe(true)

    const off = await todaysPlan(NOW)
    const newOff = off.slugs.length // 5 slots, no reviews yet: all new either way
    expect(newOff).toBe(5)

    // Make reviews compete for the slots: 20 cards pressed Again are due again soon.
    for (const s of batch.slice(0, 20)) await recordReview(s, 'again', 1000, 's', NOW)
    const later = NOW + 3 * DAY
    const newIn = (slugs: string[]) => slugs.filter((s) => batch.slice(20).includes(s)).length
    await db.plans.clear()
    expect(newIn((await todaysPlan(later)).slugs)).toBe(1)
    await saveSettings({ catchUp: true, catchUpOffer: false })
    await db.plans.clear()
    expect(newIn((await todaysPlan(later)).slugs)).toBe(3)
    const ctxDay = later

    for (const s of batch.slice(20)) await recordReview(s, 'good', 1000, 's', ctxDay)
    await db.plans.clear()
    await todaysPlan(ctxDay + DAY)
    expect((await getSettings()).catchUp).toBe(false)
  })

  it('a small bulk mark does not offer catch-up', async () => {
    await markSolvedBulk(withContent.slice(0, 5), NOW)
    expect((await getSettings()).catchUpOffer).toBe(false)
  })
})
