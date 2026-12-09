import type { ReactNode } from 'react'

/**
 * A quiet label over a group of content: sentence case, small, semibold, muted. Never uppercase,
 * never letter-spaced. If the group needs a real title (a card's name), use CardHeader instead.
 */
export function SectionLabel({ children, as: H = 'h3', className = '' }: { children: ReactNode; as?: 'h2' | 'h3' | 'p'; className?: string }) {
  return <H className={`text-small font-semibold text-text-muted ${className}`}>{children}</H>
}
