/*
 * DEPRECATED. The pre-design-system primitives, kept byte-for-byte so unmigrated screens look
 * exactly as before. Do not use in new code: see docs/DESIGN.md for the replacement of each.
 * `npm run lint:design` counts every import of this file as a violation, so the design
 * baseline only shrinks as screens move to the canonical components in ./index.ts.
 *
 *   Card -> Card / Inset / RowGroup        SectionLabel -> SectionLabel (sentence case)
 *   ProgressBar -> ProgressBar (size, tone) Segmented -> Segmented
 *   TextTabs -> TextTabs                    Chip -> Chip / ChipGroup
 *   DifficultyBadge -> Badge difficulty     PatternChip -> Badge tone="accent"
 *   PillChoice -> ChipGroup
 */
import type { ReactNode } from 'react'
import type { Difficulty } from '../../content/types'

const diffBg: Record<Difficulty, string> = {
  Easy: 'bg-[#143326] text-easy',
  Medium: 'bg-[#3A2E14] text-medium',
  Hard: 'bg-[#3A1A1C] text-hard',
}

/** @deprecated Use Badge difficulty={d}. */
export function DifficultyBadge({ d }: { d: Difficulty }) {
  return <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${diffBg[d]}`}>{d}</span>
}

/** @deprecated Use Chip / ChipGroup. */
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

/** @deprecated Use Badge tone="accent". */
export function PatternChip({ children }: { children: ReactNode }) {
  return <span className="rounded-full bg-accent-soft px-3 py-1 text-[13px] font-semibold text-[#B7C5FF]">{children}</span>
}

/** @deprecated Use Segmented from ./Tabs. */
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

/** @deprecated Use Card, Inset or RowGroup. */
export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <section className={`rounded-[18px] border border-line bg-surface p-4 ${className}`}>{children}</section>
}

/** @deprecated Use SectionLabel (sentence case). */
export function SectionLabel({ children }: { children: ReactNode }) {
  return <h3 className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">{children}</h3>
}

/** @deprecated Use ProgressBar from ./Progress. */
export function ProgressBar({ value, color = 'bg-accent', className = 'h-2' }: { value: number; color?: string; className?: string }) {
  return (
    <div className={`overflow-hidden rounded-full bg-line ${className}`}>
      <div className={`h-full rounded-full ${color}`} style={{ width: `${Math.round(Math.min(1, Math.max(0, value)) * 100)}%` }} />
    </div>
  )
}

/** @deprecated Use TextTabs from ./Tabs. */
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

/** @deprecated Use ChipGroup. */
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
