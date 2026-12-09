import type { ReactNode } from 'react'
import { useNavigate } from 'react-router-dom'
import { IconBack } from '../icons'
import { IconButton } from './Button'
import { usePane } from './pane'

/**
 * Page header in two modes.
 *
 * `tab` (default), for the five tab pages: display title and an optional `aside` (the deck
 * switcher) on the first row, `subtitle` (date, one-line description) BELOW. The title is the
 * first thing in the header, so it sits at the same y on every tab.
 *
 * `detail`, for pages opened from a list (problem, chapter, pattern, drill setup): a back button,
 * then a `title`-size h1 with an optional meta line under it, and an optional small action on the right.
 */
export function PageHeader({
  mode = 'tab',
  title,
  subtitle,
  aside,
  onBack,
  backLabel = 'Back',
}: {
  mode?: 'tab' | 'detail'
  title: ReactNode
  subtitle?: ReactNode
  /** Right side of the title row: DeckSwitcher on tabs, a sm Button on detail pages. */
  aside?: ReactNode
  /** detail mode: what Back does. Defaults to history back. */
  onBack?: () => void
  backLabel?: string
}) {
  const navigate = useNavigate()
  // Beside the Browse list (laptop split) the list is the way back, so there is no back button.
  const inPane = usePane() === 'detail'
  if (mode === 'detail') {
    return (
      <header className="flex items-start gap-3">
        {!inPane && (
          <IconButton label={backLabel} onClick={onBack ?? (() => navigate(-1))}>
            <IconBack size={20} />
          </IconButton>
        )}
        <div className={`flex min-w-1/3 flex-1 flex-col gap-1 ${inPane ? 'pt-1' : 'pt-2'}`}>
          <h1 className="text-title text-text">{title}</h1>
          {subtitle && <p className="text-small text-text-muted">{subtitle}</p>}
        </div>
        {aside && <div className="min-w-0 pt-1">{aside}</div>}
      </header>
    )
  }
  return (
    <header className="flex flex-col gap-1">
      <div className="flex min-h-11 flex-wrap items-center justify-between gap-x-4 gap-y-3">
        <h1 className="text-display text-text">{title}</h1>
        {aside && <div className="row-fit flex items-center gap-3">{aside}</div>}
      </div>
      {subtitle && <p className="text-small text-text-muted">{subtitle}</p>}
    </header>
  )
}
