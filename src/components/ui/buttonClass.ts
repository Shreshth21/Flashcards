export type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger'
/** lg 52px: the one main action of a screen. md 44px: default (sheets, cards, sidebar). sm 36px: inline row actions. */
export type ButtonSize = 'lg' | 'md' | 'sm'

export interface ButtonLook {
  variant?: ButtonVariant
  size?: ButtonSize
  /** Full width. */
  block?: boolean
  /** `ghost` only: muted text for quiet actions (Later, Unmark, Clear) instead of accent. */
  muted?: boolean
  /** Let a long label wrap onto more lines (left-aligned, height grows from the size's minimum). */
  wrap?: boolean
  className?: string
}

const base =
  'inline-flex flex-none items-center gap-2 rounded-control transition select-none disabled:cursor-not-allowed disabled:opacity-40 aria-disabled:pointer-events-none aria-disabled:opacity-40'

const sizes: Record<ButtonSize, string> = {
  lg: 'px-5 text-heading font-bold',
  md: 'px-4 text-body font-semibold',
  sm: 'px-3 text-small font-semibold',
}
const heights: Record<ButtonSize, string> = { lg: 'h-13', md: 'h-11', sm: 'h-9' }
const minHeights: Record<ButtonSize, string> = { lg: 'min-h-13', md: 'min-h-11', sm: 'min-h-9' }

const variants: Record<ButtonVariant, string> = {
  primary: 'bg-accent text-on-accent hover:brightness-110',
  secondary: 'border border-border-strong bg-surface-2 text-text hover:bg-border-strong',
  ghost: 'text-accent hover:bg-surface-2',
  danger: 'bg-danger-solid text-on-danger-solid hover:brightness-95',
}

/** The class string for a button look. Exported for the rare element that must look like a button but isn't one. */
export function buttonClass({ variant = 'primary', size = 'md', block, muted, wrap, className = '' }: ButtonLook) {
  const v = variant === 'ghost' && muted ? 'text-text-muted hover:bg-surface-2 hover:text-text' : variants[variant]
  const shape = wrap ? `${minHeights[size]} justify-start py-2 text-left` : `${heights[size]} justify-center whitespace-nowrap`
  return `${base} ${sizes[size]} ${shape} ${v} ${block ? 'w-full' : ''} ${className}`
}

