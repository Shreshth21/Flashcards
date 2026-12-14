/** Builds the card list for an extra-practice session (Weak spots, Random, Interview). */
import { DECK, problemBySlug } from '../content'
import { patternName, patternOf } from '../content/patterns'
import { chapterDeckOf } from '../content/chapterDecks'
import { DESIGN_ID } from '../content/chapterDeck'
import { LLD_DECK } from '../content/lld'
import { TECH_DECK, inFocus, tech } from '../content/tech'
import { pickInterview, pickRandom, rng, weakCards } from '../srs/modes'
import { getSettings, reviewableCards } from './actions'
import { db } from './db'
import { practiceDeck, type ReviseMode } from './practice'

export interface PracticeFilter {
  /** DSA: only problems filed under this pattern (primary or secondary). */
  pattern?: string
  /** HLD / LLD: only cards of this chapter (or problem, or pattern). */
  chapter?: string
}

/** Pattern (DSA) or chapter (HLD; LLD: problem or pattern) a card belongs to, for grouping weak spots. */
export function groupOf(deck: string, slug: string): { id: string; name: string } {
  const cd = chapterDeckOf(deck)
  if (cd) {
    const ch = cd.cardBySlug.get(slug)?.chapter
    return { id: ch?.slug ?? '?', name: ch ? (deck === LLD_DECK || deck === TECH_DECK ? ch.title : `${ch.number}. ${ch.title}`) : '?' }
  }
  const p = patternOf(slug)?.primary ?? '?'
  return { id: p, name: patternName(p) }
}

function matches(deck: string, slug: string, f: PracticeFilter) {
  const cd = chapterDeckOf(deck)
  if (cd) return !f.chapter || cd.cardBySlug.get(slug)?.chapter.slug === f.chapter
  if (!f.pattern) return true
  const m = patternOf(slug)
  return m?.primary === f.pattern || m?.secondary === f.pattern
}

/** Weak cards of a deck, weakest first (scheduled reviews and practice ratings both count). */
export async function weakSlugs(deck: string, now = Date.now()): Promise<string[]> {
  const cards = await reviewableCards(deck)
  const logs = [...(await db.reviews.where('deck').equals(deck).toArray()), ...(await db.reviews.where('deck').equals(practiceDeck(deck)).toArray())]
  return weakCards(cards, logs, now).map((e) => e.slug)
}

/** Weak cards grouped by pattern (DSA) or chapter (HLD, LLD), biggest group first. */
export async function weakGroups(deck: string, now = Date.now()): Promise<{ all: string[]; groups: { id: string; name: string; slugs: string[] }[] }> {
  const all = await weakSlugs(deck, now)
  const groups = new Map<string, { id: string; name: string; slugs: string[] }>()
  for (const s of all) {
    const g = groupOf(deck, s)
    const cur = groups.get(g.id) ?? { ...g, slugs: [] }
    cur.slugs.push(s)
    groups.set(g.id, cur)
  }
  return { all, groups: [...groups.values()].sort((a, b) => b.slugs.length - a.slugs.length || a.name.localeCompare(b.name)) }
}

export async function buildPracticeQueue(deck: string, mode: ReviseMode, n: number, filter: PracticeFilter = {}, seed = Date.now(), now = Date.now()): Promise<string[]> {
  const rand = rng(seed)
  const pool = (await reviewableCards(deck)).map((c) => c.slug).filter((s) => matches(deck, s, filter))
  if (mode === 'weak') {
    const inPool = new Set(pool)
    return (await weakSlugs(deck, now)).filter((s) => inPool.has(s)).slice(0, n)
  }
  if (mode === 'random') return pickRandom(pool, n, rand)
  // Interview. HLD: design walkthroughs. LLD: the problems' cards (ask first and key decisions), not pattern theory.
  const cd = chapterDeckOf(deck)
  // Tech: cards for your focus company type, spread across topics.
  if (deck === TECH_DECK) {
    const { techFocus } = await getSettings()
    return pickInterview(pool.filter((s) => inFocus(tech.cardBySlug.get(s), techFocus)), n, (s) => ({ hard: true, pattern: tech.cardBySlug.get(s)?.chapter.slug ?? '?' }), rand)
  }
  if (cd && deck === LLD_DECK) return pickRandom(pool.filter((s) => cd.cardBySlug.get(s)?.chapter.kind !== 'block'), n, rand)
  if (cd) return pickRandom(pool.filter((s) => s.endsWith(`/${DESIGN_ID}`)), n, rand)
  return pickInterview(pool, n, (s) => ({ hard: problemBySlug.get(s)?.difficulty !== 'Easy', pattern: patternOf(s)?.primary ?? '?' }), rand)
}

export const filterLabel = (deck: string, f: PracticeFilter) =>
  deck === DECK ? (f.pattern ? patternName(f.pattern) : '') : f.chapter ? (chapterDeckOf(deck)?.chapterBySlug.get(f.chapter)?.title ?? '') : ''
