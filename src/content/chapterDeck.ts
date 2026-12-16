/**
 * A "chapter deck": readable units (book chapters, LLD problems, Tech topics) and shared units (building
 * blocks, LLD patterns), each with reviewable cards. The HLD deck (sd.ts), the LLD deck (lld.ts) and the
 * Tech deck (tech.ts) are all built by makeChapterDeck from their own catalog, build-time index and
 * on-demand loaders.
 *
 * Progress keys (CardState.slug, stored as `<deck>:<slug>`):
 *   <chapter>            the chapter itself: solved = "marked as read" (LLD: solved), plus its note. No FSRS state.
 *   <chapter>/<cardId>   one reviewable card (concept cards c01…, the design card "design", the "ask" card).
 */
import { useEffect, useState } from 'react'
import type { Visual } from '../visual/types'


export interface RecapSection {
  heading: string
  /** Short paragraphs. */
  body?: string[]
  bullets?: string[]
}

export interface ConceptCard {
  id: string
  q: string
  /** One or two sentences. */
  a: string
  bullets?: string[]
  /** Id of a chapter diagram that illustrates the answer. */
  diagram?: string
  /** A likely interviewer follow-up and a short answer. Doesn't affect rating. */
  followUp?: { q: string; a: string }
  /** Tech: a short snippet, shown with the answer when the code is the point. */
  code?: CardCode
  /** Tech: version tags ("Java 8", "Java 17+", "Java 21"). */
  tags?: string[]
  /** Tech: the kinds of company that ask it most (see tech.ts COMPANIES). */
  companies?: string[]
}

export interface CardCode {
  lang: CodeLang
  code: string
}

/** Languages the card snippets and cheat sheets are highlighted in. */
export type CodeLang = 'java' | 'sql' | 'ts'

/** One line of a chapter's cheat sheet: a term and the one thing to remember about it. */
export interface CheatRow {
  k: string
  v: string
}

export interface DesignStage {
  title: string
  /** What to say out loud before revealing. */
  prompt: string
  body?: string[]
  bullets?: string[]
  diagram?: string
}

export interface DesignCard {
  /** The interview question. */
  prompt: string
  stages: DesignStage[]
}

export interface Diagram {
  id: string
  title: string
  visual: Visual
}

/** A book chapter ('concept' or 'design') or a building block ('block': a recurring component shared by many chapters). */
export type ChapterKind = 'concept' | 'design' | 'block'

/** Where a building block shows up, with one line on how. */
export interface UsedIn {
  chapter: string
  note: string
}

/** A question to ask the interviewer before designing, and why it matters. */
export interface AskFirst {
  q: string
  why: string
}

/** One source file of a worked solution (LLD). `key` files are pinned at the top of the Code tab. */
export interface CodeFile {
  path: string
  code: string
  /** One line on what this file is for (shown for key files). */
  about?: string
  key?: boolean
}

export interface ChapterContent {
  slug: string
  title: string
  kind: ChapterKind
  /** One line shown in the chapter list. */
  blurb: string
  readMinutes: number
  recap: RecapSection[]
  cards: ConceptCard[]
  design?: DesignCard
  diagrams: Diagram[]
  /** Building blocks only: the chapters that use it. */
  usedIn?: UsedIn[]
  /** Source credit for adapted content. */
  credit?: { text: string; url: string }
  /** Questions to ask first (design chapters and LLD problems); reviewed as one "ask" card. */
  askFirst?: AskFirst[]
  /** LLD: the worked solution's source files, and how to run it. */
  code?: { language: string; files: CodeFile[]; run?: string }
  /** Tech: the compact cheat sheet (the recap is the chapter's one-glance overview). */
  cheat?: CheatRow[]
  /** Where the topic is taught in full, on another site. */
  lessons?: { title: string; url: string }[]
}

