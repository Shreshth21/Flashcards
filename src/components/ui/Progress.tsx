import type { ReactNode } from 'react'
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

/**
 * The Revise ring. Accent while in progress, success when complete. With `segments`, the ring is
 * split into one arc per item (one per card today), so progress reads as "cards", not "percent".
 * Size is in px because it is a drawing; keep the default unless a layout needs a smaller ring.
 */
export function ProgressRing({
  done,
  total,
  size = 132,
  stroke = 9,
  segments = false,
  children,
}: {
  done: number
  total: number
  size?: number
  stroke?: number
  segments?: boolean
  children?: ReactNode
}) {
  const r = (size - stroke) / 2
  const c = 2 * Math.PI * r
  const complete = total > 0 && done >= total
  const color = complete ? 'var(--color-success)' : 'var(--color-accent)'
  const track = 'var(--color-border-strong)'
  const center = size / 2
  // Segmented: n arcs with a gap between them (gap in px along the circumference).
  const n = segments ? Math.max(1, total) : 0
  const gap = n > 1 ? Math.min(stroke * 1.6, c / n / 3) : 0
  const seg = n ? c / n - gap : 0
  return (
    <div className="relative flex-none" style={{ width: size, height: size }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="-rotate-90" aria-hidden>
        {segments ? (
          Array.from({ length: n }, (_, i) => (
            <circle
              key={i}
              cx={center}
              cy={center}
              r={r}
              fill="none"
              stroke={i < done ? color : track}
              strokeWidth={stroke}
              strokeLinecap={n > 1 ? 'butt' : 'round'}
              strokeDasharray={`${seg} ${c - seg}`}
              strokeDashoffset={-(i * (c / n) + gap / 2)}
              className="transition-[stroke] duration-500 motion-reduce:transition-none"
            />
          ))
        ) : (
          <>
            <circle cx={center} cy={center} r={r} fill="none" stroke={track} strokeWidth={stroke} />
            {done > 0 && total > 0 && (
              <circle
                cx={center}
                cy={center}
                r={r}
                fill="none"
                stroke={color}
                strokeWidth={stroke}
                strokeLinecap="round"
                strokeDasharray={c}
                strokeDashoffset={c * (1 - Math.min(1, done / total))}
                className="transition-[stroke-dashoffset] duration-500 motion-reduce:transition-none"
              />
            )}
          </>
        )}
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">{children}</div>
    </div>
  )
}
