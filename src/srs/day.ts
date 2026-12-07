const HOUR = 3_600_000
export const DAY_MS = 24 * HOUR

function pad(n: number) {
  return n < 10 ? `0${n}` : `${n}`
}

/** The calendar day a timestamp belongs to, where a "day" starts at `startHour` local time. */
export function dayKey(ts: number, startHour: number): string {
  const d = new Date(ts - startHour * HOUR)
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

/** Local timestamp at which the given day ends (next day's start hour). */
export function endOfDay(day: string, startHour: number): number {
  const [y, m, d] = day.split('-').map(Number)
  return new Date(y, m - 1, d + 1, startHour, 0, 0, 0).getTime()
}

/** Start timestamp of the given day. */
export function startOfDay(day: string, startHour: number): number {
  const [y, m, d] = day.split('-').map(Number)
  return new Date(y, m - 1, d, startHour, 0, 0, 0).getTime()
}

/** `day` shifted by `n` days (n may be negative). */
export function addDays(day: string, n: number): string {
  const [y, m, d] = day.split('-').map(Number)
  const dt = new Date(y, m - 1, d + n, 12)
  return `${dt.getFullYear()}-${pad(dt.getMonth() + 1)}-${pad(dt.getDate())}`
}

/** Small deterministic hash, used to spread cards and to seed shuffles. */
export function hash(s: string): number {
  let h = 2166136261
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i)
    h = Math.imul(h, 16777619)
  }
  return h >>> 0
}
