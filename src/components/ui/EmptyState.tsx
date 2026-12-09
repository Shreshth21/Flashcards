import type { ReactNode } from 'react'
import { Card } from './Card'

/**
 * Nothing here yet, or a session just finished: a heading that says what is going on, one line
 * of direction, and at most one action (plus an optional quiet second one). `center` for end
 * screens that stand alone; start-aligned inside a page. `slot` marks an empty area waiting to be
 * filled (the right pane of Browse on laptops): a dashed outline that takes the free height, its
 * content centred, the same look as the Revise stack's empty slot.
 */
export function EmptyState({
  title,
  children,
  action,
  secondary,
  icon,
  center = false,
  slot = false,
}: {
  title: ReactNode
  children?: ReactNode
  action?: ReactNode
  secondary?: ReactNode
  icon?: ReactNode
  center?: boolean
  slot?: boolean
}) {
  if (slot)
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-3 rounded-card border border-dashed border-border-strong px-6 py-10 text-center">
        {icon && <div className="text-text-muted">{icon}</div>}
        <h2 className="text-heading text-text">{title}</h2>
        {children && <p className="max-w-sm text-body text-text-2">{children}</p>}
        {(action || secondary) && (
          <div className="mt-2 flex flex-col items-center gap-2">
            {action}
            {secondary}
          </div>
        )}
      </div>
    )
  return (
    <Card className={`flex flex-col gap-3 ${center ? 'items-center text-center' : ''}`}>
      {icon && <div className="text-text-muted">{icon}</div>}
      <h2 className="text-heading text-text">{title}</h2>
      {children && <div className="text-body text-text-2">{children}</div>}
      {(action || secondary) && (
        <div className={`mt-1 flex flex-col gap-2 ${center ? 'w-full' : ''}`}>
          {action}
          {secondary}
        </div>
      )}
    </Card>
  )
}
