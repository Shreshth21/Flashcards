import type { ReactNode } from 'react'
import { Card } from './Card'

/**
 * Nothing here yet, or a session just finished: a heading that says what is going on, one line
 * of direction, and at most one action (plus an optional quiet second one). `center` for end
 * screens that stand alone; start-aligned inside a page.
 */
export function EmptyState({ title, children, action, secondary, icon, center = false }: { title: ReactNode; children?: ReactNode; action?: ReactNode; secondary?: ReactNode; icon?: ReactNode; center?: boolean }) {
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
