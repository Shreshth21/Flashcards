/** The decks built from chapters (HLD and LLD), looked up by deck id. */
import type { ChapterDeck } from './chapterDeck'
import { lld } from './lld'
import { sd } from './sd'

export const chapterDecks: ChapterDeck[] = [sd, lld]
const byId = new Map(chapterDecks.map((d) => [d.id, d]))

/** The chapter deck with this id, or undefined for DSA. */
export function chapterDeckOf(id: string): ChapterDeck | undefined {
  return byId.get(id)
}
