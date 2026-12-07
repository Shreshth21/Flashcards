import { DECK, problemBySlug } from '../content'
import { addDays, dayKey, endOfDay, startOfDay } from '../srs/day'
import { buildPlan, spreadDays } from '../srs/queue'
import { applyRating, initialState } from '../srs/scheduler'
import { markAllForPush } from '../sync/engine'
import { emitLocalChange } from './changes'
import { db } from './db'
import { DEFAULT_SETTINGS, type CardState, type RatingName, type Settings, type SolveQuality } from './types'

const key = (slug: string) => `${DECK}:${slug}`

export async function getSettings(): Promise<Settings> {
  const row = await db.settings.get('settings')
  if (!row) return { ...DEFAULT_SETTINGS }
  const { id: _id, updatedAt: _u, ...rest } = row
  return { ...DEFAULT_SETTINGS, ...rest }
}

export async function saveSettings(patch: Partial<Settings>) {
  const next = { ...(await getSettings()), ...patch }
  await db.settings.put({ id: 'settings', ...next, updatedAt: Date.now() })
  // A different daily size takes effect today: rebuild the remaining plan.
  if (patch.cardsPerDay !== undefined || patch.newPerDay !== undefined || patch.dayStartHour !== undefined) {
    await db.plans.clear()
  }
  emitLocalChange()
  return next
}

export async function getCard(slug: string): Promise<CardState | undefined> {
  return db.cards.get(key(slug))
}

export async function markSolved(slug: string, quality: SolveQuality, now = Date.now()) {
  const existing = await getCard(slug)
  // Re-marking a card that already has history resumes it as it was.
  if (existing?.fsrs) {
    await db.cards.put({ ...existing, solved: true, updatedAt: now })
    emitLocalChange()
    return
  }
  await db.cards.put({
    key: key(slug),
    deck: DECK,
    slug,
    solved: true,
    solvedAt: now,
    solveQuality: quality,
    fsrs: initialState(quality, now),
    note: existing?.note,
    updatedAt: now,
  })
  emitLocalChange()
}

/** Mark many at once (e.g. a whole category). First reviews are spread so they don't all land today. */
export async function markSolvedBulk(slugs: string[], now = Date.now()) {
  const settings = await getSettings()
  const today = dayKey(now, settings.dayStartHour)
  const fresh: string[] = []
  for (const s of slugs) {
    const c = await getCard(s)
    if (c?.solved) continue
    if (c?.fsrs) await db.cards.put({ ...c, solved: true, updatedAt: now })
    else fresh.push(s)
  }
  const offsets = spreadDays(fresh, settings.cardsPerDay)
  const rows: CardState[] = []
  for (const s of fresh) {
    const day = addDays(today, offsets.get(s) ?? 0)
    const due = Math.max(now, startOfDay(day, settings.dayStartHour))
    const existing = await getCard(s)
    rows.push({
      key: key(s),
      deck: DECK,
      slug: s,
      solved: true,
      solvedAt: now,
      solveQuality: 'solo',
      fsrs: initialState('solo', now, due),
      note: existing?.note,
      updatedAt: now,
    })
  }
  await db.cards.bulkPut(rows)
  emitLocalChange()
}

export async function unmarkSolved(slug: string, now = Date.now()) {
  const c = await getCard(slug)
  if (!c) return
  await db.cards.put({ ...c, solved: false, updatedAt: now })
  emitLocalChange()
}

export async function setNote(slug: string, note: string, now = Date.now()) {
  const c = await getCard(slug)
  const trimmed = note.trim()
  if (c) await db.cards.put({ ...c, note: trimmed || undefined, updatedAt: now })
  else
    await db.cards.put({
      key: key(slug),
      deck: DECK,
      slug,
      solved: false,
      note: trimmed || undefined,
      updatedAt: now,
    })
  emitLocalChange()
}

export async function recordReview(slug: string, rating: RatingName, durationMs: number, sessionId: string, now = Date.now()) {
  const settings = await getSettings()
  const c = await getCard(slug)
  if (!c?.fsrs) return
  await db.transaction('rw', db.cards, db.reviews, async () => {
    await db.cards.put({ ...c, fsrs: applyRating(c.fsrs!, rating, now), lastRating: rating, updatedAt: now })
    await db.reviews.add({
      id: crypto.randomUUID(),
      deck: DECK,
      slug,
      rating,
      reviewedAt: now,
      day: dayKey(now, settings.dayStartHour),
      durationMs,
      sessionId,
    })
  })
  emitLocalChange()
}

