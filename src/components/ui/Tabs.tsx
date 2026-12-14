import type { ReactNode } from 'react'

interface Choice<T extends string> {
  value: T
  options: { value: T; label: string }[]
  onChange: (v: T) => void
  /** Accessible name of the group. */
  label: string
}

/**
 * Page-level view switch with an underline (Problems / Patterns, Chapters / Building blocks).
 * Optional `right`: a short count on the same row.
 */
export function TextTabs<T extends string>({ value, options, onChange, label, right }: Choice<T> & { right?: ReactNode }) {
  return (
    <div className="flex flex-wrap items-end gap-x-5 gap-y-1 border-b border-border">
      <div role="tablist" aria-label={label} className="flex gap-5">
        {options.map((o) => (
          <button
            key={o.value}
            type="button"
            role="tab"
            aria-selected={value === o.value}
            onClick={() => onChange(o.value)}
            className={`-mb-px min-h-11 border-b-2 px-0.5 text-body font-semibold transition-colors ${value === o.value ? 'border-text text-text' : 'border-transparent text-text-muted hover:text-text'}`}
          >
            {o.label}
          </button>
        ))}
      </div>
      {right && <span className="ml-auto pb-3 text-small text-text-muted">{right}</span>}
    </div>
  )
}

/**
 * Pick one of 2–4 equal options inside a page (sections of a problem, code language, drill length).
 * `md` 40px, full width, radius-control. `sm` is a compact full-radius pill that sizes to its
 * content: the deck switcher (DSA / System Design). `wrap` and `columns` are for pickers with long
 * names (walkthrough approaches, chapter diagrams).
 */
export function Segmented<T extends string>({
  value,
  options,
  onChange,
  label,
  size = 'md',
  wrap = false,
  columns,
  block = false,
}: Choice<T> & {
  size?: 'md' | 'sm'
  /** md only: long labels (approach or diagram names) wrap onto two lines instead of being cut. */
  wrap?: boolean
  /** md only: lay many options out in a 2-column grid (diagram picker). */
  columns?: 2
  /** sm only: fill the width, options sharing it equally with tighter padding (the four-deck switcher in the 240 px sidebar). */
  block?: boolean
}) {
  const box = size === 'sm' ? (block ? 'flex w-full rounded-full' : 'inline-flex rounded-full') : columns === 2 ? 'grid w-full grid-cols-2 gap-1 rounded-control' : 'flex w-full rounded-control'
  const item =
    size === 'sm' ? `h-8 rounded-full whitespace-nowrap ${block ? 'min-w-0 flex-1 px-2' : 'px-3.5'}` : wrap ? 'min-h-8 flex-1 rounded-inner px-2 py-1' : 'min-h-8 flex-1 rounded-inner py-1'
  return (
    <div role="radiogroup" aria-label={label} className={`${box} flex-none border border-border bg-surface p-1`}>
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          role="radio"
          aria-checked={value === o.value}
          onClick={() => onChange(o.value)}
          className={`${item} text-small font-semibold transition-colors ${value === o.value ? 'bg-surface-2 text-text' : 'text-text-muted hover:text-text'}`}
        >
          {o.label}
        </button>
      ))}
    </div>
  )
}
