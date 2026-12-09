/**
 * LLD deck: low-level design (machine coding) problems and the patterns and principles they use.
 *
 * Content: content/lld/catalog.json (problems numbered 1…, patterns from 101) and
 * content/lld/chapters/<slug>.json. A problem's "read" mark means solved. See chapterDeck.ts.
 */
import { lld as index } from 'virtual:content-index'
import catalogJson from '../../content/lld/catalog.json'
import { makeChapterDeck, type ChapterContent, type ChapterEntry } from './chapterDeck'

export const LLD_DECK = 'lld'

export const DIFFICULTIES = [
  { id: 'easy', label: 'Easy' },
  { id: 'medium', label: 'Medium' },
  { id: 'hard', label: 'Hard' },
] as const

export const lld = makeChapterDeck({
  id: LLD_DECK,
  route: 'lld',
  catalog: catalogJson.chapters as ChapterEntry[],
  index,
  loaders: import.meta.glob<ChapterContent>('../../content/lld/chapters/*.json', { import: 'default' }),
  label: (ch) => (ch.kind === 'block' ? (ch.group ?? 'Pattern') : (DIFFICULTIES.find((d) => d.id === ch.difficulty)?.label ?? 'Problem')),
})

/** The pattern groups, in the order Browse lists them. */
export const LLD_GROUPS = ['Principles', 'OOP basics', 'Creational', 'Structural', 'Behavioural', 'Concurrency']
