import { DECKS, setDeck, useDeck } from '../data/deck'

/** Compact DSA / System Design toggle used on Today, Browse and Stats. Remembered per device. */
export function DeckSwitcher({ className = '' }: { className?: string }) {
  const deck = useDeck()
  return (
    <div role="radiogroup" aria-label="Deck" className={`flex rounded-[10px] border border-line bg-surface p-[3px] md:w-[300px] ${className}`}>
      {DECKS.map((d) => (
        <button
          key={d.id}
          type="button"
          role="radio"
          aria-checked={deck === d.id}
          onClick={() => setDeck(d.id)}
          className={`h-9 flex-1 rounded-lg px-3 text-[13px] font-semibold transition-colors ${deck === d.id ? 'bg-line-2 text-ink' : 'text-muted hover:text-ink'}`}
        >
          {d.short}
        </button>
      ))}
    </div>
  )
}
