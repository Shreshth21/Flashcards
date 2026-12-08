import { useLiveQuery } from 'dexie-react-hooks'
import { useCallback, useReducer } from 'react'

/**
 * Last known results, kept in memory across screen changes. A screen that mounts again
 * (switching tabs or decks) starts from what it showed last time instead of an empty
 * "loading" frame, then quietly refreshes. This is what stops the flicker on navigation.
 */
const memory = new Map<string, unknown>()

export function remembered<T>(key: string): T | undefined {
  return memory.get(key) as T | undefined
}

export function remember<T>(key: string, value: T): T {
  memory.set(key, value)
  return value
}

/** useLiveQuery that renders its previous result immediately on remount. */
export function useCachedLiveQuery<T>(key: string, query: () => Promise<T> | T, deps: unknown[]): T | undefined {
  const live = useLiveQuery(async () => remember(key, await query()), deps)
  return live === undefined ? remembered<T>(key) : live
}

/** useState whose value survives remounts under the same key. */
export function useRememberedState<T>(key: string): [T | undefined, (v: T) => void] {
  const [, rerender] = useReducer((n: number) => n + 1, 0)
  const set = useCallback(
    (v: T) => {
      remember(key, v)
      rerender()
    },
    [key],
  )
  return [remembered<T>(key), set]
}
