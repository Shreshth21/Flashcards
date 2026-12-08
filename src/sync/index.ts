/**
 * The app's single entry point for accounts and sync.
 * To change backend, swap `createSupabase` for another adapter here.
 */
import { useSyncExternalStore } from 'react'
import { onLocalChange } from '../data/changes'
import { db } from '../data/db'
import { syncOnce } from './engine'
import type { AuthProvider, AuthUser, SyncBackend } from './types'

// The publishable key is meant to be public; row-level security protects the data.
const URL = import.meta.env.VITE_SUPABASE_URL ?? 'https://plcnnekmxhmszlxtumwb.supabase.co'
const KEY = import.meta.env.VITE_SUPABASE_KEY ?? 'sb_publishable_pa66KTM0UCNA4MltOt2evw_Z2wrUejN'

type Provider = { auth: AuthProvider; backend: SyncBackend }

/** The backend adapter loads in its own chunk, after the first screen is up. */
const provider: Promise<Provider> | null = URL && KEY ? import('./supabase').then((m) => m.createSupabase(URL, KEY)) : null

/** Account actions. Each call waits for the adapter to load (a no-op wait after the first time). */
export const auth: AuthProvider | null = provider && {
  getUser: async () => (await provider).auth.getUser(),
  onChange(cb) {
    let unsubscribe: (() => void) | undefined
    let cancelled = false
    void provider.then((p) => {
      if (!cancelled) unsubscribe = p.auth.onChange(cb)
    })
    return () => {
      cancelled = true
      unsubscribe?.()
    }
  },
  signUp: async (email, password) => (await provider).auth.signUp(email, password),
  signIn: async (email, password) => (await provider).auth.signIn(email, password),
  signOut: async () => (await provider).auth.signOut(),
  requestPasswordReset: async (email, redirectTo) => (await provider).auth.requestPasswordReset(email, redirectTo),
  updatePassword: async (password) => (await provider).auth.updatePassword(password),
}

const backend: SyncBackend | null = provider && {
  pull: async (cursor) => (await provider).backend.pull(cursor),
  push: async (changes) => (await provider).backend.push(changes),
  deleteAll: async () => (await provider).backend.deleteAll(),
}

export type SyncPhase = 'local' | 'idle' | 'syncing' | 'offline' | 'unreachable' | 'error'

/** Network-level failures and gateway errors: the server is paused (Supabase free tier) or down. */
export const isUnreachable = (message: string) =>
  /failed to fetch|load failed|networkerror|network request failed|fetch failed|paused|\b(502|503|504|520|521|522|523|524|540)\b|gateway|timed? ?out/i.test(message)

export interface SyncStatus {
  ready: boolean
  user: AuthUser | null
  phase: SyncPhase
  lastSyncedAt: number | null
  error: string | null
}

let status: SyncStatus = { ready: false, user: null, phase: 'local', lastSyncedAt: null, error: null }
const listeners = new Set<() => void>()
function set(patch: Partial<SyncStatus>) {
  status = { ...status, ...patch }
  listeners.forEach((l) => l())
}

export function useSyncStatus(): SyncStatus {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l)
      return () => listeners.delete(l)
    },
    () => status,
  )
}

let running: Promise<void> | null = null
let again = false

/** Sync now (coalesces overlapping calls). Safe to call any time. */
export function syncNow(): Promise<void> {
  if (running) {
    again = true
    return running
  }
  running = (async () => {
    do {
      again = false
      const user = status.user
      if (!backend || !user) return
      if (typeof navigator !== 'undefined' && !navigator.onLine) {
        set({ phase: 'offline' })
        return
      }
      set({ phase: 'syncing', error: null })
      try {
        await syncOnce(db, backend, user.id)
        set({ phase: 'idle', lastSyncedAt: Date.now() })
      } catch (e) {
        const message = e instanceof Error ? e.message : String(e)
        set({ phase: !navigator.onLine ? 'offline' : isUnreachable(message) ? 'unreachable' : 'error', error: message })
      }
    } while (again)
  })().finally(() => {
    running = null
  })
  return running
}

let timer: ReturnType<typeof setTimeout> | undefined
function scheduleSync(ms = 2000) {
  clearTimeout(timer)
  timer = setTimeout(() => void syncNow(), ms)
}

let started = false
/** Call once at startup. */
export async function startSync() {
  if (started) return
  started = true
  if (!auth) {
    set({ ready: true })
    return
  }
  const user = await auth.getUser().catch(() => null)
  set({ ready: true, user, phase: user ? 'idle' : 'local' })
  auth.onChange((u) => {
    const changed = u?.id !== status.user?.id
    set({ user: u, phase: u ? status.phase === 'local' ? 'idle' : status.phase : 'local' })
    if (u && changed) void syncNow()
  })
  // Push local edits shortly after they happen.
  onLocalChange(() => {
    if (status.user) scheduleSync()
  })
  window.addEventListener('online', () => void syncNow())
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') void syncNow()
  })
  if (user) void syncNow()
}

/** Delete this account's synced data (local data is untouched). */
export async function deleteRemoteData() {
  if (!backend) return
  await backend.deleteAll()
}
