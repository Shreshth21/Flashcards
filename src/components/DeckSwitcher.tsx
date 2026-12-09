import type { ReactNode } from 'react'
import { DECKS, setDeck, useDeck } from '../data/deck'
import { PageHeader, Segmented } from './ui'

/** Small DSA / System Design pill that sits next to the page title. Remembered per device. */
export function DeckSwitcher() {
  const deck = useDeck()
  return <Segmented size="sm" label="Deck" value={deck} onChange={setDeck} options={DECKS.map((d) => ({ value: d.id, label: d.short }))} />
}

/**
 * Tab page header with the deck pill: the shared PageHeader (title and pill on one row, the
 * optional `overline` text, e.g. the date, as a subtitle under the title) so the title sits at the
 * same height on every tab.
 */
export function DeckHeader({ title, overline, aside }: { title: string; overline?: string; aside?: ReactNode }) {
  return (
    <PageHeader
      title={title}
      subtitle={overline}
      aside={
        <>
          {aside}
          <DeckSwitcher />
        </>
      }
    />
  )
}
