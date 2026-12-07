import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Card, Page } from '../components/ui'
import { auth, syncNow, useSyncStatus } from '../sync'

const input =
  'h-12 w-full rounded-xl border border-line-2 bg-bg px-3 text-[15px] text-ink placeholder:text-muted focus:border-accent focus:outline-none'
const primary = 'h-12 rounded-xl bg-accent font-semibold text-bg disabled:opacity-50'
const secondary = 'h-11 rounded-xl border border-line-2 text-sm font-semibold text-accent disabled:opacity-50'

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
  if (s.phase === 'error') return `Sync failed: ${s.error ?? 'unknown error'}`
  return `Synced ${ago(s.lastSyncedAt, now)}.`
}

export function AccountCard() {
  const status = useSyncStatus()
  const label = useSyncLabel()
  const [mode, setMode] = useState<'signin' | 'signup'>('signin')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ text: string; bad?: boolean } | null>(null)

  if (!auth) {
    return (
      <Card className="flex flex-col gap-2">
        <span className="text-[15px] font-semibold">Account</span>
        <p className="m-0 text-sm text-ink-2">Sync is not configured in this build. Progress is stored in this browser only.</p>
      </Card>
    )
  }

  async function run(fn: () => Promise<void>) {
    setBusy(true)
    setMsg(null)
    try {
      await fn()
    } catch (e) {
      const text = e instanceof Error ? e.message : String(e)
      setMsg({ text: /failed to fetch|network/i.test(text) ? "Can't reach the server. Check your connection and try again." : text, bad: true })
    } finally {
      setBusy(false)
    }
  }

  if (status.user) {
    return (
      <Card className="flex flex-col gap-3">
        <div className="flex flex-col">
          <span className="text-[15px] font-semibold">Account</span>
          <span className="text-sm text-ink-2">Signed in as {status.user.email}</span>
        </div>
        <p role="status" className={`m-0 text-sm ${status.phase === 'error' ? 'text-hard' : 'text-muted'}`}>
          {label}
        </p>
        <div className="grid grid-cols-2 gap-2">
          <button type="button" disabled={status.phase === 'syncing'} onClick={() => void syncNow()} className={secondary}>
            Sync now
          </button>
          <button type="button" disabled={busy} onClick={() => void run(() => auth!.signOut())} className={secondary}>
            Sign out
          </button>
        </div>
        <p className="m-0 text-xs text-muted">Signing out keeps your progress on this device. Sign in on another device to pick up where you left off.</p>
        {msg && <p className={`m-0 text-sm ${msg.bad ? 'text-hard' : 'text-ink-2'}`}>{msg.text}</p>}
      </Card>
    )
  }

  const submit = (e: FormEvent) => {
    e.preventDefault()
    void run(async () => {
      if (mode === 'signin') await auth!.signIn(email.trim(), password)
      else {
        const { needsConfirmation } = await auth!.signUp(email.trim(), password)
        if (needsConfirmation) setMsg({ text: 'Check your email to confirm the account, then sign in.' })
      }
    })
  }

  return (
    <Card className="flex flex-col gap-3">
      <div className="flex flex-col gap-1">
        <span className="text-[15px] font-semibold">Account</span>
        <span className="text-sm text-ink-2">Sign in to back up your progress and sync it across devices. Anything already on this device is kept and merged in.</span>
      </div>
      <form onSubmit={submit} className="flex flex-col gap-2">
        <input className={input} type="email" autoComplete="email" placeholder="Email" required value={email} onChange={(e) => setEmail(e.target.value)} />
        <input
          className={input}
          type="password"
          autoComplete={mode === 'signin' ? 'current-password' : 'new-password'}
          placeholder={mode === 'signin' ? 'Password' : 'Password (at least 6 characters)'}
          required
          minLength={6}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button type="submit" disabled={busy} className={primary}>
          {busy ? 'Please wait…' : mode === 'signin' ? 'Sign in' : 'Create account'}
        </button>
      </form>
      <div className="flex items-center justify-between text-sm">
        <button type="button" onClick={() => setMode(mode === 'signin' ? 'signup' : 'signin')} className="h-10 text-accent">
          {mode === 'signin' ? 'Create an account' : 'I already have an account'}
        </button>
        {mode === 'signin' && (
          <button
            type="button"
            disabled={busy}
            onClick={() =>
              email.trim()
                ? void run(async () => {
                    await auth!.requestPasswordReset(email.trim(), `${location.origin}/reset-password`)
                    setMsg({ text: `If ${email.trim()} has an account, a reset link is on its way.` })
                  })
                : setMsg({ text: 'Enter your email first.', bad: true })
            }
            className="h-10 text-muted"
          >
            Forgot password?
          </button>
        )}
      </div>
      {msg && (
        <p role="status" className={`m-0 text-sm ${msg.bad ? 'text-hard' : 'text-ink-2'}`}>
          {msg.text}
        </p>
      )}
    </Card>
  )
}

/** Opened from the password-reset email. */
export function ResetPassword() {
  const status = useSyncStatus()
  const navigate = useNavigate()
  const [password, setPassword] = useState('')
  const [msg, setMsg] = useState<{ text: string; bad?: boolean } | null>(null)
  const [busy, setBusy] = useState(false)

  return (
    <Page width="medium" className="flex flex-col gap-4 pt-8">
      <h1 className="m-0 text-2xl font-bold">Set a new password</h1>
      {!status.ready ? null : !status.user ? (
        <Card className="flex flex-col gap-2">
          <p className="m-0 text-sm text-ink-2">This reset link has expired or was already used. Request a new one from Settings.</p>
          <Link to="/settings" className="text-sm text-accent">
            Go to Settings
          </Link>
        </Card>
      ) : (
        <Card className="flex flex-col gap-2">
          <form
            className="flex flex-col gap-2"
            onSubmit={(e) => {
              e.preventDefault()
              setBusy(true)
              auth!
                .updatePassword(password)
                .then(() => {
                  setMsg({ text: 'Password updated.' })
                  setTimeout(() => navigate('/settings'), 900)
                })
                .catch((err: Error) => setMsg({ text: err.message, bad: true }))
                .finally(() => setBusy(false))
            }}
          >
            <input className={input} type="password" autoComplete="new-password" placeholder="New password" required minLength={6} value={password} onChange={(e) => setPassword(e.target.value)} />
            <button type="submit" disabled={busy} className={primary}>
              Save password
            </button>
          </form>
          {msg && <p className={`m-0 text-sm ${msg.bad ? 'text-hard' : 'text-ink-2'}`}>{msg.text}</p>}
        </Card>
      )}
    </Page>
  )
}
