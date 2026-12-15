import { DECK, problemBySlug } from '../content'
import { chapterDeckOf } from '../content/chapterDecks'
import { LLD_DECK } from '../content/lld'
import { SD_DECK } from '../content/sd'
import { TECH_DECK, inFocus, tech } from '../content/tech'
import { addDays, dayKey, endOfDay, startOfDay } from '../srs/day'
import { buildPlan, spreadDays } from '../srs/queue'
import { applyRating, initialState } from '../srs/scheduler'
import { markAllForPush } from '../sync/engine'
import { emitLocalChange } from './changes'
import { backlogCount, chapterNewOrder, dsaNewOrder, effectiveNewPerDay } from './newOrder'
import { db } from './db'
import { clearSession } from './session'
import { DEFAULT_SETTINGS, type CardState, type RatingName, type Settings, type SolveQuality } from './types'

const key = (slug: string, deck = DECK) => `${deck}:${slug}`

/** Daily limits for a deck. */
export function limitsFor(settings: Settings, deck: string) {
  if (deck === SD_DECK) return { cardsPerDay: settings.sdCardsPerDay, newPerDay: settings.sdNewPerDay }
  if (deck === LLD_DECK) return { cardsPerDay: settings.lldCardsPerDay, newPerDay: settings.lldNewPerDay }
  if (deck === TECH_DECK) return { cardsPerDay: settings.techCardsPerDay, newPerDay: settings.techNewPerDay }
  return { cardsPerDay: settings.cardsPerDay, newPerDay: settings.newPerDay }
}

/** The settings patch that sets a deck's daily limits. */
export function limitsPatch(deck: string, l: { cardsPerDay: number; newPerDay: number }): Partial<Settings> {
  if (deck === SD_DECK) return { sdCardsPerDay: l.cardsPerDay, sdNewPerDay: l.newPerDay }
  if (deck === LLD_DECK) return { lldCardsPerDay: l.cardsPerDay, lldNewPerDay: l.newPerDay }
  if (deck === TECH_DECK) return { techCardsPerDay: l.cardsPerDay, techNewPerDay: l.newPerDay }
  return { cardsPerDay: l.cardsPerDay, newPerDay: l.newPerDay }
}

/** A deck's goal date, if set. */
export function goalFor(settings: Settings, deck: string): string | null {
  return deck === SD_DECK ? settings.sdGoalDate : deck === LLD_DECK ? settings.lldGoalDate : deck === TECH_DECK ? settings.techGoalDate : settings.goalDate
}

/**
 * The cards a deck's daily plan draws from. Tech: only cards tagged with the Settings focus
 * (company type); every other deck, all of them. Cards outside the focus keep their schedule
 * and come back when the focus is cleared.
 */
export function planCards(settings: Settings, deck: string, cards: CardState[]): CardState[] {
  if (deck !== TECH_DECK || settings.techFocus === 'all') return cards
  return cards.filter((c) => inFocus(tech.cardBySlug.get(c.slug), settings.techFocus))
}

export async function getSettings(): Promise<Settings> {
  const row = await db.settings.get('settings')
  if (!row) return { ...DEFAULT_SETTINGS }
  const { id: _id, updatedAt: _u, ...rest } = row
  return { ...DEFAULT_SETTINGS, ...rest }
}

/** One-time bump of the System Design limits from the original 3/2 defaults to 8/4.
 * A value the user picked themselves is left alone. Call once at startup (not inside a live query). */
export async function migrateSettings() {
  const row = await db.settings.get('settings')
  if (!row || (row as { sdLimitsV2?: boolean }).sdLimitsV2) return
  const bump = row.sdCardsPerDay === 3 && row.sdNewPerDay === 2
  await db.settings.put({
    ...row,
    ...(bump ? { sdCardsPerDay: DEFAULT_SETTINGS.sdCardsPerDay, sdNewPerDay: DEFAULT_SETTINGS.sdNewPerDay, updatedAt: Date.now() } : {}),
    sdLimitsV2: true,
  } as typeof row)
  if (bump) await db.plans.where('key').startsWith('system-design').delete()
}