/** Solved cards that have written content (the only ones that can be reviewed). */
export async function reviewableCards(): Promise<CardState[]> {
  const all = await db.cards.where('deck').equals(DECK).toArray()
  return all.filter((c) => c.solved && c.fsrs && problemBySlug.get(c.slug)?.content)
}

/** Today's fixed card list; built once per day. */
export async function todaysPlan(now = Date.now()): Promise<{ day: string; slugs: string[]; done: Set<string> }> {
  const settings = await getSettings()
  const day = dayKey(now, settings.dayStartHour)
  const reviewedToday = await db.reviews.where('day').equals(day).toArray()
  const done = new Set(reviewedToday.map((r) => r.slug))
  const planKey = `${DECK}:${day}`
  const existing = await db.plans.get(planKey)
  const cards = await reviewableCards()
  if (existing) {
    // Top up if the plan is short of the daily size and more cards have become due
    // (e.g. problems marked solved after the plan was first built).
    const room = settings.cardsPerDay - existing.slugs.length
    if (room <= 0) return { day, slugs: existing.slugs, done }
    const extra = buildPlan({
      cards,
      now,
      endOfToday: endOfDay(day, settings.dayStartHour),
      cardsPerDay: room,
      newPerDay: settings.newPerDay,
      exclude: new Set([...existing.slugs, ...done]),
    })
    if (!extra.length) return { day, slugs: existing.slugs, done }
    const slugs = [...existing.slugs, ...extra]
    await db.plans.put({ key: planKey, day, slugs })
    return { day, slugs, done }
  }

  const fresh = buildPlan({
    cards,
    now,
    endOfToday: endOfDay(day, settings.dayStartHour),
    cardsPerDay: Math.max(0, settings.cardsPerDay - done.size),
    newPerDay: settings.newPerDay,
    exclude: done,
  })
  const slugs = [...reviewedToday.map((r) => r.slug).filter((s, i, a) => a.indexOf(s) === i), ...fresh]
  await db.plans.put({ key: planKey, day, slugs })
  return { day, slugs, done }
}

/** "Keep going": add `n` more of the next-most-due cards (or soonest-due, if nothing else is due). */
export async function extendPlan(n: number, now = Date.now()) {
  const settings = await getSettings()
  const { day, slugs } = await todaysPlan(now)
  const cards = await reviewableCards()
  const exclude = new Set(slugs)
  let more = buildPlan({
    cards,
    now,
    endOfToday: endOfDay(day, settings.dayStartHour),
    cardsPerDay: n,
    newPerDay: 0,
    exclude,
  })
  if (more.length < n) {
    const ahead = cards
      .filter((c) => !exclude.has(c.slug) && !more.includes(c.slug))
      .sort((a, b) => a.fsrs!.due - b.fsrs!.due)
      .slice(0, n - more.length)
      .map((c) => c.slug)
    more = [...more, ...ahead]
  }
  await db.plans.put({ key: `${DECK}:${day}`, day, slugs: [...slugs, ...more] })
  return more
}

export async function exportData() {
  return {
    app: 'flashcards',
    version: 1,
    exportedAt: new Date().toISOString(),
    settings: await getSettings(),
    cards: await db.cards.toArray(),
    reviews: await db.reviews.toArray(),
  }
}

export async function importData(data: unknown) {
  const d = data as Awaited<ReturnType<typeof exportData>>
  if (!d || d.app !== 'flashcards' || !Array.isArray(d.cards) || !Array.isArray(d.reviews)) {
    throw new Error('This file is not a Flashcards export.')
  }
  await db.transaction('rw', [db.cards, db.reviews, db.plans, db.settings], async () => {
    // Merge: newest card state wins, review logs are unioned by id.
    for (const c of d.cards) {
      const cur = await db.cards.get(c.key)
      if (!cur || cur.updatedAt <= c.updatedAt) await db.cards.put({ ...c, solved: c.solved || !!cur?.solved })
    }
    await db.reviews.bulkPut(d.reviews)
    if (d.settings) await db.settings.put({ id: 'settings', ...DEFAULT_SETTINGS, ...d.settings, updatedAt: Date.now() })
    await db.plans.clear()
  })
  // Imported rows may carry older timestamps: make sure the next sync sends them.
  await markAllForPush(db)
  emitLocalChange()
}

export async function resetAll() {
  await db.transaction('rw', [db.cards, db.reviews, db.plans, db.settings, db.meta], async () => {
    await Promise.all([db.cards.clear(), db.reviews.clear(), db.plans.clear(), db.settings.clear(), db.meta.clear()])
  })
}
