import { useEffect, useLayoutEffect, useState, type ReactNode } from 'react'
import { lockScroll, unlockScroll } from '../lib/scroll'
import type { Difficulty } from '../content/types'

const diffBg: Record<Difficulty, string> = {
  Easy: 'bg-[#143326] text-easy',
  Medium: 'bg-[#3A2E14] text-medium',
  Hard: 'bg-[#3A1A1C] text-hard',
}

export function DifficultyBadge({ d }: { d: Difficulty }) {
  return <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${diffBg[d]}`}>{d}</span>
}

export function Chip({ children, active, onClick }: { children: ReactNode; active?: boolean; onClick?: () => void }) {
  const cls = active
    ? 'bg-accent text-bg font-semibold border-accent'
    : 'border-line-2 text-ink-2'
  if (!onClick)
    return <span className={`rounded-full border px-2.5 py-1 text-xs ${cls}`}>{children}</span>
  return (
    <button type="button" onClick={onClick} aria-pressed={active} className={`min-h-9 rounded-full border px-3 text-xs transition-colors ${active ? '' : 'hover:border-muted hover:text-ink'} ${cls}`}>
      {children}
    </button>
  )
}

export function PatternChip({ children }: { children: ReactNode }) {
  return <span className="rounded-full bg-accent-soft px-3 py-1 text-[13px] font-semibold text-[#B7C5FF]">{children}</span>
}

export function Segmented<T extends string>({
  value,
  options,
  onChange,
  label,
}: {
  value: T
  options: { value: T; label: string }[]
  onChange: (v: T) => void
  label: string
}) {
  return (
    <div role="radiogroup" aria-label={label} className="flex rounded-[10px] border border-line bg-surface p-[3px]">
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          role="radio"
          aria-checked={value === o.value}
          onClick={() => onChange(o.value)}
          className={`h-9 flex-1 rounded-lg text-[13px] font-semibold transition-colors ${value === o.value ? 'bg-line-2 text-ink' : 'text-muted hover:text-ink'}`}
        >
          {o.label}
        </button>
      ))}
    </div>
  )
}

export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <section className={`rounded-[18px] border border-line bg-surface p-4 ${className}`}>{children}</section>
}

export function SectionLabel({ children }: { children: ReactNode }) {
  return <h3 className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">{children}</h3>
}

export function Sheet({ open, onClose, title, children }: { open: boolean; onClose: () => void; title: string; children: ReactNode }) {
  // Freeze the page behind the sheet (iOS-safe); layout effect so it is released before the next page scrolls.
  useLayoutEffect(() => {
    if (!open) return
    lockScroll()
    return unlockScroll
  }, [open])
  useEffect(() => {
    if (!open) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])
  if (!open) return null
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-black/60 md:items-center md:p-6" onClick={onClose}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className="pb-safe max-h-[88dvh] w-full max-w-[480px] overflow-y-auto overscroll-contain rounded-t-3xl border-t border-line bg-surface px-5 pt-5 md:rounded-3xl md:border md:pb-5"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mx-auto mb-4 h-1 w-10 rounded-full bg-line-2 md:hidden" />
        <h2 className="mb-4 text-lg font-semibold">{title}</h2>
        {children}
      </div>
    </div>
  )
}

/**
 * A yes/no sheet: the body, then Cancel and the action as two equal buttons side by side.
 * `tone="danger"` makes the action solid red. The action can be held off with `disabled`
 * (e.g. until a word is typed); it is also disabled while `onConfirm` runs.
 */
export function ConfirmSheet({
  open,
  onClose,
  title,
  children,
  confirmLabel,
  onConfirm,
  tone = 'accent',
  disabled = false,
}: {
  open: boolean
  onClose: () => void
  title: string
  children?: ReactNode
  confirmLabel: string
  onConfirm: () => void | Promise<void>
  tone?: 'accent' | 'danger'
  disabled?: boolean
}) {
  const [busy, setBusy] = useState(false)
  const action =
    tone === 'danger'
      ? 'bg-[#E5484D] text-white enabled:hover:bg-[#D93D42] disabled:bg-[#E5484D]/35 disabled:text-white/60'
      : 'bg-accent text-bg enabled:hover:brightness-110 disabled:opacity-40'
  return (
    <Sheet open={open} onClose={onClose} title={title}>
      {children && <div className="flex flex-col gap-3 text-sm leading-relaxed text-ink-2">{children}</div>}
      <div className={`grid grid-cols-2 gap-2.5 ${children ? 'mt-5' : ''}`}>
        <button
          type="button"
          onClick={onClose}
          className="h-12 rounded-xl border border-line-2 bg-surface-2 text-[15px] font-semibold text-ink hover:bg-line-2"
        >
          Cancel
        </button>
        <button
          type="button"
          disabled={disabled || busy}
          onClick={async () => {
            setBusy(true)
            try {
              await onConfirm()
            } finally {
              setBusy(false)
            }
          }}
          className={`h-12 rounded-xl text-[15px] font-semibold transition-colors disabled:cursor-not-allowed ${action}`}
        >
          {confirmLabel}
        </button>
      </div>
    </Sheet>
  )
}

/** An on/off switch (iOS style). */
export function Switch({ checked, onChange, label, id }: { checked: boolean; onChange: (v: boolean) => void; label: string; id?: string }) {
  return (
    <button
      id={id}
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      onClick={() => onChange(!checked)}
      className={`relative h-[30px] w-[50px] flex-none rounded-full transition-colors ${checked ? 'bg-accent' : 'bg-line-2'}`}
    >
      <span
        aria-hidden
        className={`absolute top-[3px] left-[3px] h-6 w-6 rounded-full bg-white shadow transition-transform ${checked ? 'translate-x-5' : ''}`}
      />
    </button>
  )
}

/** Phone: a single 480px column. Tablet/laptop: a wider canvas that each screen lays out in columns. */
export function Page({ children, className = '', width = 'wide' }: { children: ReactNode; className?: string; width?: 'wide' | 'medium' }) {
  const max = width === 'wide' ? 'md:max-w-6xl' : 'md:max-w-3xl'
  return (
    <div className={`pt-safe mx-auto flex w-full max-w-[480px] flex-col gap-4 px-4 pb-6 md:px-8 md:pt-8 md:pb-10 ${max} ${className}`}>
      {children}
    </div>
  )
}

export function ProgressBar({ value, color = 'bg-accent', className = 'h-2' }: { value: number; color?: string; className?: string }) {
  return (
    <div className={`overflow-hidden rounded-full bg-line ${className}`}>
      <div className={`h-full rounded-full ${color}`} style={{ width: `${Math.round(Math.min(1, Math.max(0, value)) * 100)}%` }} />
    </div>
  )
}

/** Text tabs with an underline for the active one. Optional text on the right of the same row. */
export function TextTabs<T extends string>({
  value,
  options,
  onChange,
  label,
  right,
}: {
  value: T
  options: { value: T; label: string }[]
  onChange: (v: T) => void
  label: string
  right?: ReactNode
}) {
  return (
    <div className="flex flex-wrap items-end gap-x-5 gap-y-1 border-b border-line">
      <div role="tablist" aria-label={label} className="flex gap-5">
        {options.map((o) => (
          <button
            key={o.value}
            type="button"
            role="tab"
            aria-selected={value === o.value}
            onClick={() => onChange(o.value)}
            className={`-mb-px min-h-11 border-b-2 px-0.5 text-[15px] font-semibold transition-colors ${value === o.value ? 'border-ink text-ink' : 'border-transparent text-muted hover:text-ink'}`}
          >
            {o.label}
          </button>
        ))}
      </div>
      {right && <span className="ml-auto pb-3 text-[13px] text-muted">{right}</span>}
    </div>
  )
}

/** Small pill choices (one selected), quieter than Segmented. */
export function PillChoice<T extends string>({
  value,
  options,
  onChange,
  label,
}: {
  value: T
  options: { value: T; label: string }[]
  onChange: (v: T) => void
  label: string
}) {
  return (
    <div role="radiogroup" aria-label={label} className="flex flex-wrap gap-1.5">
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          role="radio"
          aria-checked={value === o.value}
          onClick={() => onChange(o.value)}
          className={`min-h-9 rounded-full border px-3.5 text-[13px] font-semibold transition-colors ${value === o.value ? 'border-line-2 bg-line-2 text-ink' : 'border-line text-muted hover:border-line-2 hover:text-ink'}`}
        >
          {o.label}
        </button>
      ))}
    </div>
  )
}
