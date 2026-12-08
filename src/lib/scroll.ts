import { useEffect, useLayoutEffect, useRef } from 'react'
import { useLocation, useNavigationType } from 'react-router-dom'

/*
 * Two small pieces of scroll behaviour:
 *  - lockScroll(): freezes the page behind a sheet. `overflow: hidden` alone is
 *    ignored by iOS Safari, so the body is pinned with position: fixed at the
 *    current offset and put back on unlock. Ref-counted for stacked sheets.
 *  - useScrollRestoration(): new pages open at the top; Back/Forward return to
 *    where that history entry was left. Positions are kept per entry key in
 *    sessionStorage so they survive a reload.
 */

let locks = 0
let lockedY = 0

export function isScrollLocked() {
  return locks > 0
}

export function lockScroll() {
  if (locks++ > 0) return
  lockedY = window.scrollY
  const s = document.body.style
  s.position = 'fixed'
  s.top = `-${lockedY}px`
  s.left = '0'
  s.right = '0'
  s.width = '100%'
}

export function unlockScroll() {
  if (locks === 0 || --locks > 0) return
  const s = document.body.style
  s.position = s.top = s.left = s.right = s.width = ''
  window.scrollTo(0, lockedY)
}

/** Current page offset, even while a sheet has the body pinned. */
function pageY() {
  return locks > 0 ? lockedY : window.scrollY
}

const STORE = 'scroll-positions'

function readStore(): Record<string, number> {
  try {
    return JSON.parse(sessionStorage.getItem(STORE) ?? '{}') as Record<string, number>
  } catch {
    return {}
  }
}

function writeStore(map: Record<string, number>) {
  try {
    const keys = Object.keys(map)
    // Keep the newest 50 entries; history rarely goes deeper than that.
    for (const k of keys.slice(0, Math.max(0, keys.length - 50))) delete map[k]
    sessionStorage.setItem(STORE, JSON.stringify(map))
  } catch {
    /* storage full or unavailable: restoration just falls back to the top */
  }
}

export function useScrollRestoration() {
  const location = useLocation()
  const type = useNavigationType()
  const positions = useRef<Record<string, number>>(readStore())
  const current = useRef(location.key)
  const path = useRef(location.pathname)

  useEffect(() => {
    if ('scrollRestoration' in history) history.scrollRestoration = 'manual'
    let frame = 0
    const onScroll = () => {
      if (frame || isScrollLocked()) return
      frame = requestAnimationFrame(() => {
        frame = 0
        if (isScrollLocked()) return
        positions.current[current.current] = window.scrollY
      })
    }
    const save = () => {
      positions.current[current.current] = pageY()
      writeStore(positions.current)
    }
    window.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('pagehide', save)
    return () => {
      window.removeEventListener('scroll', onScroll)
      window.removeEventListener('pagehide', save)
      cancelAnimationFrame(frame)
    }
  }, [])

  useLayoutEffect(() => {
    if (current.current === location.key) return
    // The page we're leaving was recorded by the scroll listener; reading scrollY
    // here would be wrong, as the new page is already in the DOM and may be shorter.
    if (isScrollLocked()) positions.current[current.current] = pageY()
    current.current = location.key
    writeStore(positions.current)
    const samePage = path.current === location.pathname
    path.current = location.pathname
    // A tab or filter change on the same page (a search-param replace) keeps your place.
    if (type !== 'POP' && samePage) return

    const target = type === 'POP' ? (positions.current[location.key] ?? 0) : 0
    window.scrollTo(0, target)
    if (target === 0) return
    // Lazy routes and cached data can grow the page over a few frames: keep
    // trying until it is tall enough, or the user starts scrolling themselves.
    let tries = 0
    let raf = 0
    const retry = () => {
      if (Math.abs(window.scrollY - target) < 2 || tries++ > 90) return
      window.scrollTo(0, target)
      raf = requestAnimationFrame(retry)
    }
    raf = requestAnimationFrame(retry)
    const stop = () => (tries = 999)
    window.addEventListener('touchstart', stop, { once: true, passive: true })
    window.addEventListener('wheel', stop, { once: true, passive: true })
    return () => {
      cancelAnimationFrame(raf)
      window.removeEventListener('touchstart', stop)
      window.removeEventListener('wheel', stop)
    }
  }, [location.key, location.pathname, type])
}
