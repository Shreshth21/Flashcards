/** Estimation drill history: one review-log row per number asked (deck `drill:estimation`). */
import { typeById } from '../estimation/engine'
import type { ReviewLog } from './types'

export interface EstimateSummary {
  answers: number
  green: number
  amber: number
  red: number
  sessions: { id: string; at: number; green: number; total: number }[]
  /** Per question type, worst green rate first. */
  types: { id: string; title: string; answers: number; green: number }[]
}

export function summariseEstimates(logs: ReviewLog[]): EstimateSummary {
  const sessions = new Map<string, { id: string; at: number; green: number; total: number }>()
  const types = new Map<string, { answers: number; green: number }>()
  let green = 0
  let amber = 0
  for (const l of logs) {
    const ok = l.rating === 'good'
    if (ok) green++
    else if (l.rating === 'hard') amber++
    const s = sessions.get(l.sessionId) ?? { id: l.sessionId, at: l.reviewedAt, green: 0, total: 0 }
    s.total++
    if (ok) s.green++
    s.at = Math.max(s.at, l.reviewedAt)
    sessions.set(l.sessionId, s)
    const type = l.slug.split(':')[0]
    const t = types.get(type) ?? { answers: 0, green: 0 }
    t.answers++
    if (ok) t.green++
    types.set(type, t)
  }
  return {
    answers: logs.length,
    green,
    amber,
    red: logs.length - green - amber,
    sessions: [...sessions.values()].sort((a, b) => a.at - b.at),
    types: [...types]
      .map(([id, t]) => ({ id, title: typeById.get(id)?.title ?? id, ...t }))
      .sort((a, b) => a.green / a.answers - b.green / b.answers || b.answers - a.answers),
  }
}
