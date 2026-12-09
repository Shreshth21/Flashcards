import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { IconChevron } from '../icons'

/**
 * One row of a list. min-height 48 (compact: 40, for read-only stats), px-4.
 * leading: a CheckMark, DifficultyDot or icon. title: body text. subtitle: small muted.
 * trailing: small tabular-nums muted text, or a sm Button. Pass `to` for a link row (adds a chevron)
 * or `onClick` for a button row. Interactive rows get a hover fill (pointer devices only) and an inset
 * focus ring, so the ring isn't clipped by a RowGroup's rounded edge. Put rows in a RowGroup, or in a flat list with `divide-y divide-border`.
 */
export function ListRow({
  title,
  subtitle,
  leading,
  trailing,
  to,
  onClick,
  compact = false,
  chevron,
  tone = 'default',
  wrap = false,
  flush = false,
}: {
  title: ReactNode
  subtitle?: ReactNode
  leading?: ReactNode
  trailing?: ReactNode
  to?: string
  onClick?: () => void
  compact?: boolean
  /** Defaults to true for link rows. */
  chevron?: boolean
  /** `danger` for a destructive row (Reset progress); `accent` for an action row. */
  tone?: 'default' | 'accent' | 'danger'
  /** Let a long title wrap instead of truncating (sheets, option lists). */
  wrap?: boolean
  /** A row inside a padded Card (not a RowGroup): text lines up with the card's content and the hover fill bleeds 8px. The parent must be a flex column. */
  flush?: boolean
}) {
  const titleColor = tone === 'danger' ? 'text-danger' : tone === 'accent' ? 'text-accent' : 'text-text'
  const interactive = !!(to || onClick)
  const cls = `flex items-center gap-3 py-2 text-left ${flush ? '-mx-2 rounded-inner px-2' : 'w-full px-4'} ${compact ? 'min-h-10' : 'min-h-12'} ${interactive ? 'transition-colors hover:bg-surface-2 focus-visible:-outline-offset-2' : ''}`
  const body = (
    <>
      {leading && <span className="flex flex-none items-center">{leading}</span>}
      <span className="flex min-w-0 flex-1 flex-col">
        <span className={`${wrap ? '' : 'truncate'} text-body ${titleColor}`}>{title}</span>
        {subtitle && <span className="text-small text-text-muted">{subtitle}</span>}
      </span>
      {trailing && <span className="flex flex-none items-center gap-2 text-small text-text-muted tabular-nums">{trailing}</span>}
      {(chevron ?? !!to) && <IconChevron size={16} className="flex-none text-text-muted" />}
    </>
  )
  if (to)
    return (
      <Link to={to} className={cls}>
        {body}
      </Link>
    )
  if (onClick)
    return (
      <button type="button" onClick={onClick} className={cls}>
        {body}
      </button>
    )
  return <div className={cls}>{body}</div>
}
