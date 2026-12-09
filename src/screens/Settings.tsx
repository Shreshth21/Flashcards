import { VersionRows } from '../components/UpdateRows'
import { useRef, useState } from 'react'
import { Button, ChipGroup, ConfirmSheet, Page, PageHeader, Segmented, Sheet, TextField } from '../components/ui'
import { IconChevron } from '../components/icons'
import { Group, InfoRow, NavRow, Stepper, ToggleRow, ValueRow } from '../components/settingsRows'
import { problems } from '../content'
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
const hourLabel = (h: number) => (h === 0 ? '12:00 am' : `${h}:00 am`)
const goalLabel = (d: string | null) =>
  d ? new Date(`${d}T12:00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }) : 'Not set'
const perDay = (n: number) => `${n}/day`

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
          <Group label="Daily load" footer="Totals include new cards. An HLD design card takes about 5 min.">
            <ValueRow {...row('dsa-total')} label="DSA cards" value={perDay(s.cardsPerDay)}>
              <StepperBody
                note="Total per day, new cards included (1–50)."
                label="cards per day"
                value={s.cardsPerDay}
                min={1}
                max={50}
                onChange={(v) => saveSettings({ cardsPerDay: v, newPerDay: Math.min(s.newPerDay, v) })}
              />
            </ValueRow>
            <ValueRow {...row('dsa-new')} label="DSA new cards" value={perDay(s.newPerDay)}>
              <StepperBody
                note="Newly solved problems, within the total."
                label="new cards per day"
                value={s.newPerDay}
                min={0}
                max={s.cardsPerDay}
                onChange={(v) => saveSettings({ newPerDay: v })}
              />
            </ValueRow>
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
            {s.catchUp && (
              <ValueRow {...row('catchup')} label="New cards while catching up" value={perDay(s.catchUpNewPerDay)}>
                <StepperBody
                  note="Used instead of DSA new cards until the imports are reviewed."
                  label="catch-up new cards per day"
                  value={s.catchUpNewPerDay}
                  min={Math.min(s.newPerDay + 1, s.cardsPerDay)}
                  max={s.cardsPerDay}
                  onChange={(v) => saveSettings({ catchUpNewPerDay: v })}
                />
              </ValueRow>
            )}
            <ValueRow {...row('sd-total')} label="HLD cards" value={perDay(s.sdCardsPerDay)}>
              <StepperBody
                note="Total per day, new cards included (1–30)."
                label="HLD cards per day"
                value={s.sdCardsPerDay}
                min={1}
                max={30}
                onChange={(v) => saveSettings({ sdCardsPerDay: v, sdNewPerDay: Math.min(s.sdNewPerDay, v) })}
              />
            </ValueRow>
            <ValueRow {...row('sd-new')} label="HLD new cards" value={perDay(s.sdNewPerDay)}>
              <StepperBody
                note="Cards from chapters marked read, within the total."
                label="new HLD cards per day"
                value={s.sdNewPerDay}
                min={0}
                max={s.sdCardsPerDay}
                onChange={(v) => saveSettings({ sdNewPerDay: v })}
              />
            </ValueRow>
            <ValueRow {...row('lld-total')} label="LLD cards" value={perDay(s.lldCardsPerDay)}>
              <StepperBody
                note="Total per day, new cards included (1–30)."
                label="LLD cards per day"
                value={s.lldCardsPerDay}
                min={1}
                max={30}
                onChange={(v) => saveSettings({ lldCardsPerDay: v, lldNewPerDay: Math.min(s.lldNewPerDay, v) })}
              />
            </ValueRow>
            <ValueRow {...row('lld-new')} label="LLD new cards" value={perDay(s.lldNewPerDay)}>
              <StepperBody
                note="Cards from problems marked solved and patterns marked read, within the total."
                label="new LLD cards per day"
                value={s.lldNewPerDay}
                min={0}
                max={s.lldCardsPerDay}
                onChange={(v) => saveSettings({ lldNewPerDay: v })}
              />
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
