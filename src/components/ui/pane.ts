import { createContext, useContext } from 'react'

/**
 * Which pane of a laptop split a page renders in (see BrowseSplit): `list` (the Browse list on
 * the left), `detail` (the page opened beside it), or null for an ordinary full page.
 */
export type PaneRole = 'list' | 'detail' | null
export const PaneContext = createContext<PaneRole>(null)
export const usePane = () => useContext(PaneContext)