export async function saveSettings(patch: Partial<Settings>) {
  const next = { ...(await getSettings()), ...patch }
  await db.settings.put({ id: 'settings', ...next, updatedAt: Date.now() })
  // A different daily size takes effect today: rebuild the remaining plan.
  if (
    patch.cardsPerDay !== undefined ||
    patch.newPerDay !== undefined ||
    patch.sdCardsPerDay !== undefined ||
    patch.sdNewPerDay !== undefined ||
    patch.lldCardsPerDay !== undefined ||
    patch.lldNewPerDay !== undefined ||
    patch.techCardsPerDay !== undefined ||
    patch.techNewPerDay !== undefined ||
    patch.techFocus !== undefined ||
    patch.dayStartHour !== undefined
  ) {
    await db.plans.clear()
  }
  emitLocalChange()
  return next
}

export async function getCard(slug: string, deck = DECK): Promise<CardState | undefined> {
  return db.cards.get(key(slug, deck))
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
    source: 'app',
    fsrs: initialState(quality, now),
    note: existing?.note,
    updatedAt: now,
  })
  emitLocalChange()
}

/** Mark many at once (a whole category, or a LeetCode import). First reviews are spread so they don't all land today.
 *  A batch of 20+ new ones raises the one-time catch-up offer. */
export async function markSolvedBulk(slugs: string[], now = Date.now(), source: 'bulk' | 'import' = 'bulk') {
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
      source,
      fsrs: initialState('solo', now, due),
      note: existing?.note,
      updatedAt: now,
    })
  }
  await db.cards.bulkPut(rows)
  if (rows.length >= 20 && !settings.catchUp) await saveSettings({ catchUpOffer: true })
  emitLocalChange()
}

export async function unmarkSolved(slug: string, now = Date.now()) {
  const c = await getCard(slug)
  if (!c) return
  await db.cards.put({ ...c, solved: false, updatedAt: now })
  emitLocalChange()
}

export async function setNote(slug: string, note: string, now = Date.now(), deck = DECK) {
  const c = await getCard(slug, deck)
  const trimmed = note.trim()
  if (c) await db.cards.put({ ...c, note: trimmed || undefined, updatedAt: now })
  else
    await db.cards.put({
      key: key(slug, deck),
      deck,
      slug,
      solved: false,
      note: trimmed || undefined,
      updatedAt: now,
    })
  emitLocalChange()
}

