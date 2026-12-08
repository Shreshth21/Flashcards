/**
 * Local-first sync. IndexedDB stays the source of truth; this copies changes
 * to and from a SyncBackend. It knows nothing about which backend that is.
 *
 * - Cards and settings: newest `updatedAt` wins.
 * - Reviews: append-only, merged by id.
 * - Day plans are per device and never synced.
 */
import type { FlashcardsDB } from '../data/db'
import { DEFAULT_SETTINGS } from '../data/types'
import type { LocalChanges, SyncBackend } from './types'

interface SyncMeta {
  userId: string | null
  /** Backend cursor for pulls. */
  pullCursor: string | null
  /** Local time; records changed at or after this still need pushing. */
  pushedUpTo: number
}

const META_ID = 'sync'
const EMPTY: SyncMeta = { userId: null, pullCursor: null, pushedUpTo: 0 }

export async function readMeta(db: FlashcardsDB): Promise<SyncMeta> {
  const row = await db.meta.get(META_ID)
  return row ? { ...EMPTY, ...(row.value as SyncMeta) } : { ...EMPTY }
}

async function writeMeta(db: FlashcardsDB, meta: SyncMeta) {
  await db.meta.put({ id: META_ID, value: meta })
}

/** Make the next sync re-send everything (e.g. after importing a backup). */
export async function markAllForPush(db: FlashcardsDB) {
  const meta = await readMeta(db)
  await writeMeta(db, { ...meta, pushedUpTo: 0 })
}

export interface SyncResult {
  pulled: number
  pushed: number
}

export async function syncOnce(db: FlashcardsDB, backend: SyncBackend, userId: string, now = Date.now()): Promise<SyncResult> {
  let meta = await readMeta(db)
  if (meta.userId !== userId) {
    // New account on this device: merge everything local into it and fetch all of its data.
    meta = { userId, pullCursor: null, pushedUpTo: 0 }
  }

  // 1. Pull and merge.
  const remote = await backend.pull(meta.pullCursor)
  let pulled = 0
  let settingsChanged = false
  await db.transaction('rw', [db.cards, db.reviews, db.settings, db.plans], async () => {
    for (const c of remote.cards) {
      const cur = await db.cards.get(c.key)
      if (!cur || cur.updatedAt < c.updatedAt) {
        await db.cards.put(c)
        pulled++
      }
    }
    if (remote.reviews.length) {
      const have = new Set(await db.reviews.where('id').anyOf(remote.reviews.map((r) => r.id)).primaryKeys())
      const fresh = remote.reviews.filter((r) => !have.has(r.id))
      if (fresh.length) await db.reviews.bulkAdd(fresh)
      pulled += fresh.length
    }
    if (remote.settings) {
      const cur = await db.settings.get('settings')
      if (!cur || (cur.updatedAt ?? 0) < remote.settings.updatedAt) {
        await db.settings.put({ id: 'settings', ...DEFAULT_SETTINGS, ...remote.settings.data, updatedAt: remote.settings.updatedAt })
        settingsChanged = true
        pulled++
      }
    }
    // A different daily size or day start from another device: rebuild today's plan.
    if (settingsChanged) await db.plans.clear()
  })

  // 2. Push what changed locally since the last push, minus anything the server just sent us unchanged.
  const since = meta.pushedUpTo
  const remoteCardAt = new Map(remote.cards.map((c) => [c.key, c.updatedAt]))
  const remoteReviewIds = new Set(remote.reviews.map((r) => r.id))
  const changes: LocalChanges = {
    cards: await db.cards.filter((c) => c.updatedAt >= since && remoteCardAt.get(c.key) !== c.updatedAt).toArray(),
    reviews: (await db.reviews.where('reviewedAt').aboveOrEqual(since).toArray()).filter((r) => !remoteReviewIds.has(r.id)),
    settings: null,
  }
  const s = await db.settings.get('settings')
  if (s && (s.updatedAt ?? 0) >= since && (s.updatedAt ?? 0) !== remote.settings?.updatedAt) {
    const { id: _id, updatedAt, ...data } = s
    changes.settings = { data: { ...DEFAULT_SETTINGS, ...data }, updatedAt: updatedAt ?? 0 }
  }
  const pushed = changes.cards.length + changes.reviews.length + (changes.settings ? 1 : 0)
  if (pushed) await backend.push(changes)

  await writeMeta(db, { userId, pullCursor: remote.cursor ?? meta.pullCursor, pushedUpTo: now })
  return { pulled, pushed }
}
