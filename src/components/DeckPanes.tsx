import { useEffect, useState, type ReactNode } from 'react'
import { DECK } from '../content'
import { SD_DECK } from '../content/sd'
import { useDeck } from '../data/deck'

/**
 * Shows the screen for the current deck, and keeps the other deck's screen mounted
 * but hidden (it is warmed up shortly after the first paint). Switching decks is then
 * instant: no remount, no data arriving in stages, no layout jump.
 */
/** After the first warm-up, later visits mount both decks straight away. */
let warmedOnce = false

export function DeckPanes({ dsa, sd }: { dsa: () => ReactNode; sd: () => ReactNode }) {
  const deck = useDeck()
  const isSD = deck === SD_DECK
  const [warm, setWarm] = useState(warmedOnce)
  useEffect(() => {
    if (warm) return
    const id = setTimeout(() => {
      warmedOnce = true
      setWarm(true)
    }, 400)
    return () => clearTimeout(id)
  }, [warm])
  const showDSA = !isSD || warm
  const showSD = isSD || warm
  return (
    <>
      {showDSA && <div hidden={isSD} data-deck={DECK}>{dsa()}</div>}
      {showSD && <div hidden={!isSD} data-deck={SD_DECK}>{sd()}</div>}
    </>
  )
}
