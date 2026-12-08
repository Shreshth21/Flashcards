import type { RatingName } from '../data/types'

/** The four rating buttons, in order. */
export const RATINGS: { r: RatingName; label: string; cls: string }[] = [
  { r: 'again', label: 'Again', cls: 'bg-[#3A1A1C] text-[#FFB3B5]' },
  { r: 'hard', label: 'Hard', cls: 'bg-[#3A2E14] text-[#F6CF8A]' },
  { r: 'good', label: 'Good', cls: 'bg-[#143326] text-[#9FE6C6]' },
  { r: 'easy', label: 'Easy', cls: 'bg-accent-soft text-[#C3CEFF]' },
]
