import { Suspense, useEffect, useState, type ReactNode } from 'react'
import { Outlet, useLocation, useNavigationType } from 'react-router-dom'
import { BROWSE_STATE, LIST, ListSearch, readKeys, readList, writeKeys } from './browseList'
import { EmptyState, ButtonLink, PaneContext } from './ui'
import { LAPTOP, useMedia } from '../lib/media'
import { useDeck } from '../data/deck'
import { LLD_DECK, lld } from '../content/lld'
import { SD_DECK, chapters } from '../content/sd'
import { TECH_DECK, tech } from '../content/tech'
import { problems } from '../content'
import { useCards } from '../data/hooks'

/*
 * Browse on laptops (lg and up) is master-detail: the list stays on the left and a problem,
 * pattern, chapter or topic opens on the right. The URL still changes (/p/…, /pattern/…, /sd/…, /lld/…, /tech/…), so
 * Back, reloads and shared links work. Phones and tablets never see this: there the routes render
 * as full pages, exactly as before.
 *
 * A detail page opens in the split when it was opened from the Browse list (link state
 * `{ browse: true }`) or from a page already shown in the split. Opened from anywhere else (a
 * review, Stats, Revise) it is a full page. The choice is kept per history entry, so Back and
 * Forward put each page back the way it was.
 */

export function BrowseSplit({ list }: { list: ReactNode }) {
  const laptop = useMedia(LAPTOP)
  const location = useLocation()
  const navType = useNavigationType()
  const isList = location.pathname === '/browse'
  const [listSearch, setListSearch] = useState(readList)
  // Whether the page shown before this one (under this layout) was split. Unmounting resets it,
  // so a detail page opened from elsewhere is a full page.
  const [lastSplit, setLastSplit] = useState(false)

  const state = location.state as { browse?: boolean } | null
  let split = false
  if (laptop) {
    if (isList || state?.browse) split = true
    else if (navType === 'POP') split = readKeys().includes(location.key)
    // A link inside the split's detail pane keeps the split.
    else split = lastSplit
  }
  if (split !== lastSplit) setLastSplit(split)

  useEffect(() => {
    if (!split || isList) return
    const keys = readKeys()
    if (!keys.includes(location.key)) writeKeys([...keys, location.key])
  }, [split, isList, location.key])

  useEffect(() => {
    if (!isList) return
    // oxlint-disable-next-line react/set-state-in-effect
    setListSearch(location.search)
    try {
      sessionStorage.setItem(LIST, location.search)
    } catch {
      /* storage unavailable */
    }
  }, [isList, location.search])

  if (!split) return <Outlet />
  return (
    <div className="flex w-full">
      <ListSearch.Provider value={isList ? location.search : listSearch}>
        <PaneContext.Provider value="list">
          <div data-scroll-pane className="sticky top-0 h-dvh w-96 flex-none overflow-y-auto overscroll-contain border-r border-border xl:w-md">
            {list}
          </div>
        </PaneContext.Provider>
      </ListSearch.Provider>
      <PaneContext.Provider value="detail">
        <div className="flex min-w-0 flex-1 flex-col">{isList ? (
            <Placeholder search={location.search} />
          ) : (
            <Suspense fallback={null}>
              <Outlet />
            </Suspense>
          )}</div>
      </PaneContext.Provider>
    </div>
  )
}

/** The right pane before anything is picked: what opens here, and a shortcut to the next thing to do. */
function Placeholder({ search }: { search: string }) {
  const deck = useDeck()
  const sd = deck === SD_DECK
  const cards = useCards(sd || deck === LLD_DECK || deck === TECH_DECK ? deck : undefined)
  const view = new URLSearchParams(search).get('view')
  let title: string
  let text: string
  let next: { to: string; label: string } | undefined
  if (deck === TECH_DECK) {
    title = 'Pick a topic'
    text = 'Its one-glance overview, the cards with their answers and the cheat sheet open here, beside the list.'
    const unread = cards ? tech.chapters.find((c) => !cards.get(c.slug)?.solved) : undefined
    if (unread) next = { to: tech.chapterPath(unread.slug), label: `Next to read: ${unread.title}` }
  } else if (deck === LLD_DECK) {
    const patterns = view === 'patterns'
    title = patterns ? 'Pick a pattern' : 'Pick a problem'
    text = patterns
      ? 'When to use it, a Java sketch, its look-alikes and the problems that use it open here.'
      : 'What to ask first, the classes and key decisions, the diagrams and the full Java solution open here.'
    const todo = cards ? lld.chapters.find((c) => c.hasContent && !cards.get(c.slug)?.solved) : undefined
    if (!patterns && todo) next = { to: lld.chapterPath(todo.slug), label: `Next to solve: ${todo.title}` }
  } else if (sd) {
    const blocks = view === 'blocks' || view === 'grid'
    title = blocks ? 'Pick a building block' : 'Pick a chapter'
    text = blocks
      ? 'Its recap, cards, diagram and the chapters that use it open here, beside the list.'
      : 'Its recap, cards, diagrams and design walkthrough open here, beside the list.'
    const unread = cards ? chapters.find((c) => !cards.get(c.slug)?.solved) : undefined
    if (!blocks && unread) next = { to: `/sd/${unread.slug}`, label: `Next to read: ${unread.title}` }
  } else if (view === 'patterns') {
    title = 'Pick a pattern'
    text = 'When to reach for it, a code skeleton, the usual traps and every problem that uses it open here.'
  } else {
    title = 'Pick a problem'
    text = 'Its statement, approaches and walkthrough open here, beside the list.'
    const todo = cards ? [...problems].sort((a, b) => a.order - b.order).find((p) => !cards.get(p.slug)?.solved) : undefined
    if (todo) next = { to: `/p/${todo.slug}`, label: `Next to solve: ${todo.title}` }
  }
  return (
    <div className="flex min-h-dvh flex-col px-8 py-8">
      <EmptyState
        slot
        title={title}
        action={
          next && (
            <ButtonLink to={next.to} state={BROWSE_STATE} variant="secondary">
              {next.label}
            </ButtonLink>
          )
        }
      >
        {text}
      </EmptyState>
    </div>
  )
}
