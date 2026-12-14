/** The decks built from chapters (HLD, LLD and Tech), looked up by deck id. */
import type { ChapterDeck } from './chapterDeck'
import { lld } from './lld'
import { sd } from './sd'
import { tech } from './tech'

export const chapterDecks: ChapterDeck[] = [sd, lld, tech]
const byId = new Map(chapterDecks.map((d) => [d.id, d]))

/** The chapter deck with this id, or undefined for DSA. */
export function chapterDeckOf(id: string): ChapterDeck | undefined {
  return byId.get(id)
}
