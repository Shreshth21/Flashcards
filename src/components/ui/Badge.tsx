import type { ReactNode } from 'react'
import type { Difficulty } from '../../content/types'
import { difficultyFill, difficultySoft, toneSoft, type Tone } from '../../lib/tone'

/**
 * A small, non-interactive label: h-6, radius-inner, micro text. Tones come from lib/tone.
 * `difficulty` renders the Easy / Medium / Hard badge with the difficulty colours.
 * `dashed` is for something locked or not yet available.
 */
export function Badge({ children, tone = 'neutral', difficulty, dashed = false }: { children?: ReactNode; tone?: Tone; difficulty?: Difficulty; dashed?: boolean }) {
  const look = dashed ? 'border border-dashed border-border-strong text-text-muted' : difficulty ? difficultySoft[difficulty] : toneSoft[tone]
  return <span className={`inline-flex h-6 flex-none items-center gap-1 rounded-inner px-2 text-micro whitespace-nowrap ${look}`}>{children ?? difficulty}</span>
}

/** Difficulty as an 8px dot, for dense lists. Carries the word for screen readers. */
export function DifficultyDot({ d }: { d: Difficulty }) {
  return (
    <span className={`inline-block h-2 w-2 flex-none rounded-full ${difficultyFill[d]}`} role="img" aria-label={d} />
  )
}

/** A selectable pill (filters, options). Selected: raised fill and full-strength text; never an accent fill. */
export function Chip({ children, selected = false, onClick, role }: { children: ReactNode; selected?: boolean; onClick: () => void; role?: 'radio' }) {
  return (
    <button
      type="button"
      onClick={onClick}
      role={role}
      aria-pressed={role ? undefined : selected}
      aria-checked={role ? selected : undefined}
      className={`inline-flex min-h-8 max-w-full flex-none in-row-fit:min-w-0 in-row-fit:shrink in-row-fit:break-words items-center gap-1.5 rounded-full border px-3 py-1 text-left text-small font-semibold transition-colors ${
        selected ? 'border-text-muted bg-surface-2 text-text' : 'border-border-strong text-text-muted hover:text-text'
      }`}
    >
      {children}
    </button>
  )
}

/** Pick one of a few short options as chips (replaces PillChoice). */
export function ChipGroup<T extends string>({ value, options, onChange, label }: { value: T; options: { value: T; label: string }[]; onChange: (v: T) => void; label: string }) {
  return (
    <div role="radiogroup" aria-label={label} className="flex flex-wrap gap-2">
      {options.map((o) => (
        <Chip key={o.value} role="radio" selected={value === o.value} onClick={() => onChange(o.value)}>
          {o.label}
        </Chip>
      ))}
    </div>
  )
}

/**
 * A 32px square holding a short number (a chapter's or block's place in the book) at the start of a row.
 * `active` (read) gives it the accent tint; otherwise it is a quiet raised square.
 */
export function IndexTile({ n, active = false }: { n: number | string; active?: boolean }) {
  return (
    <span aria-hidden className={`flex h-8 w-8 flex-none items-center justify-center rounded-inner text-small font-semibold tabular-nums ${active ? 'bg-accent-soft text-on-accent-soft' : 'bg-surface-2 text-text-muted'}`}>
      {n}
    </span>
  )
}
