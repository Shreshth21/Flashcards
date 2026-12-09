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
  className?: string
}

const base =
  'inline-flex flex-none items-center justify-center gap-2 rounded-control whitespace-nowrap transition select-none disabled:cursor-not-allowed disabled:opacity-40 aria-disabled:pointer-events-none aria-disabled:opacity-40'

const sizes: Record<ButtonSize, string> = {
  lg: 'h-13 px-5 text-heading font-bold',
  md: 'h-11 px-4 text-body font-semibold',
  sm: 'h-9 px-3 text-small font-semibold',
}

const variants: Record<ButtonVariant, string> = {
  primary: 'bg-accent text-on-accent hover:brightness-110',
  secondary: 'border border-border-strong bg-surface-2 text-text hover:bg-border-strong',
  ghost: 'text-accent hover:bg-surface-2',
  danger: 'bg-danger-solid text-on-danger-solid hover:brightness-95',
}

/** The class string for a button look. Exported for the rare element that must look like a button but isn't one. */
export function buttonClass({ variant = 'primary', size = 'md', block, muted, className = '' }: ButtonLook) {
  const v = variant === 'ghost' && muted ? 'text-text-muted hover:bg-surface-2 hover:text-text' : variants[variant]
  return `${base} ${sizes[size]} ${v} ${block ? 'w-full' : ''} ${className}`
}

