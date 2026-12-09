import type { ReactNode } from 'react'
import { accuracyTone, toneText, type Tone } from '../../lib/tone'

export interface Stat {
  value: ReactNode
  label: string
  /** Colour of the value. Default: text (no judgement). */
  tone?: Tone
  /** 0–1. Colours the value with the shared accuracy rule (green >= 80%, amber >= 50%, red below). Wins over `tone`. */
  accuracy?: number
}

/**
 * The one row of figures: "12 day streak  84% recall  230 reviews". Values heading size, semibold,
 * tabular; labels small and muted. `align="center"` under a centred card, `start` everywhere else.
 */
export function StatLine({ items, align = 'start', className = '' }: { items: Stat[]; align?: 'start' | 'center'; className?: string }) {
  return (
    <div className={`flex flex-wrap items-baseline gap-x-4 gap-y-1 ${align === 'center' ? 'justify-center text-center' : ''} ${className}`}>
      {items.map((s) => {
        const tone = s.accuracy !== undefined ? accuracyTone(s.accuracy) : (s.tone ?? 'neutral')
        return (
          <span key={s.label} className="inline-flex items-baseline gap-1.5">
            <span className={`text-heading tabular-nums ${toneText[tone]}`}>{s.value}</span>
            <span className="text-small text-text-muted">{s.label}</span>
          </span>
        )
      })}
    </div>
  )
}
