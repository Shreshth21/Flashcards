import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  autoCheckOnResume,
  AUTO_CHECK_INTERVAL,
  buildDateLabel,
  checkForUpdate,
  connectServiceWorker,
  messageOf,
  resetUpdateStateForTests,
  runUpdateCheck,
  shouldAutoCheck,
  updateLine,
  versionLabel,
  type CheckEnv,
  type RegistrationLike,
  type WorkerLike,
} from './appUpdate'

/** A fake installing worker whose state the test moves along. */
function worker(state = 'installing') {
  const fns = new Set<() => void>()
  const w: WorkerLike & { go: (s: string) => void } = {
    state,
    addEventListener: (_t, fn) => fns.add(fn),
    removeEventListener: (_t, fn) => fns.delete(fn),
    go(s) {
      w.state = s
      fns.forEach((f) => f())
    },
  }
  return w
}

/** A fake registration: update() runs `onUpdate` (which may set waiting / installing or throw). */
function registration(onUpdate: (r: RegistrationLike) => void = () => {}): RegistrationLike & { updates: number } {
  const r = {
    waiting: null as unknown,
    installing: null as WorkerLike | null,
    updates: 0,
    async update() {
      r.updates++
      onUpdate(r)
    },
  }
  return r
}

const env = (reg: RegistrationLike | undefined, o: Partial<CheckEnv> = {}): CheckEnv => ({
  online: () => true,
  needRefresh: () => false,
  getRegistration: async () => reg,
  ...o,
})

describe('checkForUpdate', () => {
  it('is up to date when update() finds nothing', async () => {
    const reg = registration()
    expect(await checkForUpdate(env(reg))).toEqual({ status: 'current' })
    expect(reg.updates).toBe(1)
  })

  it('reports a version that is already waiting without asking the server', async () => {
    const reg = registration()
    reg.waiting = {}
    expect(await checkForUpdate(env(reg))).toEqual({ status: 'available' })
    expect(reg.updates).toBe(0)
    expect(await checkForUpdate(env(registration(), { needRefresh: () => true }))).toEqual({ status: 'available' })
  })

  it('is available when update() leaves a waiting worker', async () => {
    const reg = registration((r) => (r.waiting = {}))
    expect(await checkForUpdate(env(reg))).toEqual({ status: 'available' })
  })

  it('waits for a found version to finish installing', async () => {
    const w = worker()
    const reg = registration((r) => {
      r.installing = w
      setTimeout(() => w.go('installed'), 5)
    })
    expect(await checkForUpdate(env(reg))).toEqual({ status: 'available' })
  })

  it('fails when the new version is discarded or takes too long', async () => {
    const bad = worker()
    const discarded = registration((r) => {
      r.installing = bad
      setTimeout(() => bad.go('redundant'), 5)
    })
    expect((await checkForUpdate(env(discarded))).status).toBe('error')
    const slow = registration((r) => (r.installing = worker()))
    expect(await checkForUpdate(env(slow, { installTimeoutMs: 10 }))).toEqual({ status: 'error', error: 'The new version is still downloading' })
  })

  it('says offline before trying, and when the request fails because the connection dropped', async () => {
    const reg = registration()
    expect(await checkForUpdate(env(reg, { online: () => false }))).toEqual({ status: 'offline' })
    expect(reg.updates).toBe(0)
    let online = true
    const dropped = registration(() => {
      online = false
      throw new TypeError('Failed to fetch')
    })
    expect(await checkForUpdate(env(dropped, { online: () => online }))).toEqual({ status: 'offline' })
  })

  it('is unsupported without a service worker (dev server)', async () => {
    expect(await checkForUpdate(env(undefined))).toEqual({ status: 'unsupported' })
    expect(await checkForUpdate(env(undefined, { getRegistration: () => Promise.reject(new Error('no')) }))).toEqual({ status: 'unsupported' })
  })

  it('reports other errors with their message', async () => {
    const reg = registration(() => {
      throw new Error('Script returned 404.')
    })
    expect(await checkForUpdate(env(reg))).toEqual({ status: 'error', error: 'Script returned 404' })
  })

  it('shortens the browser\'s long explanations', () => {
    expect(
      messageOf(new TypeError("Failed to update a ServiceWorker for scope ('https://x/') with script ('https://x/sw.js'): A bad HTTP response code (404) was received when fetching the script.")),
    ).toBe('the server answered 404')
    expect(messageOf(new TypeError('Failed to fetch'))).toBe("the server couldn't be reached")
    expect(messageOf(undefined)).toBe('something went wrong')
    expect(messageOf(new Error('x'.repeat(200))).length).toBe(78)
  })
})

