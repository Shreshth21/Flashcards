import { createContext, useContext } from 'react'
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom'

/** Link state that opens a detail page beside the Browse list on laptops. */
export const BROWSE_STATE = { browse: true }

const STORE = 'browse-split'
export const LIST = 'browse-split-list'

export function readKeys(): string[] {
  try {
    const v: unknown = JSON.parse(sessionStorage.getItem(STORE) ?? '[]')
    return Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : []
  } catch {
    return []
  }
}
export function writeKeys(keys: string[]) {
  try {
    sessionStorage.setItem(STORE, JSON.stringify(keys.slice(-100)))
  } catch {
    /* storage unavailable: Back just opens full pages */
  }
}
export function readList(): string {
  try {
    return sessionStorage.getItem(LIST) ?? ''
  } catch {
    return ''
  }
}

/** The list's own search params (its view), while a detail page has the URL. */
export const ListSearch = createContext<string | null>(null)

/**
 * Search params for a Browse list. Inside the split they are the list's remembered params (the URL
 * belongs to the detail page), and changing them goes back to the list with the new params.
 */
export function useListParams(): [URLSearchParams, (next: Record<string, string>) => void] {
  const [params, setParams] = useSearchParams()
  const navigate = useNavigate()
  const { pathname } = useLocation()
  const list = useContext(ListSearch)
  if (list === null) return [params, (next) => setParams(next, { replace: true })]
  const search = new URLSearchParams(next0(list))
  return [
    search,
    (next) => {
      const q = new URLSearchParams(next).toString()
      navigate(`/browse${q ? `?${q}` : ''}`, { replace: pathname === '/browse' })
    },
  ]
}
const next0 = (s: string) => (s.startsWith('?') ? s.slice(1) : s)

