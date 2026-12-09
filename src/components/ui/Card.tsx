import type { ReactNode } from 'react'
import { SectionLabel } from './SectionLabel'

type El = 'section' | 'div' | 'article' | 'li'

/**
 * The one container for a block of content: surface, hairline border, radius-card, p-4 (md: p-5).
 * `className` is for layout only (flex, gap, grid placement); never override colour, radius or padding.
 */
export function Card({ children, as: Tag = 'section', flush = false, className = '' }: { children: ReactNode; as?: El; flush?: boolean; className?: string }) {
  return <Tag className={`rounded-card border border-border bg-surface ${flush ? '' : 'p-4 md:p-5'} ${className}`}>{children}</Tag>
}

/** Title row of a card: heading on the left, optional meta or a ghost action on the right. */
export function CardHeader({ title, right, as: H = 'h2' }: { title: ReactNode; right?: ReactNode; as?: 'h2' | 'h3' }) {
  return (
    <div className="row-fit flex items-baseline justify-between gap-3">
      <H className="min-w-1/3 flex-1 text-heading text-text">{title}</H>
      {right && <div className="min-w-0 text-small text-text-muted">{right}</div>}
    </div>
  )
}

/** A block sunk inside a card: worked examples, signals, a tile, a small figure. */
export function Inset({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-control border border-border bg-inset p-3 ${className}`}>{children}</div>
}

/**
 * Grouped rows (iOS-settings style): optional SectionLabel above, a card of ListRows split by
 * hairlines, optional footnote below. Use for settings, option lists in sheets, short stat lists.
 */
export function RowGroup({ label, footer, children, className = '' }: { label?: ReactNode; footer?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={`flex flex-col gap-2 ${className}`}>
      {label && <SectionLabel className="px-4">{label}</SectionLabel>}
      <div className="flex flex-col divide-y divide-border overflow-hidden rounded-card border border-border bg-surface">{children}</div>
      {footer && <div className="px-4 text-small text-text-muted">{footer}</div>}
    </section>
  )
}
