import type { ButtonHTMLAttributes, ReactNode } from 'react'
import { Link, type LinkProps } from 'react-router-dom'
import { buttonClass, type ButtonLook } from './buttonClass'

type Common = ButtonLook & { children: ReactNode }

/** A button. See docs/DESIGN.md: one `lg` primary per screen at most; destructive actions use `danger`. */
export function Button({ variant, size, block, muted, wrap, className, children, type = 'button', ...rest }: Common & ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button type={type} className={buttonClass({ variant, size, block, muted, wrap, className })} {...rest}>
      {children}
    </button>
  )
}

/** A router link that looks like a Button (e.g. "Start review"). */
export function ButtonLink({ variant, size, block, muted, wrap, className, children, ...rest }: Common & LinkProps) {
  return (
    <Link className={buttonClass({ variant, size, block, muted, wrap, className })} {...rest}>
      {children}
    </Link>
  )
}

/**
 * A round icon-only button: back, close, more. 44px (md) or 36px (sm). `label` is required and
 * becomes the accessible name.
 */
export function IconButton({
  label,
  size = 'md',
  className = '',
  children,
  type = 'button',
  ...rest
}: { label: string; size?: 'md' | 'sm'; children: ReactNode } & Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'aria-label'>) {
  const s = size === 'md' ? 'h-11 w-11' : 'h-9 w-9'
  return (
    <button
      type={type}
      aria-label={label}
      className={`inline-flex flex-none items-center justify-center rounded-full bg-surface text-text-2 transition-colors hover:bg-surface-2 hover:text-text disabled:opacity-40 ${s} ${className}`}
      {...rest}
    >
      {children}
    </button>
  )
}
