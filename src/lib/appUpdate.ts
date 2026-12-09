/*
 * App updates: the "Check for updates" row in Settings → About, the hourly check when the app comes
 * back to the foreground, and the build stamp shown in About.
 *
 * vite-plugin-pwa (registerType "prompt") registers the service worker in App's UpdateBar through
 * useRegisterSW. UpdateBar hands this module the registration, the "a new version is waiting" flag
 * and the function that applies it (the bar's Reload), so Settings and the bar share one path.
 * checkForUpdate() is pure apart from what it is given, so its states are unit-tested.
 */
import { useSyncExternalStore } from 'react'

export type UpdateStatus = 'idle' | 'checking' | 'current' | 'available' | 'offline' | 'unsupported' | 'error'
export interface UpdateState {
  status: UpdateStatus
  /** `error` only: what went wrong, in a few words. */
  error?: string
}

/** The parts of a ServiceWorker the check uses (fakes in tests). */
export interface WorkerLike {
  state: string
  addEventListener(type: 'statechange', fn: () => void): void
  removeEventListener(type: 'statechange', fn: () => void): void
}
/** The parts of a ServiceWorkerRegistration the check uses. */
export interface RegistrationLike {
  update(): Promise<unknown>
  waiting: unknown
  installing: WorkerLike | null
}

export interface CheckEnv {
  online: () => boolean
  /** The service worker registration, or undefined when there is none (dev server, unsupported browser). */
  getRegistration: () => Promise<RegistrationLike | undefined>
  /** True when the plugin already knows a new version is waiting (e.g. the bar was dismissed with Later). */
  needRefresh: () => boolean
  /** How long to wait for a found update to finish downloading. */
  installTimeoutMs?: number
}

/** Ask the server for a newer service worker and say what happened. Never throws. */
export async function checkForUpdate(env: CheckEnv): Promise<UpdateState> {
  if (env.needRefresh()) return { status: 'available' }
  if (!env.online()) return { status: 'offline' }
  let reg: RegistrationLike | undefined
  try {
    reg = await env.getRegistration()
  } catch {
    reg = undefined
  }
  if (!reg) return { status: 'unsupported' }
  if (reg.waiting) return { status: 'available' }
  try {
    await reg.update()
  } catch (e) {
    if (!env.online()) return { status: 'offline' }
    return { status: 'error', error: messageOf(e) }
  }
  if (reg.waiting) return { status: 'available' }
  if (reg.installing) {
    const end = await settle(reg.installing, env.installTimeoutMs ?? 60_000)
    if (end === 'installed' || reg.waiting || env.needRefresh()) return { status: 'available' }
    if (end === 'timeout') return { status: 'error', error: 'The new version is still downloading' }
    if (end === 'redundant') return { status: 'error', error: 'The new version failed to install' }
  }
  return { status: 'current' }
}

/** Wait for an installing worker to leave `installing`: its new state, or `timeout`. */
function settle(worker: WorkerLike, timeoutMs: number): Promise<string> {
  if (worker.state !== 'installing') return Promise.resolve(worker.state)
  return new Promise((resolve) => {
    const done = (s: string) => {
      clearTimeout(timer)
      worker.removeEventListener('statechange', onChange)
      resolve(s)
    }
    const onChange = () => {
      if (worker.state !== 'installing') done(worker.state)
    }
    const timer = setTimeout(() => done('timeout'), timeoutMs)
    worker.addEventListener('statechange', onChange)
  })
}

/** A short reason for the error line. Browsers explain a failed update in one long sentence. */
export function messageOf(e: unknown): string {
  const m = (e instanceof Error ? e.message : typeof e === 'string' ? e : '').trim()
  const code = /response code \((\d{3})\)/i.exec(m)
  if (code) return `the server answered ${code[1]}`
  if (/failed to fetch|networkerror|network error|load failed/i.test(m)) return "the server couldn't be reached"
  if (!m) return 'something went wrong'
  return m.length > 80 ? `${m.slice(0, 77).trimEnd()}…` : m.replace(/\.$/, '')
}

/** The background check on resume runs at most once an hour. */
export const AUTO_CHECK_INTERVAL = 60 * 60 * 1000
export function shouldAutoCheck(now: number, lastCheck: number, online: boolean, interval = AUTO_CHECK_INTERVAL): boolean {
  return online && now - lastCheck >= interval
}

