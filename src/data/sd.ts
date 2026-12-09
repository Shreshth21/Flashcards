/** Chapter decks (HLD, LLD): marking chapters read (LLD problems: solved). Reviews, notes and plans use the shared actions with the deck id. */
import { sd, type ChapterDeck } from '../content/sd'
import { chapterDecks } from '../content/chapterDecks'
import { newState } from '../srs/scheduler'
import { emitLocalChange } from './changes'
import { db } from './db'
import type { CardState } from './types'

/**
 * Mark a chapter as read. Its cards join the review pool as new cards (due now);
 * the daily "new cards" limit decides how fast they are introduced.
 * Re-marking a chapter resumes cards that already have history.
 */
export async function markChapterRead(chapter: string, deck: ChapterDeck = sd, now = Date.now()) {
  const ch = deck.chapterBySlug.get(chapter)
  if (!ch) return
  const key = (slug: string) => `${deck.id}:${slug}`
  await db.transaction('rw', db.cards, async () => {
    const row = await db.cards.get(key(chapter))
    await db.cards.put({
      key: key(chapter),
      deck: deck.id,
      slug: chapter,
      solved: true,
      solvedAt: row?.solvedAt ?? now,
      note: row?.note,
      updatedAt: now,
    })
    const rows: CardState[] = []
    for (const c of deck.cardsOf(ch)) {
      const cur = await db.cards.get(key(c.slug))
      if (cur?.fsrs) rows.push({ ...cur, solved: true, updatedAt: now })
      else rows.push({ key: key(c.slug), deck: deck.id, slug: c.slug, solved: true, solvedAt: now, fsrs: newState(now), note: cur?.note, updatedAt: now })
    }
    await db.cards.bulkPut(rows)
  })
  emitLocalChange()
}

/** Take a chapter out of review. Card history is kept so re-marking resumes it. */
export async function unmarkChapterRead(chapter: string, deck: ChapterDeck = sd, now = Date.now()) {
  const ch = deck.chapterBySlug.get(chapter)
  if (!ch) return
  const key = (slug: string) => `${deck.id}:${slug}`
  await db.transaction('rw', db.cards, async () => {
    const keys = [chapter, ...deck.cardsOf(ch).map((c) => c.slug)].map(key)
    const rows = (await db.cards.bulkGet(keys)).filter((r): r is CardState => !!r)
    await db.cards.bulkPut(rows.map((r) => ({ ...r, solved: false, updatedAt: now })))
  })
  emitLocalChange()
}

/**
 * Cards added to a chapter after it was marked read (e.g. a new "Ask first" card) join the
 * review pool as new cards. Run at startup and after a sync brings in read chapters.
 */
export async function addMissingChapterCards(now = Date.now()) {
  let added = 0
  for (const deck of chapterDecks) {
    const rows = await db.cards.where('deck').equals(deck.id).toArray()
    const have = new Set(rows.map((r) => r.slug))
    const read = rows.filter((r) => r.solved && deck.chapterBySlug.has(r.slug))
    const missing: CardState[] = []
    for (const r of read)
      for (const c of deck.cardsOf(deck.chapterBySlug.get(r.slug)!))
        if (!have.has(c.slug)) missing.push({ key: `${deck.id}:${c.slug}`, deck: deck.id, slug: c.slug, solved: true, solvedAt: now, fsrs: newState(now), updatedAt: now })
    if (missing.length) {
      await db.cards.bulkPut(missing)
      added += missing.length
    }
  }
  if (added) emitLocalChange()
  return added
}
