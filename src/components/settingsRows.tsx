import { useId, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { IconChevron } from './icons'
import { Switch } from './ui'

/*
 * iOS-Settings-style building blocks: a group is a small uppercase label over a rounded
 * card of rows separated by hairlines, with an optional footnote under it.
 */

const rowBase = 'flex min-h-[52px] w-full items-center gap-3 px-4 py-2.5 text-left'

export function Group({ label, footer, children }: { label: string; footer?: ReactNode; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-1.5">
      <h2 className="m-0 px-4 text-xs font-semibold tracking-[0.06em] text-muted uppercase">{label}</h2>
      <div className="flex flex-col divide-y divide-line overflow-hidden rounded-2xl border border-line bg-surface">{children}</div>
      {footer && <div className="m-0 px-4 text-xs leading-relaxed text-muted">{footer}</div>}
    </section>
  )
}

function RowText({ label, hint, tone }: { label: ReactNode; hint?: ReactNode; tone?: 'danger' | 'accent' }) {
  const color = tone === 'danger' ? 'text-hard' : tone === 'accent' ? 'text-accent' : 'text-ink'
  return (
    <span className="flex min-w-0 flex-1 flex-col gap-0.5">
      <span className={`truncate text-[15px] ${color}`}>{label}</span>
      {hint && <span className="text-xs leading-snug text-muted">{hint}</span>}
    </span>
  )
}

/** A row with a switch on the right; tapping anywhere on the row flips it. */
export function ToggleRow({ label, hint, checked, onChange }: { label: string; hint?: ReactNode; checked: boolean; onChange: (v: boolean) => void }) {
  const id = useId()
  return (
    <div className={rowBase}>
      <label htmlFor={id} className="flex min-w-0 flex-1 cursor-pointer flex-col gap-0.5">
        <span className="text-[15px] text-ink">{label}</span>
        {hint && <span className="text-xs leading-snug text-muted">{hint}</span>}
      </label>
      <Switch id={id} checked={checked} onChange={onChange} label={label} />
    </div>
  )
}

/** A row showing its current value; tapping it expands the control under it. */
export function ValueRow({
  id,
  label,
  hint,
  value,
  open,
  onToggle,
  children,
}: {
  id: string
  label: string
  hint?: ReactNode
  value: ReactNode
  open: boolean
  onToggle: (id: string) => void
  children: ReactNode
}) {
  return (
    <div>
      <button type="button" aria-expanded={open} aria-controls={`row-${id}`} onClick={() => onToggle(id)} className={`${rowBase} hover:bg-surface-2/60`}>
        <RowText label={label} hint={hint} />
        <span className={`flex-none text-[15px] ${open ? 'text-accent' : 'text-muted'}`}>{value}</span>
        <IconChevron size={16} className={`flex-none text-muted transition-transform ${open ? 'rotate-90' : ''}`} />
      </button>
      {open && (
        <div id={`row-${id}`} className="px-4 pt-1 pb-4">
          {children}
        </div>
      )}
    </div>
  )
}

/** A tappable row that opens something (a sheet, a page, a download). */
export function NavRow({
  label,
  hint,
  value,
  onClick,
  to,
  tone,
  chevron = true,
}: {
  label: ReactNode
  hint?: ReactNode
  value?: ReactNode
  onClick?: () => void
  to?: string
  tone?: 'danger' | 'accent'
  chevron?: boolean
}) {
  const inner = (
    <>
      <RowText label={label} hint={hint} tone={tone} />
      {value !== undefined && <span className="flex-none text-[15px] text-muted">{value}</span>}
      {chevron && <IconChevron size={16} className="flex-none text-muted" />}
    </>
  )
  if (to)
    return (
      <Link to={to} className={`${rowBase} hover:bg-surface-2/60`}>
        {inner}
      </Link>
    )
  return (
    <button type="button" onClick={onClick} className={`${rowBase} hover:bg-surface-2/60`}>
      {inner}
    </button>
  )
}

/** A read-only row: label on the left, value on the right. */
export function InfoRow({ label, value }: { label: string; value: ReactNode }) {
  return (
    <div className={rowBase}>
      <RowText label={label} />
      <span className="flex-none text-[15px] text-muted">{value}</span>
    </div>
  )
}

export function Stepper({ value, min, max, onChange, label }: { value: number; min: number; max: number; onChange: (v: number) => void; label: string }) {
  return (
    <div className="flex flex-none items-center gap-1 rounded-xl border border-line-2 bg-bg">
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
