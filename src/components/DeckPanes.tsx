import { useEffect, useState, type ReactNode } from 'react'
import { DECK } from '../content'
import { LLD_DECK } from '../content/lld'
import { SD_DECK } from '../content/sd'
import { TECH_DECK } from '../content/tech'
import { useDeck } from '../data/deck'

/**
 * Shows the screen for the current deck, and keeps the other decks' screens mounted
 * but hidden (they are warmed up shortly after the first paint). Switching decks is then
 * instant: no remount, no data arriving in stages, no layout jump.
 */
/** After the first warm-up, later visits mount every deck straight away. */
let warmedOnce = false

export function DeckPanes({ dsa, sd, lld, tech }: { dsa: () => ReactNode; sd: () => ReactNode; lld: () => ReactNode; tech: () => ReactNode }) {
  const deck = useDeck()
  const [warm, setWarm] = useState(warmedOnce)
  useEffect(() => {
    if (warm) return
    const id = setTimeout(() => {
      warmedOnce = true
      setWarm(true)
    }, 400)
    return () => clearTimeout(id)
  }, [warm])
  const panes: [string, () => ReactNode][] = [
    [DECK, dsa],
    [SD_DECK, sd],
    [LLD_DECK, lld],
    [TECH_DECK, tech],
  ]
  return (
    <>
      {panes.map(([id, render]) =>
        deck === id || warm ? (
          <div key={id} hidden={deck !== id} data-deck={id}>
            {render()}
          </div>
        ) : null,
      )}
    </>
  )
}
