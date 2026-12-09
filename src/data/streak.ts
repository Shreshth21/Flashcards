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

export interface StripDay {
  /** YYYY-MM-DD */
  day: string
  /** Two-letter weekday: Mo, Tu, We, Th, Fr, Sa, Su. */
  weekday: string
  /** Day of the month. */
  date: number
  /** Reviewed this deck that day. */
  done: boolean
  today: boolean
}

const WEEKDAYS = ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa']

/** The rolling last seven days, oldest first and today last, whatever weekday today is. */
export function lastSevenDays(reviewDays: Set<string>, today: string): StripDay[] {
  return Array.from({ length: 7 }, (_, i) => {
    const day = addDays(today, i - 6)
    const [y, m, d] = day.split('-').map(Number)
    return { day, weekday: WEEKDAYS[new Date(y, m - 1, d, 12).getDay()], date: d, done: reviewDays.has(day), today: i === 6 }
  })
}
