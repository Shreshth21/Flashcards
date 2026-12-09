import type { ReactNode } from 'react'

/**
 * The page column. Phone: one 480px column with safe-area padding. md+: a wider canvas that each
 * screen lays out in columns. Every tab page should use the same `width` so the title never moves
 * when switching tabs (see docs/DESIGN.md, PageHeader). `narrow` keeps the 480px phone column on
 * laptops (drill setup and session end screens).
 */
export function Page({ children, className = '', width = 'wide' }: { children: ReactNode; className?: string; width?: 'wide' | 'medium' | 'narrow' }) {
  // narrow: a single centred column on laptops too (drill setup and end screens).
  const max = width === 'wide' ? 'md:max-w-6xl' : width === 'medium' ? 'md:max-w-3xl' : ''
  return (
    <div className={`pt-safe mx-auto flex w-full max-w-phone flex-col gap-4 px-4 pb-6 md:px-8 md:pt-8 md:pb-10 ${max} ${className}`}>
      {children}
    </div>
  )
}