export interface ChapterEntry {
  slug: string
  title: string
  /** Position in the book (chapter number); building blocks are numbered from 101. */
  number: number
  kind: ChapterKind
  /** LLD problems: how hard it is. */
  difficulty?: 'easy' | 'medium' | 'hard'
  /** LLD patterns: the group it is listed under (Principles, Creational, …). Tech: the topic (Java, Spring, …). */
  group?: string
}

/** What the build-time index keeps of a card: enough for lists, scheduling and filters. */
export interface CardIndex {
  id: string
  q: string
  tags?: string[]
  companies?: string[]
}

/** A chapter as listed (from the build-time index); load the full text with loadChapter / useChapterContent. */
export type Chapter = ChapterEntry & {
  blurb: string
  readMinutes: number
  hasContent: boolean
  cardRefs: CardIndex[]
  hasDesign: boolean
  hasAsk: boolean
  usedIn: UsedIn[]
}

/** One reviewable card, known from the index (enough for scheduling, lists and stats). */
export interface SdCardRef {
  slug: string
  chapter: Chapter
  kind: 'concept' | 'design' | 'ask'
  id: string
  /** The question (concept cards), "<chapter>: design" (design card) or "<chapter>: what do you ask first?". */
  q: string
  /** Tech concept cards: version tags and company types. */
  tags?: string[]
  companies?: string[]
}

/** A card with its full text, once the chapter is loaded. */
export type SdCard =
  | (SdCardRef & { kind: 'concept'; content: ChapterContent; card: ConceptCard })
  | (SdCardRef & { kind: 'design'; content: ChapterContent; design: DesignCard })
  | (SdCardRef & { kind: 'ask'; content: ChapterContent; ask: AskFirst[] })


export interface IndexEntry {
  blurb: string
  readMinutes: number
  cards: CardIndex[]
  hasDesign: boolean
  hasAsk?: boolean
  usedIn?: UsedIn[]
}

export interface ChapterDeckConfig {
  id: string
  /** Route prefix for chapter pages (`/<route>/<slug>`) and the review screen (`/review/<route>`). */
  route: string
  catalog: ChapterEntry[]
  index: Record<string, IndexEntry>
  loaders: Record<string, () => Promise<ChapterContent>>
  /** "Ch. 4" / "Building block" for HLD; "Medium" / "Pattern" for LLD; the topic for Tech. */
  label: (ch: Pick<ChapterEntry, 'kind' | 'number' | 'difficulty' | 'group'>) => string
}

export const DESIGN_ID = 'design'
export const ASK_ID = 'ask'
export const cardSlug = (chapter: string, id: string) => `${chapter}/${id}`

export type ChapterDeck = ReturnType<typeof makeChapterDeck>

