/**
 * Goal pacing: the smallest daily limits that get through a set of cards by a date.
 *
 * `fits(cards, newCards)` says whether those limits finish in time (a forecast run). More cards a day,
 * or more new ones, never makes it slower, so a binary search over each limit is enough:
 * first the total per day (with every slot allowed to be new), then the fewest new cards within it.
 */
export interface Limits {
  cardsPerDay: number
  newPerDay: number
}

/**
 * Smallest change from the current limits: keep today's total if it can work (raising only new cards),
 * otherwise the smallest total that can, with the fewest new cards within it.
 */
export async function suggestLimits(fits: (cardsPerDay: number, newPerDay: number) => boolean | Promise<boolean>, current: Limits, maxCards: number): Promise<Limits | null> {
  if (await fits(current.cardsPerDay, current.cardsPerDay)) {
    let lo = 0
    let hi = current.cardsPerDay
    while (lo < hi) {
      const mid = (lo + hi) >> 1
      if (await fits(current.cardsPerDay, mid)) hi = mid
      else lo = mid + 1
    }
    return { cardsPerDay: current.cardsPerDay, newPerDay: lo }
  }
  return minLimits(fits, maxCards)
}

export async function minLimits(fits: (cardsPerDay: number, newPerDay: number) => boolean | Promise<boolean>, maxCards: number): Promise<Limits | null> {
  if (!(await fits(maxCards, maxCards))) return null
  let lo = 1
  let hi = maxCards
  while (lo < hi) {
    const mid = (lo + hi) >> 1
    if (await fits(mid, mid)) hi = mid
    else lo = mid + 1
  }
  const cardsPerDay = lo
  let nlo = 0
  let nhi = cardsPerDay
  while (nlo < nhi) {
    const mid = (nlo + nhi) >> 1
    if (await fits(cardsPerDay, mid)) nhi = mid
    else nlo = mid + 1
  }
  return { cardsPerDay, newPerDay: nlo }
}

/** Whole days from `today` to `goal` (both YYYY-MM-DD), counting both ends: today → today is 1. */
export function daysUntil(today: string, goal: string): number {
  const a = Date.UTC(+today.slice(0, 4), +today.slice(5, 7) - 1, +today.slice(8, 10))
  const b = Date.UTC(+goal.slice(0, 4), +goal.slice(5, 7) - 1, +goal.slice(8, 10))
  return Math.round((b - a) / 86_400_000) + 1
}
