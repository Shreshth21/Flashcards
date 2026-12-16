import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { IconChevron, IconExternal } from '../icons'

/**
 * One row of a list. min-height 48 (compact: 40, for read-only stats), px-4.
 * leading: a CheckMark, DifficultyDot or icon. title: body text. subtitle: small muted.
 * trailing: small tabular-nums muted text, or a sm Button. Pass `to` for a link row (adds a chevron)
 * or `onClick` for a button row. Interactive rows get a hover fill (pointer devices only) and an inset
 * focus ring, so the ring isn't clipped by a RowGroup's rounded edge. Put rows in a RowGroup or RowCard, or in a flat list with `divide-y divide-border`.
 * `before` / `after` hold a control of its own (a CheckToggle) beside the row's link rather than inside it;
 * `href` is a link to another site: it opens in a new tab and shows the external-link icon.
 * `current` marks the item open beside a master list (`aria-current`, raised fill).
 */
export function ListRow({
  title,
  subtitle,
  leading,
  trailing,
  to,
  href,
  onClick,
  compact = false,
  chevron,
  tone = 'default',
  flush = false,
  before,
  after,
  current = false,
  state,
}: {
  title: ReactNode
  subtitle?: ReactNode
  leading?: ReactNode
  trailing?: ReactNode
  to?: string
  /** A link to another site, opened in a new tab. */
  href?: string
  onClick?: () => void
  compact?: boolean
  /** Defaults to true for link rows. */
  chevron?: boolean
  /** `danger` for a destructive row (Reset progress); `accent` for an action row. */
  tone?: 'default' | 'accent' | 'danger'
  /** A row inside a padded Card (not a RowGroup): text lines up with the card's content and the hover fill bleeds 8px. The parent must be a flex column. */
  flush?: boolean
  /** A control at the start or end of the row, outside its link (a CheckToggle). */
  before?: ReactNode
  after?: ReactNode
  /** This row's item is the one open in the detail pane. */
  current?: boolean
  /** Router state for a link row. */
  state?: unknown
}) {
  const titleColor = tone === 'danger' ? 'text-danger' : tone === 'accent' ? 'text-accent' : 'text-text'
  const interactive = !!(to || href || onClick)
  const split = !!(before || after)
  const pad = flush ? '-mx-2 rounded-inner px-2' : split ? `w-full ${before ? 'pl-1' : 'pl-4'} ${after ? 'pr-1' : 'pr-4'}` : 'w-full px-4'
  const fill = split ? '' : current ? 'bg-surface-2' : interactive ? 'transition-colors hover:bg-surface-2' : ''
  const cls = `flex items-center gap-3 py-2 text-left ${pad} ${compact ? 'min-h-10' : 'min-h-12'} ${fill} ${interactive ? 'focus-visible:-outline-offset-2' : ''} ${split ? 'min-w-0 flex-1' : ''}`
  const body = (
    <>
      {leading && <span className="flex flex-none items-center">{leading}</span>}
      <span className="flex min-w-1/3 flex-1 flex-col">
        <span className={`break-words text-body ${titleColor}`}>{title}</span>
        {subtitle && <span className="text-small text-text-muted">{subtitle}</span>}
      </span>
      {trailing && <span className="row-fit flex items-center gap-2 text-small text-text-muted tabular-nums">{trailing}</span>}
      {href && <IconExternal size={16} className="flex-none text-text-muted" />}
      {(chevron ?? !!to) && <IconChevron size={16} className="flex-none text-text-muted" />}
    </>
  )
  const main = to ? (
    <Link to={to} state={state} aria-current={current ? 'page' : undefined} className={cls}>
      {body}
    </Link>
  ) : href ? (
    <a href={href} target="_blank" rel="noreferrer" className={cls}>
      {body}
    </a>
  ) : onClick ? (
    <button type="button" onClick={onClick} className={cls}>
      {body}
    </button>
  ) : (
    <div className={cls}>{body}</div>
  )
  if (!split) return main
  // The whole row fills on hover; the link and the control beside it stay separate tap targets.
  return (
    <div className={`flex items-center ${before ? 'pl-2' : ''} ${after ? 'pr-2' : ''} ${current ? 'bg-surface-2' : 'transition-colors hover:bg-surface-2'}`}>
      {before}
      {main}
      {after}
    </div>
  )
}
