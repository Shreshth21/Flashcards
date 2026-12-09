import { useSyncExternalStore } from 'react'

/** The laptop breakpoint (Tailwind `lg`, 64rem). Layouts that change structure, not just style, read it here. */
export const LAPTOP = '(min-width: 64rem)'

/** Whether a media query matches, kept in sync. Read synchronously on first render, so there is no flash. */
export function useMedia(query: string): boolean {
  return useSyncExternalStore(
    (cb) => {
      const m = window.matchMedia(query)
      m.addEventListener('change', cb)
      return () => m.removeEventListener('change', cb)
    },
    () => window.matchMedia(query).matches,
    () => false,
  )
}

export const isLaptop = () => typeof window !== 'undefined' && window.matchMedia(LAPTOP).matches
