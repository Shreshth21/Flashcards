/**
 * Supabase adapter: the only file that imports @supabase/supabase-js.
 * Tables and policies are in supabase/schema.sql.
 */
import { createClient, type SupabaseClient, type User } from '@supabase/supabase-js'
import type { CardState, ReviewLog, Settings } from '../data/types'
import type { AuthProvider, AuthUser, LocalChanges, RemoteChanges, SyncBackend } from './types'

const PAGE = 1000
/** Re-read a little before the cursor so a slow concurrent write is never skipped (merging is idempotent). */
const OVERLAP_MS = 60_000

const toUser = (u: User | null | undefined): AuthUser | null => (u ? { id: u.id, email: u.email ?? '' } : null)

export function createSupabase(url: string, key: string): { auth: AuthProvider; backend: SyncBackend } {
  const sb: SupabaseClient = createClient(url, key, {
    auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true },
  })

  async function uid(): Promise<string> {
    const { data } = await sb.auth.getSession()
    const id = data.session?.user.id
    if (!id) throw new Error('Not signed in.')
    return id
  }

  const fail = (error: { message: string } | null) => {
    if (error) throw new Error(error.message)
  }

  const auth: AuthProvider = {
    async getUser() {
      const { data } = await sb.auth.getSession()
      return toUser(data.session?.user)
    },
    onChange(cb) {
      const { data } = sb.auth.onAuthStateChange((_event, session) => cb(toUser(session?.user)))
      return () => data.subscription.unsubscribe()
    },
    async signUp(email, password) {
      const { data, error } = await sb.auth.signUp({ email, password })
      fail(error)
      return { needsConfirmation: !data.session }
    },
    async signIn(email, password) {
      const { error } = await sb.auth.signInWithPassword({ email, password })
      fail(error)
    },
    async signOut() {
      const { error } = await sb.auth.signOut({ scope: 'local' })
      fail(error)
    },
    async requestPasswordReset(email, redirectTo) {
      const { error } = await sb.auth.resetPasswordForEmail(email, { redirectTo })
      fail(error)
    },
    async updatePassword(password) {
      const { error } = await sb.auth.updateUser({ password })
      fail(error)
    },
  }

  async function pullTable<T extends { server_updated_at: string }>(table: string, since: string | null): Promise<T[]> {
    const rows: T[] = []
    for (let from = 0; ; from += PAGE) {
      let q = sb.from(table).select('*').order('server_updated_at', { ascending: true }).range(from, from + PAGE - 1)
      if (since) q = q.gte('server_updated_at', since)
      const { data, error } = await q
      fail(error)
      rows.push(...((data ?? []) as T[]))
      if (!data || data.length < PAGE) return rows
    }
  }

  type Row<D> = { data: D; updated_at?: number; server_updated_at: string }

  const backend: SyncBackend = {
    async pull(cursor) {
      const since = cursor ? new Date(new Date(cursor).getTime() - OVERLAP_MS).toISOString() : null
      const [cards, reviews, settings] = await Promise.all([
        pullTable<Row<CardState>>('cards', since),
        pullTable<Row<ReviewLog>>('reviews', since),
        pullTable<Row<Settings>>('settings', since),
      ])
      const latest = [...cards, ...reviews, ...settings].map((r) => r.server_updated_at).sort().at(-1)
      const s = settings[0]
      const result: RemoteChanges = {
        cards: cards.map((r) => r.data),
        reviews: reviews.map((r) => r.data),
        settings: s ? { data: s.data, updatedAt: s.updated_at ?? 0 } : null,
        cursor: latest ?? cursor,
      }
      return result
    },

    async push(changes: LocalChanges) {
      const user_id = await uid()
      for (let i = 0; i < changes.cards.length; i += PAGE) {
        const rows = changes.cards.slice(i, i + PAGE).map((c) => ({ user_id, key: c.key, data: c, updated_at: c.updatedAt }))
        fail((await sb.from('cards').upsert(rows, { onConflict: 'user_id,key' })).error)
      }
      for (let i = 0; i < changes.reviews.length; i += PAGE) {
        const rows = changes.reviews.slice(i, i + PAGE).map((r) => ({ user_id, id: r.id, data: r }))
        fail((await sb.from('reviews').upsert(rows, { onConflict: 'user_id,id', ignoreDuplicates: true })).error)
      }
      if (changes.settings) {
        const row = { user_id, data: changes.settings.data, updated_at: changes.settings.updatedAt }
        fail((await sb.from('settings').upsert(row, { onConflict: 'user_id' })).error)
      }
    },

    async deleteAll() {
      const user_id = await uid()
      for (const table of ['cards', 'reviews', 'settings']) {
        fail((await sb.from(table).delete().eq('user_id', user_id)).error)
      }
    },
  }

  return { auth, backend }
}
