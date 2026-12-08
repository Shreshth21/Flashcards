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

/**
 * useLiveQuery that renders its previous result immediately on remount. When the key changes
 * (switching decks), useLiveQuery would hand back the old key's result for a frame, so results
 * are tagged with their key and anything stale falls back to what is remembered for the new key.
 */
export function useCachedLiveQuery<T>(key: string, query: () => Promise<T> | T, deps: unknown[]): T | undefined {
  const live = useLiveQuery(async () => ({ key, value: remember(key, await query()) }), deps)
  return live && live.key === key ? live.value : remembered<T>(key)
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
