/*
 * The colour rules of the app, in one place. Components and screens ask these functions for a
 * tone instead of picking colours, so a threshold or a mapping changes here and everywhere at once.
 * The tones map to the colour tokens in src/index.css (see docs/DESIGN.md, "Colour rules").
 */
import type { Difficulty } from '../content/types'
import type { RatingName } from '../data/types'

/** Status tones: good, middling, bad. Plus `neutral` (no judgement) and `accent` (brand, selection). */
export type StatusTone = 'success' | 'warning' | 'danger'
export type Tone = StatusTone | 'neutral' | 'accent'

/** Accuracy at or above this is good (green). */
export const ACCURACY_GOOD = 0.8
/** Accuracy at or above this (and below ACCURACY_GOOD) is middling (amber); below it is bad (red). */
export const ACCURACY_OK = 0.5

/**
 * The one accuracy rule: green from 80%, amber from 50%, red below.
 * `ratio` is 0–1 (correct / answered). No answers yet (NaN, Infinity) is `neutral`.
 */
export function accuracyTone(ratio: number): StatusTone | 'neutral' {
  if (!Number.isFinite(ratio)) return 'neutral'
  if (ratio >= ACCURACY_GOOD) return 'success'
  if (ratio >= ACCURACY_OK) return 'warning'
  return 'danger'
}

/** Same rule for a fraction: `accuracyToneOf(4, 5)`. Zero answered is `neutral`. */
export function accuracyToneOf(correct: number, total: number): StatusTone | 'neutral' {
  return total > 0 ? accuracyTone(correct / total) : 'neutral'
}

/** Text colour for a tone (numbers, icons, labels). */
export const toneText: Record<Tone, string> = {
  success: 'text-success',
  warning: 'text-warning',
  danger: 'text-danger',
  neutral: 'text-text',
  accent: 'text-accent',
}

/** Solid fill for a tone (progress fills, dots, chart bars). */
export const toneFill: Record<Tone, string> = {
  success: 'bg-success',
  warning: 'bg-warning',
  danger: 'bg-danger',
  neutral: 'bg-text-muted',
  accent: 'bg-accent',
}

/** Tinted fill plus readable text on it (badges, banners, icon tiles). */
export const toneSoft: Record<Tone, string> = {
  success: 'bg-success-soft text-on-success-soft',
  warning: 'bg-warning-soft text-on-warning-soft',
  danger: 'bg-danger-soft text-on-danger-soft',
  neutral: 'bg-surface-2 text-text-2',
  accent: 'bg-accent-soft text-on-accent-soft',
}

/** Difficulty colours. Only for Easy / Medium / Hard of a problem; never for ratings or status. */
export const difficultyText: Record<Difficulty, string> = {
  Easy: 'text-diff-easy',
  Medium: 'text-diff-medium',
  Hard: 'text-diff-hard',
}
export const difficultyFill: Record<Difficulty, string> = {
  Easy: 'bg-diff-easy',
  Medium: 'bg-diff-medium',
  Hard: 'bg-diff-hard',
}
export const difficultySoft: Record<Difficulty, string> = {
  Easy: 'bg-diff-easy-soft text-diff-easy',
  Medium: 'bg-diff-medium-soft text-diff-medium',
  Hard: 'bg-diff-hard-soft text-diff-hard',
}

/**
 * Review-rating colours: Again red, Hard violet, Good green, Easy blue. Hard is deliberately not
 * amber or red, so a "Hard" rating never looks like a Hard (red) or Medium (amber) problem.
 */
export const ratingText: Record<RatingName, string> = {
  again: 'text-rate-again',
  hard: 'text-rate-hard',
  good: 'text-rate-good',
  easy: 'text-rate-easy',
}
export const ratingSoft: Record<RatingName, string> = {
  again: 'bg-rate-again-soft text-on-rate-again-soft',
  hard: 'bg-rate-hard-soft text-on-rate-hard-soft',
  good: 'bg-rate-good-soft text-on-rate-good-soft',
  easy: 'bg-rate-easy-soft text-on-rate-easy-soft',
}

/**
 * Tech card chips. The Java version is a fact about the code (accent-soft, like pattern chips);
 * the company type is a hint about who asks it (neutral). Neither is a status, so never green, amber or red.
 */
export function cardTagTone(kind: 'version' | 'company'): Tone {
  return kind === 'version' ? 'accent' : 'neutral'
}
