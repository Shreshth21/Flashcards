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
  /** Extra-practice rows only (decks `practice:<deck>` and `drill:patterns`): which activity produced them. */
  mode?: string
  /** Pattern drill: the pattern picked (or 'timeout') and the expected one. */
  answer?: string
  expected?: string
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
}

/** The fixed list of cards picked for one day. */
export interface DayPlan {
  key: string // `${deck}:${day}`
  day: string
  slugs: string[]
}
