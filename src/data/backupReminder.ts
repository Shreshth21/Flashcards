/** Monthly "export a backup" nudge. Per device, in localStorage (a missing value just shows the nudge later). */
const KEY = 'flashcards.backup'
const MONTH = 30 * 86_400_000

interface State {
  firstSeen: number
  lastExport?: number
  dismissed?: number
}

function read(now: number): State {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) ?? 'null') as State | null
    if (s?.firstSeen) return s
  } catch {
    /* storage unavailable */
  }
  const fresh = { firstSeen: now }
  write(fresh)
  return fresh
}

function write(s: State) {
  try {
    localStorage.setItem(KEY, JSON.stringify(s))
  } catch {
    /* storage unavailable */
  }
}

/** True when the last export (or dismissal, or first use) was more than 30 days ago. */
export function backupDue(now = Date.now()): boolean {
  const s = read(now)
  return now - Math.max(s.firstSeen, s.lastExport ?? 0, s.dismissed ?? 0) > MONTH
}

export const lastExportAt = (now = Date.now()) => read(now).lastExport

export function recordExport(now = Date.now()) {
  write({ ...read(now), lastExport: now })
}

export function dismissBackupReminder(now = Date.now()) {
  write({ ...read(now), dismissed: now })
}
