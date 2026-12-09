import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, ButtonLink, Card, Page, PageHeader, TextField } from '../components/ui'
import { auth, syncNow, useSyncStatus } from '../sync'
import { useSyncLabel } from '../sync/useSyncLabel'

/** Error, warning or plain colour for a status message. */
const msgTone = (bad?: boolean) => (bad ? 'text-danger' : 'text-text-2')

/** The account controls (sign in / create account / reset password, or sync status, Sync now and Sign out). Shown in a sheet from Settings. */
export function AccountPanel() {
  const status = useSyncStatus()
  const label = useSyncLabel()
  const [mode, setMode] = useState<'signin' | 'signup'>('signin')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [msg, setMsg] = useState<{ text: string; bad?: boolean } | null>(null)

  if (!auth) {
    return <p className="text-body text-text-2">Sync is not configured in this build. Progress is stored in this browser only.</p>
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
      <div className="flex flex-col gap-4">
        <div className="flex flex-col gap-1">
          <span className="text-body text-text-2">
            Signed in as <span className="font-semibold text-text">{status.user.email}</span>
          </span>
          <p role="status" className={`text-small ${status.phase === 'error' ? 'text-danger' : status.phase === 'unreachable' ? 'text-warning' : 'text-text-muted'}`}>
            {label}
          </p>
        </div>
        <div className="grid grid-cols-2 gap-2">
          <Button variant="secondary" disabled={status.phase === 'syncing'} onClick={() => void syncNow()}>
            Sync now
          </Button>
          <Button variant="secondary" disabled={busy} onClick={() => void run(() => auth!.signOut())}>
            Sign out
          </Button>
        </div>
        <p className="text-small text-text-muted">Signing out keeps your progress on this device. Sign in on another device to pick up where you left off.</p>
        {msg && <p className={`text-small ${msgTone(msg.bad)}`}>{msg.text}</p>}
      </div>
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
    <div className="flex flex-col gap-3">
      <p className="text-body text-text-2">
        Sign in to back up your progress and sync it across devices. Anything already on this device is kept and merged in.
      </p>
      <form onSubmit={submit} className="flex flex-col gap-2">
        <TextField type="email" aria-label="Email" autoComplete="email" placeholder="Email" required value={email} onChange={(e) => setEmail(e.target.value)} />
        <TextField
          type="password"
          aria-label="Password"
          autoComplete={mode === 'signin' ? 'current-password' : 'new-password'}
          placeholder={mode === 'signin' ? 'Password' : 'Password (at least 6 characters)'}
          required
          minLength={6}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <Button type="submit" disabled={busy} block>
          {busy ? 'Please wait…' : mode === 'signin' ? 'Sign in' : 'Create account'}
        </Button>
      </form>
      <div className="-mx-3 flex items-center justify-between">
        <Button variant="ghost" size="sm" onClick={() => setMode(mode === 'signin' ? 'signup' : 'signin')}>
          {mode === 'signin' ? 'Create an account' : 'I already have an account'}
        </Button>
        {mode === 'signin' && (
          <Button
            variant="ghost"
            muted
            size="sm"
            disabled={busy}
            onClick={() =>
              email.trim()
                ? void run(async () => {
                    await auth!.requestPasswordReset(email.trim(), `${location.origin}/reset-password`)
                    setMsg({ text: `If ${email.trim()} has an account, a reset link is on its way.` })
                  })
                : setMsg({ text: 'Enter your email first.', bad: true })
            }
          >
            Forgot password?
          </Button>
        )}
      </div>
      {msg && (
        <p role="status" className={`text-small ${msgTone(msg.bad)}`}>
          {msg.text}
        </p>
      )}
    </div>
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
    <Page>
      <PageHeader title="Set a new password" />
      {!status.ready ? null : !status.user ? (
        <Card className="flex max-w-phone flex-col gap-3">
          <p className="text-body text-text-2">This reset link has expired or was already used. Request a new one from Settings.</p>
          <ButtonLink to="/settings" variant="secondary" className="self-start">
            Go to Settings
          </ButtonLink>
        </Card>
      ) : (
        <Card className="flex max-w-phone flex-col gap-3">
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
            <TextField type="password" aria-label="New password" autoComplete="new-password" placeholder="New password" required minLength={6} value={password} onChange={(e) => setPassword(e.target.value)} />
            <Button type="submit" disabled={busy} block>
              Save password
            </Button>
          </form>
          {msg && <p className={`text-small ${msgTone(msg.bad)}`}>{msg.text}</p>}
        </Card>
      )}
    </Page>
  )
}
