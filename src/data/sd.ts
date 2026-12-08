/** System Design deck: marking chapters read. Reviews, notes and plans use the shared actions with `SD_DECK`. */
import { SD_DECK, cardsOf, chapterBySlug } from '../content/sd'
import { newState } from '../srs/scheduler'
import { emitLocalChange } from './changes'
import { db } from './db'
import type { CardState } from './types'

const key = (slug: string) => `${SD_DECK}:${slug}`

/**
 * Mark a chapter as read. Its cards join the review pool as new cards (due now);
 * the daily "new cards" limit decides how fast they are introduced.
 * Re-marking a chapter resumes cards that already have history.
 */
export async function markChapterRead(chapter: string, now = Date.now()) {
  const ch = chapterBySlug.get(chapter)
  if (!ch) return
  await db.transaction('rw', db.cards, async () => {
    const row = await db.cards.get(key(chapter))
    await db.cards.put({
      key: key(chapter),
      deck: SD_DECK,
      slug: chapter,
      solved: true,
      solvedAt: row?.solvedAt ?? now,
      note: row?.note,
      updatedAt: now,
    })
    const rows: CardState[] = []
    for (const c of cardsOf(ch)) {
      const cur = await db.cards.get(key(c.slug))
      if (cur?.fsrs) rows.push({ ...cur, solved: true, updatedAt: now })
      else rows.push({ key: key(c.slug), deck: SD_DECK, slug: c.slug, solved: true, solvedAt: now, fsrs: newState(now), note: cur?.note, updatedAt: now })
    }
    await db.cards.bulkPut(rows)
  })
  emitLocalChange()
}

/** Take a chapter out of review. Card history is kept so re-marking resumes it. */
export async function unmarkChapterRead(chapter: string, now = Date.now()) {
  const ch = chapterBySlug.get(chapter)
  if (!ch) return
  await db.transaction('rw', db.cards, async () => {
    const keys = [chapter, ...cardsOf(ch).map((c) => c.slug)].map(key)
    const rows = (await db.cards.bulkGet(keys)).filter((r): r is CardState => !!r)
    await db.cards.bulkPut(rows.map((r) => ({ ...r, solved: false, updatedAt: now })))
  })
  emitLocalChange()
}
