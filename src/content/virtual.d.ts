declare module 'virtual:content-index' {
  export const problems: Record<string, { tags: string[] }>
  export const chapters: Record<string, { blurb: string; readMinutes: number; cards: { id: string; q: string }[]; hasDesign: boolean; usedIn?: { chapter: string; note: string }[] }>
}
