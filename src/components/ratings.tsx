import type { ReactNode } from 'react'
import type { RatingName } from '../data/types'
import { ratingSoft } from '../lib/tone'
import { KeyHints } from './ui'

/** The four ratings, in order. Colours come from lib/tone (Again red, Hard violet, Good green, Easy blue). */
const RATINGS: { r: RatingName; label: string }[] = [
  { r: 'again', label: 'Again' },
  { r: 'hard', label: 'Hard' },
  { r: 'good', label: 'Good' },
  { r: 'easy', label: 'Easy' },
]

/** The rating row of a review: four tinted buttons, each with the label and a hint (the next interval). */
export function RatingButtons({ hint, onRate }: { hint: (r: RatingName) => string; onRate: (r: RatingName) => void }) {
  return (
    <div className="grid grid-cols-4 gap-2 lg:gap-3">
      {RATINGS.map(({ r, label }, i) => (
        <button
          key={r}
          type="button"
          onClick={() => onRate(r)}
          aria-keyshortcuts={String(i + 1)}
          className={`flex h-14 flex-col items-center justify-center rounded-control transition hover:brightness-125 focus-visible:outline-offset-2 lg:h-16 ${ratingSoft[r]}`}
        >
          <span className="text-body font-bold">{label}</span>
          <span className="text-micro font-normal opacity-85">{hint(r)}</span>
        </button>
      ))}
    </div>
  )
}

/**
 * The bottom of a revealed card: the question, the four ratings, and the keys. Phones: pinned to
 * the bottom of the screen. Tablets: in the flow. Laptops: pinned again, centred under the card,
 * so rating is one key or click away however long the answer is.
 */
export function RatingBar({ prompt, hint, onRate }: { prompt: ReactNode; hint: (r: RatingName) => string; onRate: (r: RatingName) => void }) {
  return (
    <div className="pb-safe sticky bottom-0 z-sticky -mx-4 flex flex-col gap-2 border-t border-border bg-bg/95 px-4 pt-3 backdrop-blur md:static md:mx-0 md:border-0 md:bg-transparent md:px-0 md:pt-0 md:pb-2 md:backdrop-blur-none lg:sticky lg:-mx-8 lg:border-t lg:bg-bg/95 lg:px-8 lg:pt-4 lg:pb-5 lg:backdrop-blur">
      <div className="flex flex-col gap-2 lg:mx-auto lg:w-full lg:max-w-2xl">
        <p className="text-center text-small text-text-muted">{prompt}</p>
        <RatingButtons onRate={onRate} hint={hint} />
        <KeyHints
          keys={[
            ['1', 'Again'],
            ['2', 'Hard'],
            ['3', 'Good'],
            ['4', 'Easy'],
            ['←', 'back'],
            ['Esc', 'end'],
          ]}
        />
      </div>
    </div>
  )
}
