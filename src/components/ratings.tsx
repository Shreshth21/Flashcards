import type { RatingName } from '../data/types'
import { ratingSoft } from '../lib/tone'

/** The four ratings, in order. Colours come from lib/tone (Again red, Hard violet, Good green, Easy blue). */
export const RATINGS: { r: RatingName; label: string }[] = [
  { r: 'again', label: 'Again' },
  { r: 'hard', label: 'Hard' },
  { r: 'good', label: 'Good' },
  { r: 'easy', label: 'Easy' },
]

/** The rating row of a review: four tinted buttons, each with the label and a hint (the next interval). */
export function RatingButtons({ hint, onRate }: { hint: (r: RatingName) => string; onRate: (r: RatingName) => void }) {
  return (
    <div className="grid grid-cols-4 gap-2">
      {RATINGS.map(({ r, label }) => (
        <button
          key={r}
          type="button"
          onClick={() => onRate(r)}
          className={`flex h-14 flex-col items-center justify-center rounded-control transition hover:brightness-125 ${ratingSoft[r]}`}
        >
          <span className="text-body font-bold">{label}</span>
          <span className="text-micro font-normal opacity-85">{hint(r)}</span>
        </button>
      ))}
    </div>
  )
}
