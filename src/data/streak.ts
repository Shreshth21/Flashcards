import { addDays } from '../srs/day'

/** Consecutive days with a review, ending today (or yesterday if today isn't done yet). */
export function streakFrom(days: Set<string>, today: string): number {
  let streak = 0
  let d = days.has(today) ? today : addDays(today, -1)
  while (days.has(d)) {
    streak++
    d = addDays(d, -1)
  }
  return streak
}