describe('the shared check', () => {
  beforeEach(() => resetUpdateStateForTests(0))
  afterEach(() => vi.useRealTimers())

  it('goes checking → result, and ignores a second tap while checking', async () => {
    let finish!: () => void
    const reg = registration()
    reg.update = () => new Promise<void>((r) => (finish = r))
    const first = runUpdateCheck(env(reg))
    expect((await runUpdateCheck(env(reg))).status).toBe('checking')
    finish()
    expect(await first).toEqual({ status: 'current' })
  })

  it('turns "up to date" into "available" when the bar learns of a new version', async () => {
    await runUpdateCheck(env(registration()))
    connectServiceWorker({ needRefresh: true })
    expect((await runUpdateCheck(env(registration(), { needRefresh: () => true }))).status).toBe('available')
  })
})

describe('check on resume', () => {
  beforeEach(() => resetUpdateStateForTests(0))

  it('runs at most once an hour, and only online', () => {
    expect(shouldAutoCheck(AUTO_CHECK_INTERVAL - 1, 0, true)).toBe(false)
    expect(shouldAutoCheck(AUTO_CHECK_INTERVAL, 0, true)).toBe(true)
    expect(shouldAutoCheck(AUTO_CHECK_INTERVAL * 2, 0, false)).toBe(false)
  })

  it('calls update() on resume after an hour, then not again within the hour', async () => {
    const reg = registration()
    const e = env(reg)
    expect(autoCheckOnResume(30 * 60 * 1000, e)).toBe(false)
    expect(autoCheckOnResume(AUTO_CHECK_INTERVAL + 1, e)).toBe(true)
    await Promise.resolve()
    await Promise.resolve()
    expect(reg.updates).toBe(1)
    expect(autoCheckOnResume(AUTO_CHECK_INTERVAL + 10 * 60 * 1000, e)).toBe(false)
    expect(autoCheckOnResume(2 * AUTO_CHECK_INTERVAL + 2, e)).toBe(true)
  })

  it('never throws when there is no worker or the check fails', async () => {
    expect(autoCheckOnResume(AUTO_CHECK_INTERVAL, env(undefined))).toBe(true)
    const failing = registration(() => {
      throw new Error('offline')
    })
    expect(autoCheckOnResume(3 * AUTO_CHECK_INTERVAL, env(failing))).toBe(true)
    await new Promise((r) => setTimeout(r, 0))
  })
})

describe('labels', () => {
  const b = { version: '0.1.0', commit: '3cb28cc', date: '2026-12-09T10:30:00.000Z' }
  it('formats the version and build date', () => {
    expect(versionLabel(b)).toBe('v0.1.0 · 3cb28cc')
    expect(versionLabel({ ...b, commit: 'dev' })).toBe('v0.1.0')
    expect(buildDateLabel(b)).toBe('9 Dec 2026')
    expect(buildDateLabel({ ...b, date: 'nope' })).toBe('')
  })
  it('has a line for every state', () => {
    expect(updateLine({ status: 'idle' })).toBeNull()
    expect(updateLine({ status: 'checking' })?.text).toBe('Checking…')
    expect(updateLine({ status: 'current' }, 'v0.1.0 · abc', '9 Dec 2026')).toEqual({ text: "You're up to date: v0.1.0 · abc, built 9 Dec 2026.", tone: 'success' })
    expect(updateLine({ status: 'available' })?.text).toMatch(/new version/)
    expect(updateLine({ status: 'offline' })?.text).toBe("You're offline — try again when connected.")
    expect(updateLine({ status: 'unsupported' })?.text).toBe('Updates are checked in the installed app.')
    expect(updateLine({ status: 'error', error: 'Script returned 404' })).toEqual({ text: "Couldn't check for updates (Script returned 404). Tap to try again.", tone: 'danger' })
  })
})
