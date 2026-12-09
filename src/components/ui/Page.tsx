import type { ReactNode } from 'react'
import { usePane } from './pane'

/**
 * The page column. Phone: one 480px column with safe-area padding. md+: a wider canvas that each
 * screen lays out in columns. Every tab page should use the same `width` so the title never moves
 * when switching tabs (see docs/DESIGN.md, PageHeader). `narrow` keeps the 480px phone column on
 * laptops (drill setup and session end screens). `session` is the review's centred column.
 *
 * The page is a size container (`@container`), so what sits in it can lay out by the page's own
 * width (`@4xl:grid-cols-2`) and look right both as a full page and in a split pane.
 */
export function Page({ children, className = '', width = 'wide' }: { children: ReactNode; className?: string; width?: 'wide' | 'medium' | 'narrow' | 'session' }) {
  const pane = usePane()
  if (pane === 'list') return <div className={`@container flex w-full flex-col gap-4 px-6 pt-8 pb-10 ${className}`}>{children}</div>
  if (pane === 'detail') return <div className={`@container mx-auto flex w-full max-w-6xl flex-col gap-4 px-8 pt-8 pb-10 ${className}`}>{children}</div>
  // narrow: a single centred column on laptops too (drill setup and end screens).
  // session: review sessions, one centred column that is wide on tablets and a little narrower on laptops.
  const max = width === 'wide' ? 'md:max-w-6xl' : width === 'medium' ? 'md:max-w-3xl' : width === 'session' ? 'md:max-w-6xl lg:max-w-5xl' : ''
  return (
    <div className={`@container pt-safe mx-auto flex w-full max-w-phone flex-col gap-4 px-4 pb-6 md:px-8 md:pt-8 md:pb-10 ${max} ${className}`}>
      {children}
    </div>
  )
}
