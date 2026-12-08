import { useEffect, useState } from 'react'
import { useSyncStatus } from './index'

function ago(t: number | null, now: number) {
  if (!t) return 'not yet'
  const s = Math.round((now - t) / 1000)
  if (s < 10) return 'just now'
  if (s < 60) return `${s}s ago`
  const m = Math.round(s / 60)
  if (m < 60) return `${m} min ago`
  return new Date(t).toLocaleString()
}

/** Short status for the sidebar and settings. */
export function useSyncLabel(): string {
  const s = useSyncStatus()
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 15_000)
    return () => clearInterval(id)
  }, [])
  if (!s.user) return 'Progress is saved in this browser.'
  if (s.phase === 'syncing') return 'Syncing…'
  if (s.phase === 'offline') return 'Offline. Changes sync when you are back online.'
  if (s.phase === 'unreachable') return "Sync server is paused or unreachable. Your progress is safe on this device; it will sync when it's back."
  if (s.phase === 'error') return `Sync failed: ${s.error ?? 'unknown error'}`
  return `Synced ${ago(s.lastSyncedAt, now)}.`
}
