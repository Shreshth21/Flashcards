import { useId, type ReactNode } from 'react'
import { IconChevron } from './icons'
import { ListRow, RowGroup, Switch } from './ui'

/*
 * iOS-Settings-style building blocks on top of RowGroup / ListRow: a sentence-case label over a
 * card of rows separated by hairlines, with an optional footnote under it.
 */

/** Same box as ListRow, for the two rows ListRow can't express (a switch, an expanding value). */
const rowBase = 'flex min-h-12 w-full items-center gap-3 px-4 py-2 text-left'

export function Group({ label, footer, children }: { label: string; footer?: ReactNode; children: ReactNode }) {
  return (
    <RowGroup label={label} footer={footer}>
      {children}
    </RowGroup>
  )
}

function RowText({ label, hint }: { label: ReactNode; hint?: ReactNode }) {
  return (
    <span className="flex min-w-0 flex-1 flex-col">
      <span className="min-w-0 break-words text-body text-text">{label}</span>
      {hint && <span className="text-small text-text-muted">{hint}</span>}
    </span>
  )
}

/** A row with a switch on the right; tapping anywhere on the row flips it. */
export function ToggleRow({ label, hint, checked, onChange }: { label: string; hint?: ReactNode; checked: boolean; onChange: (v: boolean) => void }) {
  const id = useId()
  return (
    <div className={rowBase}>
      <label htmlFor={id} className="flex min-w-0 flex-1 cursor-pointer flex-col">
        <span className="text-body text-text">{label}</span>
        {hint && <span className="text-small text-text-muted">{hint}</span>}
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
      <button type="button" aria-expanded={open} aria-controls={`row-${id}`} onClick={() => onToggle(id)} className={`${rowBase} transition-colors hover:bg-surface-2`}>
        <RowText label={label} hint={hint} />
        <span className={`flex-none text-small tabular-nums ${open ? 'text-accent' : 'text-text-muted'}`}>{value}</span>
        <IconChevron size={16} className={`flex-none text-text-muted transition-transform motion-reduce:transition-none ${open ? 'rotate-90' : ''}`} />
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
  return <ListRow title={label} subtitle={hint} trailing={value} onClick={to ? undefined : onClick} to={to} tone={tone} chevron={chevron} />
}

/** A read-only row: label on the left, value on the right. */
export function InfoRow({ label, value }: { label: string; value: ReactNode }) {
  return <ListRow title={label} trailing={value} />
}

export function Stepper({ value, min, max, onChange, label }: { value: number; min: number; max: number; onChange: (v: number) => void; label: string }) {
  return (
    <div className="flex flex-none items-center gap-1 rounded-control border border-border-strong bg-inset">
      <button type="button" aria-label={`Decrease ${label}`} disabled={value <= min} onClick={() => onChange(value - 1)} className="h-11 w-11 text-heading text-text-2 disabled:opacity-40">
        −
      </button>
      <span className="w-7 text-center text-body text-text tabular-nums" aria-live="polite">
        {value}
      </span>
      <button type="button" aria-label={`Increase ${label}`} disabled={value >= max} onClick={() => onChange(value + 1)} className="h-11 w-11 text-heading text-text-2 disabled:opacity-40">
        +
      </button>
    </div>
  )
}
