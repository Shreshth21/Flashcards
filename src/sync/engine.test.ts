import 'fake-indexeddb/auto'
import { beforeEach, describe, expect, it } from 'vitest'
import { FlashcardsDB } from '../data/db'
import type { CardState, ReviewLog } from '../data/types'
import { DEFAULT_SETTINGS } from '../data/types'
import { markAllForPush, syncOnce } from './engine'
import type { LocalChanges, RemoteChanges, SettingsRecord, SyncBackend } from './types'

/** In-memory backend with the same rules the real one must follow. */
class MemoryBackend implements SyncBackend {
  clock = 0
  cards = new Map<string, { v: CardState; at: number }>()
  reviews = new Map<string, { v: ReviewLog; at: number }>()
  settings: { v: SettingsRecord; at: number } | null = null
  pushes = 0
  async pull(cursor: string | null): Promise<RemoteChanges> {
    const since = cursor ? Number(cursor) : 0
    return {
      cards: [...this.cards.values()].filter((r) => r.at > since).map((r) => r.v),
      reviews: [...this.reviews.values()].filter((r) => r.at > since).map((r) => r.v),
      settings: this.settings && this.settings.at > since ? this.settings.v : null,
      cursor: String(this.clock),
    }
  }
  async push(ch: LocalChanges) {
    this.pushes++
    for (const c of ch.cards) {
      const cur = this.cards.get(c.key)
      if (!cur || cur.v.updatedAt <= c.updatedAt) this.cards.set(c.key, { v: c, at: ++this.clock })
    }
    for (const r of ch.reviews) if (!this.reviews.has(r.id)) this.reviews.set(r.id, { v: r, at: ++this.clock })
    if (ch.settings && (!this.settings || this.settings.v.updatedAt <= ch.settings.updatedAt)) this.settings = { v: ch.settings, at: ++this.clock }
  }
  async deleteAll() {
    this.cards.clear()
    this.reviews.clear()
    this.settings = null
  }
}

const card = (slug: string, updatedAt: number, extra: Partial<CardState> = {}): CardState => ({
  key: `neetcode150:${slug}`,
  deck: 'neetcode150',
  slug,
  solved: true,
  updatedAt,
  ...extra,
})
const review = (id: string, slug: string, at: number): ReviewLog => ({ id, deck: 'neetcode150', slug, rating: 'good', reviewedAt: at, day: '2026-12-08', durationMs: 1000, sessionId: 's' })

let n = 0
let phone: FlashcardsDB
let laptop: FlashcardsDB
let server: MemoryBackend
beforeEach(() => {
  n++
  phone = new FlashcardsDB(`phone-${n}`)
  laptop = new FlashcardsDB(`laptop-${n}`)
  server = new MemoryBackend()
})

