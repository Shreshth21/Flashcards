import type { Panel, Visual } from '../visual/types'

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
  /** Step-by-step walkthrough of this approach. */
  visual?: Visual
}

export interface Example {
  input: string
  output: string
  explanation?: string
}

export interface EdgeCase {
  /** Plain words, e.g. "One element, target missing". */
  name: string
  /** One line: `input → output`. */
  io: string
  /** The concrete bug this input catches. */
  why: string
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
  /** Inputs worth saying out loud in an interview: each one's input and output, and the bug it catches. */
  edgeCases: EdgeCase[]
  /** Static picture of the first example's input (tree, list, graph, grid or intervals). Never shows the answer. */
  exampleDiagram?: { caption?: string; panels: Panel[] }
}

export type Problem = CatalogEntry & {
  /** True when a write-up exists; load it with loadProblem / useProblemContent. */
  hasContent: boolean
  /** Tags from the write-up (empty without one). */
  tags: string[]
  leetcodeUrl: string
  videoUrl: string
}
