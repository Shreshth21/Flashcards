declare module 'virtual:content-index' {
  import type { IndexEntry } from './chapterDeck'
  export const problems: Record<string, { tags: string[] }>
  export const chapters: Record<string, IndexEntry>
  export const lld: Record<string, IndexEntry>
  export const tech: Record<string, IndexEntry>
}