export async function recordReview(slug: string, rating: RatingName, durationMs: number, sessionId: string, now = Date.now(), deck = DECK) {
  const settings = await getSettings()
  const c = await getCard(slug, deck)
  if (!c?.fsrs) return
  await db.transaction('rw', db.cards, db.reviews, async () => {
    await db.cards.put({ ...c, fsrs: applyRating(c.fsrs!, rating, now), lastRating: rating, updatedAt: now })
    await db.reviews.add({
      id: crypto.randomUUID(),
      deck,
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

/**
 * Cards that can be reviewed. DSA: solved problems that have a write-up.
 * HLD and LLD: cards of chapters marked read or solved (chapter rows have no FSRS state).
 */
export async function reviewableCards(deck = DECK): Promise<CardState[]> {
  const all = await db.cards.where('deck').equals(deck).toArray()
  const cd = chapterDeckOf(deck)
  if (cd) return all.filter((c) => c.solved && c.fsrs && cd.cardBySlug.has(c.slug))
  return all.filter((c) => c.solved && c.fsrs && problemBySlug.get(c.slug)?.hasContent)
}

/**
 * Limits and new-card ordering for a deck's plan. DSA gets catch-up (switched off automatically
 * once the imported backlog has all been reviewed). New cards are spread across topics in every deck.
 */
export async function planContext(settings: Settings, deck: string, cards: CardState[], day: string) {
  const base = limitsFor(settings, deck)
  const chapters = chapterDeckOf(deck)
  if (chapters) return { limits: base, newOrder: chapterNewOrder(chapters) }
  const backlog = backlogCount(cards)
  if (settings.catchUp && backlog === 0) await saveSettings({ catchUp: false })
  const reviews = await db.reviews.toArray()
  return {
    limits: { ...base, newPerDay: effectiveNewPerDay(settings, backlog) },
    newOrder: dsaNewOrder(reviews, day),
    backlog,
  }
}

/** Raise when the picking rules change, so a list already built today is rebuilt with the new ones. */
const PLAN_RULES = 2

/** Today's fixed card list; built once per day. */
export async function todaysPlan(now = Date.now(), deck = DECK): Promise<{ day: string; slugs: string[]; done: Set<string> }> {
  const settings = await getSettings()
  const day = dayKey(now, settings.dayStartHour)
  const reviewedToday = (await db.reviews.where('day').equals(day).toArray()).filter((r) => (r.deck ?? DECK) === deck)
  const done = new Set(reviewedToday.map((r) => r.slug))
  const planKey = `${deck}:${day}`
  const saved = await db.plans.get(planKey)
  // Built by older picking rules: pick again (cards already rated today stay on the list).
  const existing = saved?.rules === PLAN_RULES ? saved : undefined
  if (saved && !existing) clearSession(deck, day, 'plan')
  const cards = planCards(settings, deck, await reviewableCards(deck))
  const { limits, newOrder } = await planContext(settings, deck, cards, day)
  if (existing) {
    // Top up if the plan is short of the daily size and more cards have become due
    // (e.g. problems marked solved after the plan was first built).
    const room = limits.cardsPerDay - existing.slugs.length
    if (room <= 0) return { day, slugs: existing.slugs, done }
    const extra = buildPlan({
      cards,
      now,
      endOfToday: endOfDay(day, settings.dayStartHour),
      cardsPerDay: room,
      newPerDay: limits.newPerDay,
      exclude: new Set([...existing.slugs, ...done]),
      newOrder,
    })
    if (!extra.length) return { day, slugs: existing.slugs, done }
    const slugs = [...existing.slugs, ...extra]
    await db.plans.put({ key: planKey, day, slugs, rules: PLAN_RULES })
    return { day, slugs, done }
  }

  const fresh = buildPlan({
    cards,
    now,
    endOfToday: endOfDay(day, settings.dayStartHour),
    cardsPerDay: Math.max(0, limits.cardsPerDay - done.size),
    newPerDay: limits.newPerDay,
    exclude: done,
    newOrder,
  })
  const slugs = [...reviewedToday.map((r) => r.slug).filter((s, i, a) => a.indexOf(s) === i), ...fresh]
  await db.plans.put({ key: planKey, day, slugs, rules: PLAN_RULES })
  return { day, slugs, done }
}

/** "Keep going": add `n` more of the next-most-due cards (or soonest-due, if nothing else is due). */
export async function extendPlan(n: number, now = Date.now(), deck = DECK) {
  const settings = await getSettings()
  const { day, slugs } = await todaysPlan(now, deck)
  const cards = planCards(settings, deck, await reviewableCards(deck))
  const exclude = new Set(slugs)
  const { newOrder } = await planContext(settings, deck, cards, day)
  let more = buildPlan({
    cards,
    now,
    endOfToday: endOfDay(day, settings.dayStartHour),
    cardsPerDay: n,
    newPerDay: 0,
    exclude,
    newOrder,
  })
  if (more.length < n) {
    const ahead = cards
      .filter((c) => !exclude.has(c.slug) && !more.includes(c.slug))
      .sort((a, b) => a.fsrs!.due - b.fsrs!.due)
      .slice(0, n - more.length)
      .map((c) => c.slug)
    more = [...more, ...ahead]
  }
  await db.plans.put({ key: `${deck}:${day}`, day, slugs: [...slugs, ...more], rules: PLAN_RULES })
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