describe('syncOnce', () => {
  it('syncs Tech deck cards, reviews and its settings like any other deck', async () => {
    await phone.cards.put({ key: 'tech:java-jvm', deck: 'tech', slug: 'java-jvm', solved: true, updatedAt: 100 })
    await phone.cards.put({ key: 'tech:java-jvm/c01', deck: 'tech', slug: 'java-jvm/c01', solved: true, updatedAt: 100 })
    await phone.reviews.put({ ...review('t1', 'java-jvm/c01', 100), deck: 'tech' })
    await phone.settings.put({ id: 'settings', ...DEFAULT_SETTINGS, techCardsPerDay: 5, techFocus: 'fintech', updatedAt: 100 })
    await syncOnce(phone, server, 'u1', 200)
    await syncOnce(laptop, server, 'u1', 300)
    expect((await laptop.cards.get('tech:java-jvm/c01'))?.solved).toBe(true)
    expect((await laptop.reviews.get('t1'))?.deck).toBe('tech')
    const s = await laptop.settings.get('settings')
    expect(s?.techCardsPerDay).toBe(5)
    expect(s?.techFocus).toBe('fintech')
  })

  it('copies local progress up and down to a second device', async () => {
    await phone.cards.put(card('two-sum', 100))
    await phone.reviews.put(review('r1', 'two-sum', 100))
    await syncOnce(phone, server, 'u1', 200)
    await syncOnce(laptop, server, 'u1', 300)
    expect((await laptop.cards.get('neetcode150:two-sum'))?.solved).toBe(true)
    expect(await laptop.reviews.count()).toBe(1)
  })

  it('keeps the newest version of a card on both sides', async () => {
    await phone.cards.put(card('two-sum', 100, { note: 'old' }))
    await syncOnce(phone, server, 'u1', 150)
    await syncOnce(laptop, server, 'u1', 160)
    await laptop.cards.put(card('two-sum', 300, { note: 'new' }))
    await phone.cards.put(card('two-sum', 200, { note: 'middle' }))
    await syncOnce(laptop, server, 'u1', 400)
    await syncOnce(phone, server, 'u1', 500)
    expect((await phone.cards.get('neetcode150:two-sum'))?.note).toBe('new')
    expect(server.cards.get('neetcode150:two-sum')?.v.note).toBe('new')
  })

  it('merges reviews from both devices without duplicates', async () => {
    await phone.reviews.put(review('a', 'x', 100))
    await laptop.reviews.put(review('b', 'y', 110))
    await syncOnce(phone, server, 'u1', 200)
    await syncOnce(laptop, server, 'u1', 210)
    await syncOnce(phone, server, 'u1', 220)
    await syncOnce(phone, server, 'u1', 230)
    expect((await phone.reviews.toArray()).map((r) => r.id).sort()).toEqual(['a', 'b'])
    expect((await laptop.reviews.toArray()).map((r) => r.id).sort()).toEqual(['a', 'b'])
  })

  it('syncs settings newest-wins and rebuilds the day plan when they change', async () => {
    await phone.settings.put({ id: 'settings', ...DEFAULT_SETTINGS, cardsPerDay: 9, updatedAt: 100 })
    await laptop.plans.put({ key: 'neetcode150:2026-12-08', day: '2026-12-08', slugs: ['a'] })
    await syncOnce(phone, server, 'u1', 200)
    await syncOnce(laptop, server, 'u1', 300)
    expect((await laptop.settings.get('settings'))?.cardsPerDay).toBe(9)
    expect(await laptop.plans.count()).toBe(0)
  })

  it('only pushes what changed since the last sync', async () => {
    await phone.cards.put(card('a', 100))
    await syncOnce(phone, server, 'u1', 200)
    const before = server.pushes
    await syncOnce(phone, server, 'u1', 300)
    expect(server.pushes).toBe(before)
    await phone.cards.put(card('b', 350))
    const res = await syncOnce(phone, server, 'u1', 400)
    expect(res.pushed).toBe(1)
  })

  it('re-sends everything after an import or when a different account signs in', async () => {
    await phone.cards.put(card('a', 100))
    await syncOnce(phone, server, 'u1', 200)
    // An imported backup brings a card with an old timestamp the server has never seen.
    await phone.cards.put(card('imported', 50))
    await markAllForPush(phone)
    expect((await syncOnce(phone, server, 'u1', 300)).pushed).toBe(1)
    expect(server.cards.has('neetcode150:imported')).toBe(true)
    const other = new MemoryBackend()
    expect((await syncOnce(phone, other, 'u2', 400)).pushed).toBe(2)
    expect(other.cards.size).toBe(2)
  })

  it('does not send back what it just downloaded', async () => {
    await phone.cards.put(card('a', 100))
    await phone.reviews.put(review('r1', 'a', 100))
    await phone.settings.put({ id: 'settings', ...DEFAULT_SETTINGS, updatedAt: 100 })
    await syncOnce(phone, server, 'u1', 200)
    const pushesBefore = server.pushes
    // A fresh device downloads everything; nothing of it should be pushed straight back.
    const res = await syncOnce(laptop, server, 'u1', 300)
    expect(res.pulled).toBe(3)
    expect(res.pushed).toBe(0)
    expect(server.pushes).toBe(pushesBefore)
    // A real local change afterwards still goes up.
    await laptop.cards.put(card('a', 400, { note: 'edited' }))
    expect((await syncOnce(laptop, server, 'u1', 500)).pushed).toBe(1)
  })

  it('carries practice and pattern-drill rows (their own decks, extra fields) like any review', async () => {
    await phone.reviews.put({ ...review('p1', 'two-sum', 100), deck: 'practice:neetcode150', rating: 'again', mode: 'weak' })
    await phone.reviews.put({ ...review('d1', '3sum', 110), deck: 'drill:patterns', mode: 'pattern-drill', answer: 'hashing', expected: 'two-pointers', rating: 'again' })
    await syncOnce(phone, server, 'u1', 200)
    await syncOnce(laptop, server, 'u1', 300)
    expect(await laptop.reviews.get('p1')).toMatchObject({ deck: 'practice:neetcode150', mode: 'weak' })
    expect(await laptop.reviews.get('d1')).toMatchObject({ answer: 'hashing', expected: 'two-pointers' })
    expect(await laptop.reviews.where('deck').equals('neetcode150').count()).toBe(0)
  })
})
