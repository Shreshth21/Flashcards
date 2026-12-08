/** Pattern drill: building a session and summarising past answers. */
import { problemBySlug, problems } from '../content'
import { patternById, patternOf, patterns, slugsForPattern } from '../content/patterns'
import { drillOptions, rng, shuffle } from '../srs/modes'
import type { ReviewLog } from './types'

export type DrillPool = 'all' | 'solved' | 'category'
export interface DrillSettings {
  pool: DrillPool
  category: string
  /** Seconds per question; 0 = no timer. */
  timer: number
}
export const DEFAULT_DRILL: DrillSettings = { pool: 'all', category: 'arrays-hashing', timer: 30 }
export const DRILL_LENGTH = 10
const STORE = 'drill-settings'

export function loadDrillSettings(): DrillSettings {
  try {
    const raw = localStorage.getItem(STORE)
    return raw ? { ...DEFAULT_DRILL, ...JSON.parse(raw) } : DEFAULT_DRILL
  } catch {
    return DEFAULT_DRILL
  }
}
export function saveDrillSettings(s: DrillSettings) {
  try {
    localStorage.setItem(STORE, JSON.stringify(s))
  } catch {
    /* ignore */
  }
}

export interface DrillQuestion {
  slug: string
  correct: string
  secondary?: string
  options: string[]
}

/**
 * Ten questions from the chosen pool. With a focus pattern, about half are that pattern and the rest
 * come from the patterns it is most often confused with, so the drill still asks you to tell them apart.
 */
export function buildDrill(settings: DrillSettings, solved: Set<string>, seed: number, focus?: string): DrillQuestion[] {
  const rand = rng(seed)
  const eligible = problems.filter((p) => p.hasContent && patternOf(p.slug))
  let pool = eligible.map((p) => p.slug)
  if (settings.pool === 'solved') pool = pool.filter((s) => solved.has(s))
  if (settings.pool === 'category') pool = pool.filter((s) => problemBySlug.get(s)?.category === settings.category)
  let picked: string[]
  if (focus && patternById.has(focus)) {
    const inPool = new Set(settings.pool === 'all' ? eligible.map((p) => p.slug) : pool)
    const own = shuffle(slugsForPattern(focus).primary.filter((s) => inPool.has(s)), rand).slice(0, Math.ceil(DRILL_LENGTH / 2))
    const near = new Set(patternById.get(focus)!.related)
    const others = shuffle(
      [...inPool].filter((s) => !own.includes(s) && near.has(patternOf(s)!.primary)),
      rand,
    )
    picked = shuffle([...own, ...others.slice(0, DRILL_LENGTH - own.length)], rand)
  } else picked = shuffle(pool, rand).slice(0, DRILL_LENGTH)
  const ids = patterns.map((p) => p.id)
  return picked.map((slug) => {
    const m = patternOf(slug)!
    return { slug, correct: m.primary, secondary: m.secondary, options: drillOptions(m.primary, m.secondary, (id) => patternById.get(id)?.related ?? [], ids, rand) }
  })
}

export interface DrillSummary {
  /** Answers counted for accuracy: the title stayed hidden. */
  answers: number
  /** Answered after revealing the title; left out of every figure below. */
  titleShown: number
  correct: number
  avgMs: number
  sessions: { id: string; at: number; correct: number; total: number }[]
  /** Patterns by miss rate (at least 2 attempts), worst first. */
  missed: { id: string; attempts: number; misses: number }[]
  /** Patterns by average time on correct answers, slowest first. */
  slowest: { id: string; avgMs: number; n: number }[]
}

export function summariseDrill(all: ReviewLog[]): DrillSummary {
  const logs = all.filter((l) => !l.titleShown)
  const ok = logs.filter((l) => l.rating === 'good')
  const sessions = new Map<string, { id: string; at: number; correct: number; total: number }>()
  const per = new Map<string, { attempts: number; misses: number; okMs: number; okN: number }>()
  for (const l of logs) {
    const s = sessions.get(l.sessionId) ?? { id: l.sessionId, at: l.reviewedAt, correct: 0, total: 0 }
    s.total++
    if (l.rating === 'good') s.correct++
    s.at = Math.max(s.at, l.reviewedAt)
    sessions.set(l.sessionId, s)
    const key = l.expected ?? '?'
    const p = per.get(key) ?? { attempts: 0, misses: 0, okMs: 0, okN: 0 }
    p.attempts++
    if (l.rating === 'good') {
      p.okMs += l.durationMs
      p.okN++
    } else p.misses++
    per.set(key, p)
  }
  return {
    answers: logs.length,
    titleShown: all.length - logs.length,
    correct: ok.length,
    avgMs: logs.length ? logs.reduce((a, l) => a + l.durationMs, 0) / logs.length : 0,
    sessions: [...sessions.values()].sort((a, b) => a.at - b.at),
    missed: [...per]
      .filter(([, p]) => p.attempts >= 2 && p.misses > 0)
      .map(([id, p]) => ({ id, attempts: p.attempts, misses: p.misses }))
      .sort((a, b) => b.misses / b.attempts - a.misses / a.attempts || b.misses - a.misses),
    slowest: [...per]
      .filter(([, p]) => p.okN >= 1)
      .map(([id, p]) => ({ id, avgMs: p.okMs / p.okN, n: p.okN }))
      .sort((a, b) => b.avgMs - a.avgMs),
  }
}
