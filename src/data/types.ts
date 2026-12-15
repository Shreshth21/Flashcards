import type { CompanyFocus } from '../content/tech'

export type SolveQuality = 'solo' | 'hint' | 'watched'
export type RatingName = 'again' | 'hard' | 'good' | 'easy'

/** Serializable FSRS card state (dates as epoch ms). */
export interface FsrsState {
  due: number
  stability: number
  difficulty: number
  elapsed_days: number
  scheduled_days: number
  learning_steps: number
  reps: number
  lapses: number
  state: number
  last_review?: number
}

export interface CardState {
  /** `${deck}:${slug}` */
  key: string
  deck: string
  slug: string
  solved: boolean
  solvedAt?: number
  solveQuality?: SolveQuality
  /** How the card was marked solved: in the app one at a time, a bulk/category tick, or a LeetCode import.
   *  Missing on older data; see `isBacklogCard`. */
  source?: 'app' | 'bulk' | 'import'
  fsrs?: FsrsState
  lastRating?: RatingName
  note?: string
  updatedAt: number
}

export interface ReviewLog {
  id: string
  deck: string
  slug: string
  rating: RatingName
  reviewedAt: number
  /** Day bucket (YYYY-MM-DD) using the user's day-start hour. */
  day: string
  durationMs: number
  sessionId: string
  /** Extra-practice rows only (decks `practice:<deck>`, `drill:patterns`, `drill:estimation`): which activity produced them. */
  mode?: string
  /** Pattern drill: the pattern picked (or 'timeout') and the expected one. Estimation drill: your number and ours (base units). */
  answer?: string
  expected?: string
  /** Pattern drill: the problem title was revealed before answering (not counted in recognition accuracy). */
  titleShown?: boolean
}

export type SessionOrder = 'warmup' | 'weakest' | 'shuffle'
export type CodeView = 'pseudo' | 'java'

export interface Settings {
  cardsPerDay: number
  newPerDay: number
  order: SessionOrder
  codeView: CodeView
  dayStartHour: number
  /** Keep solutions hidden on problems not yet marked solved. */
  hideUnsolved: boolean
  /** System Design deck: total cards per day, and how many of them may be new. */
  sdCardsPerDay: number
  sdNewPerDay: number
  /** Catch-up: while imported/bulk-marked problems are still waiting for their first review,
   *  allow this many new cards a day instead of `newPerDay`. Turns itself off when the backlog is done. */
  catchUp: boolean
  catchUpNewPerDay: number
  /** A big import just happened and the catch-up offer hasn't been answered yet. */
  catchUpOffer: boolean
  /** Optional goal dates (YYYY-MM-DD), per deck: Revise shows whether the daily limits get you there. */
  goalDate: string | null
  sdGoalDate: string | null
  /** LLD deck: total cards per day, how many may be new, and its goal date. */
  lldCardsPerDay: number
  lldNewPerDay: number
  lldGoalDate: string | null
  /** Tech deck: total cards per day, how many may be new, its goal date, and the company type its plan focuses on. */
  techCardsPerDay: number
  techNewPerDay: number
  techGoalDate: string | null
  techFocus: CompanyFocus
}

export const DEFAULT_SETTINGS: Settings = {
  cardsPerDay: 5,
  newPerDay: 1,
  order: 'warmup',
  codeView: 'pseudo',
  dayStartHour: 4,
  hideUnsolved: true,
  sdCardsPerDay: 8,
  sdNewPerDay: 4,
  catchUp: false,
  catchUpNewPerDay: 3,
  catchUpOffer: false,
  goalDate: null,
  sdGoalDate: null,
  lldCardsPerDay: 6,
  lldNewPerDay: 3,
  lldGoalDate: null,
  techCardsPerDay: 3,
  techNewPerDay: 1,
  techGoalDate: null,
  techFocus: 'all',
}

/** The fixed list of cards picked for one day. */
export interface DayPlan {
  key: string // `${deck}:${day}`
  day: string
  slugs: string[]
  /** Version of the picking rules that built it. */
  rules?: number
}
