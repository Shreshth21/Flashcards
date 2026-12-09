import type { MouseEvent, ReactNode } from 'react'
import { IconChevron } from '../icons'
import { ProgressBar } from './Progress'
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
      <RowCard>{children}</RowCard>
      {footer && <div className="px-4 text-small text-text-muted">{footer}</div>}
    </section>
  )
}

/** The card of a RowGroup on its own: rows split by hairlines. For lists whose heading is a GroupHeader. */
export function RowCard({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`flex flex-col divide-y divide-border overflow-hidden rounded-card border border-border bg-surface ${className}`}>{children}</div>
}

/**
 * The heading over one group of a long list (a Browse category, a pattern group): the name in
 * heading type, a muted count on the right, an optional ghost action, and an optional thin
 * progress bar under it. With `fold`, the name and count become a button with a chevron that
 * folds the group (the bar lines up with the name, past the chevron).
 */
export function GroupHeader({
  title,
  meta,
  progress,
  progressLabel,
  action,
  fold,
  className = '',
}: {
  title: ReactNode
  meta?: ReactNode
  /** 0–1: share done. Full is drawn in the success colour. */
  progress?: number
  progressLabel?: string
  action?: ReactNode
  fold?: { open: boolean; onToggle: (e: MouseEvent<HTMLButtonElement>) => void; disabled?: boolean; controls?: string }
  className?: string
}) {
  const label = (
    <>
      <span className="min-w-0 flex-1 break-words text-heading text-text">{title}</span>
      {meta !== undefined && <span className="flex-none text-small text-text-muted tabular-nums">{meta}</span>}
    </>
  )
  return (
    <div className={`flex flex-col gap-1 ${className}`}>
      <div className="row-fit flex min-h-11 items-center gap-1">
        {fold ? (
          <button
            type="button"
            onClick={fold.onToggle}
            disabled={fold.disabled}
            aria-expanded={fold.open}
            aria-controls={fold.controls}
            className={`flex min-h-11 min-w-1/3 flex-1 items-center gap-2 ${action ? 'pr-2' : ''} text-left focus-visible:-outline-offset-2 disabled:cursor-default`}
          >
            <IconChevron size={16} className={`flex-none text-text-muted transition-transform duration-200 motion-reduce:transition-none ${fold.open ? 'rotate-90' : ''}`} />
            {label}
          </button>
        ) : (
          <h2 className={`flex min-w-1/3 flex-1 items-center gap-2 ${action ? 'pr-2' : ''}`}>{label}</h2>
        )}
        {action}
      </div>
      {progress !== undefined && (
        <div className={fold ? 'pl-6' : ''}>
          <ProgressBar size="sm" value={progress} tone={progress >= 1 ? 'success' : 'accent'} label={progressLabel} />
        </div>
      )}
    </div>
  )
}
