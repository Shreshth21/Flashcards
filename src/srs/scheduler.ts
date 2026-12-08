import { createEmptyCard, fsrs, generatorParameters, Rating, type Card, type Grade } from 'ts-fsrs'
import type { FsrsState, RatingName, SolveQuality } from '../data/types'
import { DAY_MS } from './day'

const scheduler = fsrs(
  generatorParameters({ request_retention: 0.9, enable_fuzz: true, enable_short_term: false, maximum_interval: 180 }),
)

const GRADE: Record<RatingName, Grade> = {
  again: Rating.Again,
  hard: Rating.Hard,
  good: Rating.Good,
  easy: Rating.Easy,
}

export function toCard(s: FsrsState): Card {
  return {
    ...s,
    due: new Date(s.due),
    last_review: s.last_review ? new Date(s.last_review) : undefined,
  } as Card
}

export function fromCard(c: Card): FsrsState {
  return {
    due: c.due.getTime(),
    stability: c.stability,
    difficulty: c.difficulty,
    elapsed_days: c.elapsed_days,
    scheduled_days: c.scheduled_days,
    learning_steps: c.learning_steps,
    reps: c.reps,
    lapses: c.lapses,
    state: c.state,
    last_review: c.last_review ? c.last_review.getTime() : undefined,
  }
}

const QUALITY_GRADE: Record<SolveQuality, Grade> = {
  solo: Rating.Good,
  hint: Rating.Hard,
  watched: Rating.Again,
}

/**
 * Memory state for a freshly solved problem. Solving counts as the first "review":
 * solo ≈ Good, needed a hint ≈ Hard, watched the solution ≈ Again.
 * `dueOverride` places the first review on a specific timestamp (used for bulk marking).
 */
export function initialState(quality: SolveQuality, solvedAt: number, dueOverride?: number): FsrsState {
  const card = createEmptyCard(new Date(solvedAt))
  const next = scheduler.next(card, new Date(solvedAt), QUALITY_GRADE[quality]).card
  const state = fromCard(next)
  if (dueOverride !== undefined) state.due = dueOverride
  return state
}

export function applyRating(state: FsrsState, rating: RatingName, now: number): FsrsState {
  return fromCard(scheduler.next(toCard(state), new Date(now), GRADE[rating]).card)
}

/** Interval each rating would give, in days. */
export function previewIntervals(state: FsrsState, now: number): Record<RatingName, number> {
  const out = {} as Record<RatingName, number>
  for (const r of Object.keys(GRADE) as RatingName[]) {
    const c = scheduler.next(toCard(state), new Date(now), GRADE[r]).card
    out[r] = Math.max(0, (c.due.getTime() - now) / DAY_MS)
  }
  return out
}

export function retrievability(state: FsrsState, now: number): number {
  return scheduler.get_retrievability(toCard(state), new Date(now), false)
}

export function formatInterval(days: number): string {
  if (days < 1) return '<1 day'
  if (days < 30) return `${Math.round(days)} day${Math.round(days) === 1 ? '' : 's'}`
  if (days < 365) return `${Math.round(days / 30)} mo`
  return `${(days / 365).toFixed(1)} yr`
}

/** A card that has never been reviewed: due now, no memory yet (used for System Design cards). */
export function newState(now: number): FsrsState {
  return fromCard(createEmptyCard(new Date(now)))
}
