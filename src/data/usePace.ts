import { useLiveQuery } from 'dexie-react-hooks'
import { useEffect } from 'react'
import { DECK } from '../content'
import { goalFor, limitsFor, limitsPatch, saveSettings } from './actions'
import { useRememberedState } from './cache'
import { db } from './db'
import { computeForecast, computePacing, type Forecast, type Pacing } from './forecast'
import { useSettings } from './hooks'

export interface Limits {
  cardsPerDay: number
  newPerDay: number
}

/** Cheap counters that change whenever cards or reviews do. */
const useStamp = () => useLiveQuery(async () => `${await db.cards.count()}:${await db.reviews.count()}`, [], '')

/** Forecast at the current daily limits, kept in memory so revisits render at once. */
export function useForecast(deck: string): Forecast | null {
  const settings = useSettings()
  const stamp = useStamp()
  const [cached, setF] = useRememberedState<Forecast>(`forecast:${deck}`)
  useEffect(() => {
    let live = true
    const t = setTimeout(() => {
      computeForecast(deck).then((r) => live && setF(r))
    }, 50)
    return () => {
      live = false
      clearTimeout(t)
    }
  }, [deck, stamp, settings, setF])
  return cached ?? null
}

/** Pacing for a deck's goal date, recomputed when cards, reviews or settings change. */
export function usePacing(deck: string) {
  const settings = useSettings()
  const dsa = deck === DECK
  const goal = goalFor(settings, deck)
  const stamp = useStamp()
  const [cachedPacing, setP] = useRememberedState<Pacing>(`pacing:${deck}`)
  useEffect(() => {
    if (!goal) return
    let live = true
    const t = setTimeout(() => {
      computePacing(deck, goal).then((r) => live && setP(r))
    }, 120)
    return () => {
      live = false
      clearTimeout(t)
    }
  }, [deck, goal, stamp, settings, setP])
  // A result for an earlier goal date is stale until the new one arrives.
  const p = goal && cachedPacing?.goal === goal ? cachedPacing : null
  const current: Limits = limitsFor(settings, deck)
  const apply = (n: Limits) => saveSettings(limitsPatch(deck, n))
  return { dsa, goal, p, current, apply }
}
