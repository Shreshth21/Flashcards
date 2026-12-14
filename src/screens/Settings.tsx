import { VersionRows } from '../components/UpdateRows'
import { useRef, useState } from 'react'
import { Button, ChipGroup, ConfirmSheet, Page, PageHeader, Segmented, Sheet, TextField } from '../components/ui'
import { IconChevron } from '../components/icons'
import { Group, InfoRow, NavRow, Stepper, ToggleRow, ValueRow } from '../components/settingsRows'
import { problems } from '../content'
import { COMPANIES, COMPANY_CAVEAT, type CompanyFocus } from '../content/tech'
import { exportData, importData, resetAll, saveSettings } from '../data/actions'
import { backupDue, dismissBackupReminder, lastExportAt, recordExport } from '../data/backupReminder'
import { useSettings } from '../data/hooks'
import { auth, deleteRemoteData, useSyncStatus } from '../sync'
import { useSyncLabel } from '../sync/useSyncLabel'
import { AccountPanel } from './Account'
import { useBacklog } from '../data/useBacklog'
import type { CodeView, SessionOrder } from '../data/types'
import sdmLicense from '../content/licenses/system-design-mastery.txt?raw'

const ORDERS: { value: SessionOrder; label: string; hint: string }[] = [
  { value: 'warmup', label: 'Warm-up mix', hint: 'Opens with cards you know, mixes in the hard ones, ends on a win.' },
  { value: 'weakest', label: 'Weakest first', hint: 'Hardest cards first. Good for interview week.' },
  { value: 'shuffle', label: 'Shuffle', hint: 'Random order.' },
]
const CODE_VIEWS: { value: CodeView; label: string }[] = [
  { value: 'pseudo', label: 'Pseudocode' },
  { value: 'java', label: 'Java' },
]
const FOCUS: { value: CompanyFocus; label: string }[] = [{ value: 'all', label: 'All companies' }, ...COMPANIES.map((c) => ({ value: c.id, label: c.label }))]
const hourLabel = (h: number) => (h === 0 ? '12:00 am' : `${h}:00 am`)
const goalLabel = (d: string | null) =>
  d ? new Date(`${d}T12:00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }) : 'Not set'

/** Date picker with Clear, shown when a goal row is expanded. */
function GoalPicker({ value, onChange, label }: { value: string | null; onChange: (v: string | null) => void; label: string }) {
  return (
    <div className="flex items-center gap-2">
      <div className="min-w-0 flex-1">
        <TextField
          type="date"
          aria-label={label}
          value={value ?? ''}
          min={new Date().toISOString().slice(0, 10)}
          onChange={(e) => onChange(e.target.value || null)}
        />
      </div>
      {value && (
        <Button variant="ghost" muted onClick={() => onChange(null)}>
          Clear
        </Button>
      )}
    </div>
  )
}

/** A stepper with a one-line explanation, shown when a limit row is expanded. */
function StepperBody({ note, ...p }: { note: string; value: number; min: number; max: number; onChange: (v: number) => void; label: string }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <span className="text-small text-text-muted">{note}</span>
      <Stepper {...p} />
    </div>
  )
}

/** One deck's daily load: the total up front, the new-card cap tucked behind "Change". */
function LoadRow(p: {
  id: string
  open: boolean
  onToggle: (id: string) => void
  deck: string
  total: number
  fresh: number
  max: number
  freshNote: string
  onTotal: (v: number) => void
  onFresh: (v: number) => void
  /** While catching up on imports, this number replaces `fresh` and is the one shown and edited. */
  catchUp?: { backlog: number; value: number; min: number; onChange: (v: number) => void }
}) {
  const [editFresh, setEditFresh] = useState(false)
  const c = p.catchUp
  const n = c ? c.value : p.fresh
  const atLeast = n === 0 ? 'No slots are kept for new cards' : n === 1 ? 'At least 1 of these is a new card' : `At least ${n} of these are new cards`
  const line = c ? `${atLeast} while you catch up on ${c.backlog} imports, then ${p.fresh}.` : `${atLeast}.`
  return (
    <ValueRow id={p.id} open={p.open} onToggle={p.onToggle} label={p.deck} value={`${p.total} a day`}>
      <div className="flex flex-col gap-3">
        <StepperBody note="Cards a day, reviews and new together." label={`${p.deck} cards per day`} value={p.total} min={1} max={p.max} onChange={p.onTotal} />
        {editFresh ? (
          c ? (
            <StepperBody note={`New cards while catching up, at least. Goes back to ${p.fresh} when the imports are done.`} label={`${p.deck} catch-up new cards per day`} value={c.value} min={c.min} max={p.total} onChange={c.onChange} />
          ) : (
            <StepperBody note={`New cards, at least. ${p.freshNote}`} label={`${p.deck} new cards per day`} value={p.fresh} min={0} max={p.total} onChange={p.onFresh} />
          )
        ) : (
          <div className="flex items-center justify-between gap-3">
            <span className="text-small text-text-muted">{line}</span>
            <Button variant="ghost" size="sm" onClick={() => setEditFresh(true)}>
              Change
            </Button>
          </div>
        )}
      </div>
    </ValueRow>
  )
}

export default function SettingsScreen() {

  const s = useSettings()
  const fileRef = useRef<HTMLInputElement>(null)
  const [msg, setMsg] = useState<string | null>(null)
  const [open, setOpen] = useState<string | null>(null)
  const [accountOpen, setAccountOpen] = useState(false)
  const [resetOpen, setResetOpen] = useState(false)
  const [resetWord, setResetWord] = useState('')
  const [exportedInSheet, setExportedInSheet] = useState(false)
  const status = useSyncStatus()
  const syncLabel = useSyncLabel()
  const { user } = status
  const backlog = useBacklog()
  const [showBackup, setShowBackup] = useState(() => backupDue())
  const lastExport = lastExportAt()

  const toggle = (id: string) => setOpen((cur) => (cur === id ? null : id))
  const row = (id: string) => ({ id, open: open === id, onToggle: toggle })

  const doExport = async () => {
    const data = await exportData()
    const blob = new Blob([JSON.stringify(data, null, 1)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `flashcards-progress-${new Date().toISOString().slice(0, 10)}.json`
    a.click()
    URL.revokeObjectURL(url)
    recordExport()
    setShowBackup(false)
    setMsg('Progress exported.')
  }

  const doImport = async (file: File) => {
    try {
      await importData(JSON.parse(await file.text()))
      setMsg('Progress imported and merged.')
    } catch (e) {
      setMsg(e instanceof Error ? e.message : 'Could not read that file.')
    }
  }

  const openReset = () => {
    setResetWord('')
    setExportedInSheet(false)
    setResetOpen(true)
  }

  const order = ORDERS.find((o) => o.value === s.order) ?? ORDERS[0]

  return (
    <Page>
      <PageHeader title="Settings" />
      <div className="grid w-full max-w-2xl gap-6 lg:max-w-none lg:grid-cols-2 lg:items-start lg:gap-x-8">
        <div className="flex flex-col gap-6">
          <Group label="Daily load" footer="Each number is everything you do that day: reviews and new cards together, with spare slots going to new cards. An HLD design card takes about 5 min.">
            <LoadRow
              {...row('dsa')}
              deck="DSA"
              total={s.cardsPerDay}
              fresh={s.newPerDay}
              max={50}
              freshNote="Newly solved problems."
              onTotal={(v) => saveSettings({ cardsPerDay: v, newPerDay: Math.min(s.newPerDay, v) })}
              onFresh={(v) => saveSettings({ newPerDay: v })}
              catchUp={
                s.catchUp && backlog > 0
                  ? {
                      backlog,
                      value: Math.max(s.catchUpNewPerDay, s.newPerDay),
                      min: Math.min(s.newPerDay + 1, s.cardsPerDay),
                      onChange: (v) => saveSettings({ catchUpNewPerDay: v }),
                    }
                  : undefined
              }
            />
            {(backlog > 0 || s.catchUp) && (
              <ToggleRow
                label="Catch up on imports"
                hint={
                  backlog > 0
                    ? `${backlog} imported problem${backlog === 1 ? '' : 's'} waiting for a first review. Turns itself off when they're done.`
                    : 'Imports all reviewed; this turns off on its own.'
                }
                checked={s.catchUp}
                onChange={(catchUp) => saveSettings({ catchUp, catchUpOffer: false })}
              />
            )}
            <LoadRow
              {...row('sd')}
              deck="HLD"
              total={s.sdCardsPerDay}
              fresh={s.sdNewPerDay}
              max={30}
              freshNote="Cards from chapters you mark read."
              onTotal={(v) => saveSettings({ sdCardsPerDay: v, sdNewPerDay: Math.min(s.sdNewPerDay, v) })}
              onFresh={(v) => saveSettings({ sdNewPerDay: v })}
            />
            <LoadRow
              {...row('lld')}
              deck="LLD"
              total={s.lldCardsPerDay}
              fresh={s.lldNewPerDay}
              max={30}
              freshNote="Cards from problems and patterns you mark done."
              onTotal={(v) => saveSettings({ lldCardsPerDay: v, lldNewPerDay: Math.min(s.lldNewPerDay, v) })}
              onFresh={(v) => saveSettings({ lldNewPerDay: v })}
            />
            <LoadRow
              {...row('tech')}
              deck="Tech"
              total={s.techCardsPerDay}
              fresh={s.techNewPerDay}
              max={30}
              freshNote="Cards from topics you mark read."
              onTotal={(v) => saveSettings({ techCardsPerDay: v, techNewPerDay: Math.min(s.techNewPerDay, v) })}
              onFresh={(v) => saveSettings({ techNewPerDay: v })}
            />
          </Group>

          <Group label="Tech deck" footer={`Tech's daily plan only picks cards tagged with this kind of company; the rest keep their place and come back when you pick All. ${COMPANY_CAVEAT}`}>
            <ValueRow {...row('focus')} label="Focus on" value={FOCUS.find((f) => f.value === s.techFocus)?.label}>
              <ChipGroup<CompanyFocus> label="Focus on" value={s.techFocus} onChange={(techFocus) => saveSettings({ techFocus })} options={FOCUS} />
            </ValueRow>
          </Group>

          <Group label="Reviews">
            <ValueRow {...row('order')} label="Session order" value={order.label}>
              <div className="flex flex-col gap-2">
                <Segmented label="Session order" value={s.order} onChange={(o) => saveSettings({ order: o })} options={ORDERS} />
                <span className="text-small text-text-muted">{order.hint}</span>
              </div>
            </ValueRow>
            <ToggleRow
              label="Hide solutions until solved"
              hint="Unsolved problems show only the statement until you tap Show solution."
              checked={s.hideUnsolved}
              onChange={(hideUnsolved) => saveSettings({ hideUnsolved })}
            />
            <ValueRow {...row('code')} label="Default code view" value={CODE_VIEWS.find((c) => c.value === s.codeView)?.label}>
              <Segmented label="Default code view" value={s.codeView} onChange={(codeView) => saveSettings({ codeView })} options={CODE_VIEWS} />
            </ValueRow>
            <ValueRow {...row('day')} label="Day starts at" value={hourLabel(s.dayStartHour)}>
              <div className="flex flex-col gap-2">
                <ChipGroup
                  label="Day starts at"
                  value={String(s.dayStartHour)}
                  onChange={(h) => saveSettings({ dayStartHour: Number(h) })}
                  options={[0, 1, 2, 3, 4, 5, 6].map((h) => ({ value: String(h), label: h === 0 ? '12 am' : `${h} am` }))}
                />
                <span className="text-small text-text-muted">Late-night reviews count for the previous day.</span>
              </div>
            </ValueRow>
          </Group>

          <Group label="Goals" footer="Optional. Stats and Revise show whether your daily limits finish in time.">
            <ValueRow {...row('goal-dsa')} label="DSA goal date" value={goalLabel(s.goalDate)}>
              <GoalPicker label="DSA goal date" value={s.goalDate} onChange={(goalDate) => saveSettings({ goalDate })} />
            </ValueRow>
            <ValueRow {...row('goal-sd')} label="HLD goal date" value={goalLabel(s.sdGoalDate)}>
              <GoalPicker label="HLD goal date" value={s.sdGoalDate} onChange={(sdGoalDate) => saveSettings({ sdGoalDate })} />
            </ValueRow>
            <ValueRow {...row('goal-lld')} label="LLD goal date" value={goalLabel(s.lldGoalDate)}>
              <GoalPicker label="LLD goal date" value={s.lldGoalDate} onChange={(lldGoalDate) => saveSettings({ lldGoalDate })} />
            </ValueRow>
            <ValueRow {...row('goal-tech')} label="Tech goal date" value={goalLabel(s.techGoalDate)}>
              <GoalPicker label="Tech goal date" value={s.techGoalDate} onChange={(techGoalDate) => saveSettings({ techGoalDate })} />
            </ValueRow>
          </Group>
        </div>

        <div className="flex flex-col gap-6">
          <Group label="Account">
            {!auth ? (
              <NavRow label="This device only" hint="Sync isn't configured in this build." onClick={() => setAccountOpen(true)} />
            ) : user ? (
              <NavRow
                label={user.email ?? 'Signed in'}
                hint={<span className={status.phase === 'error' ? 'text-danger' : status.phase === 'unreachable' ? 'text-warning' : ''}>{syncLabel}</span>}
                onClick={() => setAccountOpen(true)}
              />
            ) : (
              <NavRow label="Sign in to sync" tone="accent" hint="Back up your progress and use it on other devices." onClick={() => setAccountOpen(true)} />
            )}
          </Group>

          <Group
            label="Data"
            footer={
              msg ? (
                <p role="status" className="text-small text-text-2">
                  {msg}
                </p>
              ) : undefined
            }
          >
            {showBackup && (
              <div className="flex flex-col gap-1 bg-warning-soft px-4 py-3 text-small text-on-warning-soft">
                <span>
                  It's been a while since your last backup. Export a copy now and then, so your progress is safe even if sync or this device has a
                  problem.
                </span>
                <Button
                  variant="ghost"
                  muted
                  size="sm"
                  onClick={() => {
                    dismissBackupReminder()
                    setShowBackup(false)
                  }}
                  className="-ml-3 self-start"
                >
                  Remind me next month
                </Button>
              </div>
            )}
            <NavRow
              label="Export progress"
              hint={lastExport ? `Last exported on this device: ${new Date(lastExport).toLocaleDateString()}` : 'Downloads everything as a JSON file.'}
              onClick={() => void doExport()}
            />
            <NavRow label="Import progress" hint="Merges a JSON export into this device." onClick={() => fileRef.current?.click()} />
            <NavRow label="Import from LeetCode" hint="Marks the NeetCode 150 problems you've solved there. Needs a laptop." to="/import" />
            <NavRow label="Reset all progress" tone="danger" chevron={false} onClick={openReset} />
          </Group>
          <input
            ref={fileRef}
            type="file"
            accept="application/json,.json"
            className="hidden"
            onChange={(e) => {
              const f = e.target.files?.[0]
              if (f) void doImport(f)
              e.target.value = ''
            }}
          />

          <Group label="About">
            <ValueRow {...row('credits')} label="Credits" value="MIT">
              <div className="flex flex-col gap-3">
                <p className="text-small text-text-muted">
                  Nine system design building blocks are adapted from{' '}
                  <a
                    href="https://github.com/mannietech15/system-design-mastery"
                    target="_blank"
                    rel="noreferrer"
                    className="text-accent underline-offset-2 hover:underline"
                  >
                    system-design-mastery
                  </a>
                  , used under the MIT License. Copyright (c) 2026 Mannie.
                </p>
                <details className="group rounded-control border border-border bg-inset">
                  <summary className="flex h-11 cursor-pointer list-none items-center justify-between px-3 text-small font-semibold text-accent">
                    MIT License text
                    <IconChevron size={16} className="text-text-muted transition-transform group-open:rotate-90 motion-reduce:transition-none" />
                  </summary>
                  <pre className="border-t border-border p-3 font-sans text-small whitespace-pre-wrap text-text-2">
                    {sdmLicense.replace(/(?<!\n)\n(?!\n)/g, ' ')}
                  </pre>
                </details>
              </div>
            </ValueRow>
            <VersionRows />
            <InfoRow label="Write-ups" value={`${problems.filter((p) => p.hasContent).length}/${problems.length}`} />
          </Group>
        </div>
      </div>

      <Sheet open={accountOpen} onClose={() => setAccountOpen(false)} title="Account">
        <div className="pb-1">
          <AccountPanel />
        </div>
      </Sheet>

      <ConfirmSheet
        open={resetOpen}
        onClose={() => setResetOpen(false)}
        title="Reset all progress?"
        tone="danger"
        confirmLabel="Reset everything"
        disabled={resetWord.trim() !== 'RESET'}
        onConfirm={async () => {
          try {
            if (user) await deleteRemoteData()
            await resetAll()
            setMsg('All progress reset.')
          } catch (e) {
            setMsg(`Reset failed: ${e instanceof Error ? e.message : String(e)}`)
          }
          setResetOpen(false)
        }}
      >
        <div className="flex flex-col gap-1">
          <p>Deletes every solved mark, review and note.</p>
          {user && <p>Also deletes your synced copy.</p>}
          <p>Other devices keep their own copy until you reset them too.</p>
          <p>
            This can't be undone.{' '}
            {exportedInSheet ? (
              <span className="font-semibold text-success">Exported.</span>
            ) : (
              <button
                type="button"
                onClick={async () => {
                  await doExport()
                  setExportedInSheet(true)
                }}
                className="font-semibold text-accent underline underline-offset-2"
              >
                Export first
              </button>
            )}
          </p>
        </div>
        <TextField
          label={
            <>
              Type <span className="font-mono text-text">RESET</span> to confirm
            </>
          }
          mono
          value={resetWord}
          onChange={(e) => setResetWord(e.target.value)}
          autoComplete="off"
          autoCorrect="off"
          autoCapitalize="characters"
          spellCheck={false}
          enterKeyHint="done"
        />
      </ConfirmSheet>
    </Page>
  )
}
