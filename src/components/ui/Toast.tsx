import type { ReactNode } from 'react'

/**
 * A floating message at the top of the screen (e.g. "A new version is available"). Above sheets
 * (z-toast), the only element besides sheets that uses the overlay shadow. Actions are sm Buttons.
 */
export function Toast({ children, actions }: { children: ReactNode; actions?: ReactNode }) {
  return (
    <div role="status" className="fixed inset-x-3 top-3 z-toast mx-auto flex max-w-phone items-center gap-3 rounded-card border border-border-strong bg-surface-2 px-4 py-3 shadow-overlay">
      <span className="flex-1 text-body text-text">{children}</span>
      {actions && <div className="flex flex-none items-center gap-1">{actions}</div>}
    </div>
  )
}
