import type { Visual } from '../visual/types'

export type Difficulty = 'Easy' | 'Medium' | 'Hard'

export interface Category {
  id: string
  name: string
  order: number
  count: number
}

/** One row of the deck catalog: every problem in the deck, written or not. */
export interface CatalogEntry {
  slug: string
  id: number
  title: string
  difficulty: Difficulty
  category: string
  order: number
}

export interface Approach {
  name: string
  idea: string
  time: string
  space: string
  pseudocode: string[]
  java: string
  optimal?: boolean
  source: 'notes' | 'added'
  /** Who wrote the Java: transcribed from the user's own notes, or written by Claude. */
  codeBy?: 'you' | 'claude'
  /** Plain-English notes on changes made to the user's code so it compiles and is correct. */
  fixes?: string[]
}

export interface Example {
  input: string
  output: string
  explanation?: string
}

/** Full content for one problem: content/<deck>/<slug>.json */
export interface ProblemContent {
  slug: string
  tags: string[]
  summary: string
  examples: Example[]
  constraints: string[]
  pattern: { names: string[]; insight: string }
  approaches: Approach[]
  pitfalls: string[]
  /** Step-by-step walkthrough of the optimal approach. */
  visual?: Visual
}

export type Problem = CatalogEntry & {
  content?: ProblemContent
  leetcodeUrl: string
  videoUrl: string
}