export function makeChapterDeck(cfg: ChapterDeckConfig) {
  const { index } = cfg
  /** Chapters and blocks: everything readable and reviewable. */
  const allChapters: Chapter[] = cfg.catalog
    .slice()
    .sort((a, b) => a.number - b.number)
    .map((c) => {
      const i = index[c.slug]
      return { ...c, blurb: i?.blurb ?? '', readMinutes: i?.readMinutes ?? 0, hasContent: !!i, cardRefs: i?.cards ?? [], hasDesign: !!i?.hasDesign, hasAsk: !!i?.hasAsk, usedIn: i?.usedIn ?? [] }
    })
  const chapters = allChapters.filter((c) => c.kind !== 'block')
  const blocks = allChapters.filter((c) => c.kind === 'block')
  const chapterBySlug = new Map(allChapters.map((c) => [c.slug, c]))

  /** Blocks used by a chapter, with the block's note for it. */
  function blocksUsedBy(chapter: string): { block: Chapter; note: string }[] {
    return blocks.flatMap((b) => b.usedIn.filter((u) => u.chapter === chapter).map((u) => ({ block: b, note: u.note })))
  }

  /** All reviewable cards of a chapter, in order (the ask card, concept cards, then the design card). */
  function cardsOf(chapter: Chapter): SdCardRef[] {
    const out: SdCardRef[] = []
    if (chapter.hasAsk) out.push({ slug: cardSlug(chapter.slug, ASK_ID), chapter, kind: 'ask', id: ASK_ID, q: `${chapter.title}: what do you ask first?` })
    out.push(...chapter.cardRefs.map((c): SdCardRef => ({ slug: cardSlug(chapter.slug, c.id), chapter, kind: 'concept', id: c.id, q: c.q, tags: c.tags, companies: c.companies })))
    if (chapter.hasDesign) out.push({ slug: cardSlug(chapter.slug, DESIGN_ID), chapter, kind: 'design', id: DESIGN_ID, q: `${chapter.title}: design` })
    return out
  }

  const cards: SdCardRef[] = allChapters.flatMap(cardsOf)
  const cardBySlug = new Map(cards.map((c) => [c.slug, c]))

  /** Chapters load on demand (one chunk each); the service worker keeps them all offline. */
  const loaderBySlug = new Map(Object.entries(cfg.loaders).map(([path, load]) => [path.split('/').pop()!.replace(/\.json$/, ''), load]))
  const cache = new Map<string, ChapterContent>()
  const pending = new Map<string, Promise<ChapterContent | undefined>>()

  function loadChapter(slug: string): Promise<ChapterContent | undefined> {
    const hit = cache.get(slug)
    if (hit) return Promise.resolve(hit)
    const inFlight = pending.get(slug)
    if (inFlight) return inFlight
    const load = loaderBySlug.get(slug)
    if (!load) return Promise.resolve(undefined)
    const p = load().then((c) => {
      cache.set(slug, c)
      pending.delete(slug)
      return c
    })
    pending.set(slug, p)
    return p
  }

  function preloadChapters(slugs: Iterable<string>) {
    for (const s of slugs) void loadChapter(s).catch(() => undefined)
  }

  /** The chapter's full content: undefined while loading, null if it has none. */
  function useChapterContent(slug: string | undefined): ChapterContent | null | undefined {
    const initial = () => (slug ? (cache.get(slug) ?? (chapterBySlug.get(slug)?.hasContent ? undefined : null)) : null)
    const [state, setState] = useState<{ slug?: string; content: ChapterContent | null | undefined }>(() => ({ slug, content: initial() }))
    useEffect(() => {
      if (!slug) return
      let live = true
      loadChapter(slug).then(
        (c) => live && setState({ slug, content: c ?? null }),
        () => live && setState({ slug, content: null }),
      )
      return () => {
        live = false
      }
    }, [slug])
    return state.slug === slug ? state.content : initial()
  }

  return {
    id: cfg.id,
    route: cfg.route,
    allChapters,
    chapters,
    blocks,
    chapterBySlug,
    blocksUsedBy,
    cardsOf,
    cards,
    cardBySlug,
    loadChapter,
    preloadChapters,
    useChapterContent,
    chapterLabel: cfg.label,
    /** Link to a chapter page, optionally on a tab. */
    chapterPath: (slug: string, tab?: string) => `/${cfg.route}/${slug}${tab ? `?tab=${tab}` : ''}`,
    reviewPath: `/review/${cfg.route}`,
  }
}

/** Attach the full text to a card reference. */
export function resolveCard(ref: SdCardRef, content: ChapterContent): SdCard | undefined {
  if (ref.kind === 'design') return content.design ? { ...ref, kind: 'design', content, design: content.design } : undefined
  if (ref.kind === 'ask') return content.askFirst?.length ? { ...ref, kind: 'ask', content, ask: content.askFirst } : undefined
  const card = content.cards.find((c) => c.id === ref.id)
  return card ? { ...ref, kind: 'concept', content, card } : undefined
}

export function diagramOf(content: ChapterContent | undefined, id: string | undefined): Diagram | undefined {
  return id ? content?.diagrams.find((d) => d.id === id) : undefined
}
