/**
 * Backend-neutral contracts for accounts and sync.
 *
 * The app only ever talks to these two interfaces. Each backend (Supabase today)
 * lives in one adapter file that implements them, so switching providers means
 * writing a new adapter and changing `./index.ts`, nothing else.
 */
import type { CardState, ReviewLog, Settings } from '../data/types'

export interface AuthUser {
  id: string
  email: string
}

export interface AuthProvider {
  /** The signed-in user from the persisted session, or null. Works offline. */
  getUser(): Promise<AuthUser | null>
  /** Called whenever the user signs in or out. Returns an unsubscribe function. */
  onChange(cb: (user: AuthUser | null) => void): () => void
  signUp(email: string, password: string): Promise<{ needsConfirmation: boolean }>
  signIn(email: string, password: string): Promise<void>
  signOut(): Promise<void>
  /** Email a reset link that opens `redirectTo`, where `updatePassword` can be called. */
  requestPasswordReset(email: string, redirectTo: string): Promise<void>
  updatePassword(password: string): Promise<void>
}

export interface SettingsRecord {
  data: Settings
  /** Client time of the last change, used for newest-wins. */
  updatedAt: number
}

/** Everything that changed since a cursor. */
export interface RemoteChanges {
  cards: CardState[]
  reviews: ReviewLog[]
  settings: SettingsRecord | null
  /** Opaque position to pass to the next `pull`. */
  cursor: string | null
}

export interface LocalChanges {
  cards: CardState[]
  reviews: ReviewLog[]
  settings: SettingsRecord | null
}

export interface SyncBackend {
  /** Changes stored remotely after `cursor` (everything when null). */
  pull(cursor: string | null): Promise<RemoteChanges>
  /**
   * Store local changes. Cards and settings must keep whichever version has the
   * newer `updatedAt`; reviews are append-only and keyed by id.
   */
  push(changes: LocalChanges): Promise<void>
  /** Delete all of the current user's remote data. */
  deleteAll(): Promise<void>
}
