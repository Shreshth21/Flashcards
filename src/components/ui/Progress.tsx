import { toneFill, type Tone } from '../../lib/tone'

/** A thin bar. `sm` 4px inside rows and lists, `md` 6px in session headers and cards. Track is the border colour. */
export function ProgressBar({ value, size = 'md', tone = 'accent', label }: { value: number; size?: 'sm' | 'md'; tone?: Tone; label?: string }) {
  const pct = Math.round(Math.min(1, Math.max(0, Number.isFinite(value) ? value : 0)) * 100)
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={pct}
      className={`overflow-hidden rounded-full bg-border ${size === 'sm' ? 'h-1' : 'h-1.5'}`}
    >
      <div className={`h-full rounded-full ${toneFill[tone]}`} style={{ width: `${pct}%` }} />
    </div>
  )
}
