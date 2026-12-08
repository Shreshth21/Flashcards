import { useRef, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { Card, Page, Segmented, Sheet } from '../components/ui'
import { problems } from '../content'
import { exportData, importData, resetAll, saveSettings } from '../data/actions'
import { backupDue, dismissBackupReminder, lastExportAt, recordExport } from '../data/backupReminder'
import { useSettings } from '../data/hooks'
import { deleteRemoteData, useSyncStatus } from '../sync'
import { AccountCard } from './Account'
import { useBacklog } from '../data/useBacklog'
import sdmLicense from '../content/licenses/system-design-mastery.txt?raw'

function Row({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) {
  return (
    <div className="flex items-center gap-3 py-2">
      <div className="flex flex-1 flex-col">
        <span className="text-[15px]">{label}</span>
        {hint && <span className="text-xs text-muted">{hint}</span>}
      </div>
      {children}
    </div>
  )
}

/** Optional goal date: Revise then shows whether the daily limits get you through in time. */
function GoalRow({ value, onChange }: { value: string | null; onChange: (v: string | null) => void }) {
  return (
    <div className="flex flex-wrap items-center gap-3 py-2">
      <div className="flex min-w-[10rem] flex-1 flex-col">
        <span className="text-[15px]">Goal date</span>
        <span className="text-xs text-muted">Optional. Revise shows whether your daily limits finish in time.</span>
      </div>
      <div className="flex items-center gap-2">
        <input
          type="date"
          aria-label="Goal date"
          value={value ?? ''}
          min={new Date().toISOString().slice(0, 10)}
          onChange={(e) => onChange(e.target.value || null)}
          className="h-11 rounded-xl border border-line-2 bg-bg px-3 text-[15px] text-ink [color-scheme:dark]"
        />
        {value && (
          <button type="button" onClick={() => onChange(null)} className="h-11 rounded-xl px-2 text-[13px] font-semibold text-muted hover:text-ink">
            Clear
          </button>
        )}
      </div>
    </div>
  )
}

function Stepper({ value, min, max, onChange, label }: { value: number; min: number; max: number; onChange: (v: number) => void; label: string }) {
  return (
    <div className="flex items-center gap-1 rounded-xl border border-line-2 bg-bg">
      <button type="button" aria-label={`Decrease ${label}`} disabled={value <= min} onClick={() => onChange(value - 1)} className="h-11 w-11 text-lg text-ink-2 disabled:opacity-30">
        −
      </button>
      <span className="w-7 text-center font-mono text-[15px]" aria-live="polite">
        {value}
      </span>
      <button type="button" aria-label={`Increase ${label}`} disabled={value >= max} onClick={() => onChange(value + 1)} className="h-11 w-11 text-lg text-ink-2 disabled:opacity-30">
        +
      </button>
    </div>
  )
}

export default function SettingsScreen() {
  const s = useSettings()
  const fileRef = useRef<HTMLInputElement>(null)
  const [msg, setMsg] = useState<string | null>(null)
  const [resetOpen, setResetOpen] = useState(false)
  const { user } = useSyncStatus()
  const backlog = useBacklog()
  const [showBackup, setShowBackup] = useState(() => backupDue())
  const lastExport = lastExportAt()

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

  return (
    <Page>
      <h1 className="m-0 pt-1 text-[26px] font-bold tracking-tight md:text-[32px]">Settings</h1>
      <div className="grid gap-4 md:grid-cols-2 md:items-start md:gap-6">

      <Card className="flex flex-col divide-y divide-line py-2">
        <span className="pb-1 text-xs font-semibold tracking-[0.06em] text-muted uppercase">DSA · NeetCode 150</span>
        <Row label="Cards per day" hint="Total, new cards included">
          <Stepper label="cards per day" value={s.cardsPerDay} min={1} max={50} onChange={(v) => saveSettings({ cardsPerDay: v, newPerDay: Math.min(s.newPerDay, v) })} />
        </Row>
        <Row label="New cards per day" hint="Newly solved problems, within the total">
          <Stepper label="new cards per day" value={s.newPerDay} min={0} max={s.cardsPerDay} onChange={(v) => saveSettings({ newPerDay: v })} />
        </Row>
        {(backlog > 0 || s.catchUp) && (
          <div className="flex flex-col gap-2 py-2">
            <label className="flex items-center gap-3">
              <span className="flex flex-1 flex-col">
                <span className="text-[15px]">Catch up on imports</span>
                <span className="text-xs text-muted">
                  {backlog > 0
                    ? `${backlog} imported problem${backlog === 1 ? '' : 's'} waiting for a first review. Turns itself off when they're done.`
                    : 'Imports all reviewed; this turns off on its own.'}
                </span>
              </span>
              <input
                type="checkbox"
                checked={s.catchUp}
                onChange={(e) => saveSettings({ catchUp: e.target.checked, catchUpOffer: false })}
                className="h-6 w-6 accent-[#8FA6FF]"
                aria-label="Catch up on imports"
              />
            </label>
            {s.catchUp && (
              <Row label="New cards per day while catching up">
                <Stepper
                  label="catch-up new cards per day"
                  value={s.catchUpNewPerDay}
                  min={Math.min(s.newPerDay + 1, s.cardsPerDay)}
                  max={s.cardsPerDay}
                  onChange={(v) => saveSettings({ catchUpNewPerDay: v })}
                />
              </Row>
            )}
          </div>
        )}
        <GoalRow value={s.goalDate} onChange={(goalDate) => saveSettings({ goalDate })} />
        <Row label="Day starts at" hint="Late-night reviews count for the previous day">
          <select
            value={s.dayStartHour}
            onChange={(e) => saveSettings({ dayStartHour: Number(e.target.value) })}
            aria-label="Day starts at"
            className="h-11 rounded-xl border border-line-2 bg-bg px-3 text-[15px] text-ink"
          >
            {[0, 1, 2, 3, 4, 5, 6].map((h) => (
              <option key={h} value={h}>
                {h === 0 ? '12:00 am' : `${h}:00 am`}
              </option>
            ))}
          </select>
        </Row>
      </Card>

      <Card className="flex flex-col divide-y divide-line py-2">
        <span className="pb-1 text-xs font-semibold tracking-[0.06em] text-muted uppercase">System Design</span>
        <Row label="Cards per day" hint="Total, new cards included. A design card takes ~5 min.">
          <Stepper label="system design cards per day" value={s.sdCardsPerDay} min={1} max={30} onChange={(v) => saveSettings({ sdCardsPerDay: v, sdNewPerDay: Math.min(s.sdNewPerDay, v) })} />
        </Row>
        <Row label="New cards per day" hint="Cards from chapters marked read, within the total">
          <Stepper label="new system design cards per day" value={s.sdNewPerDay} min={0} max={s.sdCardsPerDay} onChange={(v) => saveSettings({ sdNewPerDay: v })} />
        </Row>
        <GoalRow value={s.sdGoalDate} onChange={(sdGoalDate) => saveSettings({ sdGoalDate })} />
      </Card>

      <Card className="flex flex-col gap-3">
        <div className="flex flex-col gap-2">
          <span className="text-[15px]">Session order</span>
          <Segmented
            label="Session order"
            value={s.order}
            onChange={(order) => saveSettings({ order })}
            options={[
              { value: 'warmup', label: 'Warm-up mix' },
              { value: 'weakest', label: 'Weakest first' },
              { value: 'shuffle', label: 'Shuffle' },
            ]}
          />
          <span className="text-xs text-muted">
            {s.order === 'warmup'
              ? 'Opens with cards you know, mixes in the hard ones, ends on a win.'
              : s.order === 'weakest'
                ? 'Hardest cards first. Good for interview week.'
                : 'Random order.'}
          </span>
        </div>
        <label className="flex items-center gap-3">
          <span className="flex flex-1 flex-col">
            <span className="text-[15px]">Hide solutions until solved</span>
            <span className="text-xs text-muted">Unsolved problems show only the statement until you tap Show solution</span>
          </span>
          <input
            type="checkbox"
            checked={s.hideUnsolved}
            onChange={(e) => saveSettings({ hideUnsolved: e.target.checked })}
            className="h-6 w-6 accent-[#8FA6FF]"
          />
        </label>
        <div className="flex flex-col gap-2">
          <span className="text-[15px]">Default code view</span>
          <Segmented
            label="Default code view"
            value={s.codeView}
            onChange={(codeView) => saveSettings({ codeView })}
            options={[
              { value: 'pseudo', label: 'Pseudocode' },
              { value: 'java', label: 'Java' },
            ]}
          />
        </div>
      </Card>

      <Card className="flex flex-col gap-2">
        <span className="text-[15px] font-semibold">Import from LeetCode</span>
        <p className="m-0 text-sm text-muted">Mark every NeetCode 150 problem you've already solved on LeetCode in one go. Needs a laptop.</p>
        <Link to="/import" className="flex h-11 items-center justify-center rounded-xl border border-line-2 text-sm font-semibold text-accent hover:bg-surface-2">
          Open import
        </Link>
      </Card>

      <AccountCard />

      <Card className="flex flex-col gap-2">
        <span className="text-[15px] font-semibold">Your data</span>
        {showBackup && (
          <div className="flex flex-col gap-2 rounded-xl border border-medium/30 bg-medium/10 p-3 text-sm text-ink-2">
            <span>
              It's been a while since your last backup. Export a copy now and then, so your progress is safe even if sync or this device has a
              problem.
            </span>
            <button
              type="button"
              onClick={() => {
                dismissBackupReminder()
                setShowBackup(false)
              }}
              className="h-9 self-start text-[13px] font-semibold text-muted"
            >
              Remind me next month
            </button>
          </div>
        )}
        {lastExport && <span className="text-xs text-muted">Last exported on this device: {new Date(lastExport).toLocaleDateString()}</span>}
        <div className="grid grid-cols-2 gap-2">
          <button type="button" onClick={doExport} className="h-11 rounded-xl border border-line-2 text-sm font-semibold text-accent">
            Export
          </button>
          <button type="button" onClick={() => fileRef.current?.click()} className="h-11 rounded-xl border border-line-2 text-sm font-semibold text-accent">
            Import
          </button>
        </div>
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
        <button type="button" onClick={() => setResetOpen(true)} className="h-11 rounded-xl text-sm text-hard">
          Reset all progress
        </button>
        {msg && (
          <p role="status" className="m-0 text-sm text-ink-2">
            {msg}
          </p>
        )}
      </Card>

      <Card className="flex flex-col gap-2">
        <span className="text-[15px] font-semibold">Credits</span>
        <p className="m-0 text-sm text-muted">
          Nine system design building blocks are adapted from{' '}
          <a href="https://github.com/mannietech15/system-design-mastery" target="_blank" rel="noreferrer" className="text-accent underline-offset-2 hover:underline">
            system-design-mastery
          </a>
          , used under the MIT License. Copyright (c) 2026 Mannie.
        </p>
        <details className="group rounded-xl border border-line">
          <summary className="flex h-11 cursor-pointer list-none items-center justify-between px-3 text-sm font-semibold text-accent">
            MIT License text
            <span aria-hidden className="text-muted transition-transform group-open:rotate-90">›</span>
          </summary>
          <pre className="m-0 border-t border-line px-3 py-3 font-mono text-[11.5px] leading-relaxed whitespace-pre-wrap text-ink-2">{sdmLicense.replace(/(?<!\n)\n(?!\n)/g, ' ')}</pre>
        </details>
      </Card>

      </div>
      <p className="m-0 text-center text-xs text-muted">
        Flashcards v{__APP_VERSION__} · {problems.filter((p) => p.hasContent).length}/{problems.length} write-ups
      </p>

      <Sheet open={resetOpen} onClose={() => setResetOpen(false)} title="Reset all progress?">
        <p className="mt-0 text-sm text-ink-2">
          This deletes every solved mark, review and note {user ? 'on this device and in your synced account' : 'on this device'}. It can't be undone; export
          first if unsure.
        </p>
        <div className="flex flex-col gap-2 pb-2">
          <button
            type="button"
            onClick={async () => {
              try {
                if (user) await deleteRemoteData()
                await resetAll()
                setMsg('All progress reset.')
              } catch (e) {
                setMsg(`Reset failed: ${e instanceof Error ? e.message : String(e)}`)
              }
              setResetOpen(false)
            }}
            className="h-12 rounded-xl bg-[#3A1A1C] font-semibold text-[#FFB3B5]"
          >
            Reset everything
          </button>
          <button type="button" onClick={() => setResetOpen(false)} className="h-12 text-sm text-muted">
            Cancel
          </button>
        </div>
      </Sheet>
    </Page>
  )
}