// ---- Build stamp (vite.config.ts `define`) ----

export interface BuildInfo {
  version: string
  /** Short git hash of the build, or `dev`. */
  commit: string
  /** ISO time of the build. */
  date: string
}
export const BUILD: BuildInfo = { version: __APP_VERSION__, ...__APP_BUILD__ }

/** "v0.1.0 · 3cb28cc" */
export function versionLabel(b: BuildInfo = BUILD): string {
  return b.commit && b.commit !== 'dev' ? `v${b.version} · ${b.commit}` : `v${b.version}`
}
/** "9 Dec 2026" */
export function buildDateLabel(b: BuildInfo = BUILD): string {
  const d = new Date(b.date)
  return Number.isNaN(d.getTime()) ? '' : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
}

/** The line under "Check for updates" in Settings → About for each state, and its tone. */
export function updateLine(s: UpdateState, version = versionLabel(), built = buildDateLabel()): { text: string; tone?: 'success' | 'danger' } | null {
  switch (s.status) {
    case 'idle':
      return null
    case 'checking':
      return { text: 'Checking…' }
    case 'current':
      return { text: `You're up to date: ${version}${built ? `, built ${built}` : ''}.`, tone: 'success' }
    case 'available':
      return { text: 'A new version is ready. Updating reloads the app.' }
    case 'offline':
      return { text: "You're offline — try again when connected." }
    case 'unsupported':
      return { text: 'Updates are checked in the installed app.' }
    case 'error':
      return { text: `Couldn't check for updates (${s.error ?? 'unknown error'}). Tap to try again.`, tone: 'danger' }
  }
}

// ---- Shared state: UpdateBar connects the service worker, Settings reads and drives the check ----

let state: UpdateState = { status: 'idle' }
let registration: RegistrationLike | undefined
let needRefresh = false
let apply: (() => Promise<void>) | undefined
let lastCheck = Date.now()
const listeners = new Set<() => void>()

function setState(next: UpdateState) {
  state = next
  listeners.forEach((l) => l())
}

/** Called by UpdateBar with what useRegisterSW gives it. */
export function connectServiceWorker(c: { registration?: RegistrationLike; needRefresh?: boolean; apply?: () => Promise<void> }) {
  if (c.registration) registration = c.registration
  if (c.apply) apply = c.apply
  if (c.needRefresh !== undefined) {
    needRefresh = c.needRefresh
    // A version that finished downloading after the check said "up to date" (or while it ran).
    if (needRefresh && state.status !== 'available' && state.status !== 'idle' && state.status !== 'checking') setState({ status: 'available' })
  }
}

function browserEnv(): CheckEnv {
  return {
    online: () => (typeof navigator === 'undefined' ? true : navigator.onLine !== false),
    needRefresh: () => needRefresh,
    getRegistration: async () => {
      if (registration) return registration
      if (import.meta.env.DEV || typeof navigator === 'undefined' || !('serviceWorker' in navigator)) return undefined
      return (await navigator.serviceWorker.getRegistration()) ?? undefined
    },
  }
}

/** The manual check (Settings → About). */
export async function runUpdateCheck(env: CheckEnv = browserEnv()): Promise<UpdateState> {
  if (state.status === 'checking') return state
  setState({ status: 'checking' })
  lastCheck = Date.now()
  const next = await checkForUpdate(env)
  setState(next)
  return next
}

/** Apply the waiting version and reload: the same path as the update bar's Reload. */
export async function applyUpdate() {
  if (apply) await apply()
  else window.location.reload()
}

/** Quietly look for a new version when the app comes back, at most once an hour; the bar shows it. */
export function autoCheckOnResume(now = Date.now(), env: CheckEnv = browserEnv()) {
  if (!shouldAutoCheck(now, lastCheck, env.online())) return false
  lastCheck = now
  void env
    .getRegistration()
    .then((reg) => reg?.update())
    .catch(() => undefined)
  return true
}

export function useUpdateState(): UpdateState {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l)
      return () => listeners.delete(l)
    },
    () => state,
    () => state,
  )
}

/** Tests only: put the shared state back. */
export function resetUpdateStateForTests(now = Date.now()) {
  state = { status: 'idle' }
  registration = undefined
  needRefresh = false
  apply = undefined
  lastCheck = now
}
