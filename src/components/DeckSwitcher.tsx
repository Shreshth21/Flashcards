import type { ReactNode } from 'react'
import { DECKS, setDeck, useDeck } from '../data/deck'

/** Small DSA / System Design pill that sits next to the page title. Remembered per device. */
export function DeckSwitcher({ className = '' }: { className?: string }) {
  const deck = useDeck()
  return (
    <div role="radiogroup" aria-label="Deck" className={`inline-flex flex-none rounded-full border border-line bg-surface p-[3px] ${className}`}>
      {DECKS.map((d) => (
        <button
          key={d.id}
          type="button"
          role="radio"
          aria-checked={deck === d.id}
          onClick={() => setDeck(d.id)}
          className={`h-8 rounded-full px-3.5 text-[13px] font-semibold whitespace-nowrap transition-colors ${deck === d.id ? 'bg-line-2 text-ink' : 'text-muted hover:text-ink'}`}
        >
          {d.short}
        </button>
      ))}
    </div>
  )
}

/** Page header: optional overline, title, and the deck pill on the same row (wraps on narrow screens). */
export function DeckHeader({ title, overline, aside }: { title: string; overline?: string; aside?: ReactNode }) {
  return (
    <header className="flex flex-col gap-0.5 pt-1">
      {overline && <span className="text-[13px] text-muted">{overline}</span>}
      <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-3">
        <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">{title}</h1>
        <div className="flex items-center gap-3">
          {aside}
          <DeckSwitcher />
        </div>
      </div>
    </header>
  )
}
