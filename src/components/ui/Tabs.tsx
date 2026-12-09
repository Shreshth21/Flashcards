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
 * content: the deck switcher (DSA / System Design).
 */
export function Segmented<T extends string>({ value, options, onChange, label, size = 'md' }: Choice<T> & { size?: 'md' | 'sm' }) {
  const box = size === 'md' ? 'flex w-full rounded-control' : 'inline-flex rounded-full'
  const item = size === 'md' ? 'h-8 flex-1 rounded-inner' : 'h-8 rounded-full px-3.5 whitespace-nowrap'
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
