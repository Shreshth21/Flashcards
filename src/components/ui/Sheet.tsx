import { useEffect, useLayoutEffect, useState, type ReactNode } from 'react'
import { lockScroll, unlockScroll } from '../../lib/scroll'

/**
 * The only modal primitive. Phone: a bottom sheet with a handle. md+: a centred dialog.
 * Locks page scroll (ref-counted, so sheets can stack: DrillPeek over a drill, ConfirmSheet over
 * Settings). Escape and a tap on the scrim close it.
 * TODO(design step 9): radius 24 -> rounded-card, title -> text-title. Kept as-is so screens don't change yet.
 */
export function Sheet({ open, onClose, title, children }: { open: boolean; onClose: () => void; title: string; children: ReactNode }) {
  // Freeze the page behind the sheet (iOS-safe); layout effect so it is released before the next page scrolls.
  useLayoutEffect(() => {
    if (!open) return
    lockScroll()
    return unlockScroll
  }, [open])
  useEffect(() => {
    if (!open) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])
  if (!open) return null
  return (
    <div className="fixed inset-0 z-sheet flex items-end justify-center bg-scrim md:items-center md:p-6" onClick={onClose}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className="pb-safe max-h-[88dvh] w-full max-w-phone overflow-y-auto overscroll-contain rounded-t-3xl border-t border-border bg-surface px-5 pt-5 md:rounded-3xl md:border md:pb-5"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mx-auto mb-4 h-1 w-10 rounded-full bg-border-strong md:hidden" />
        <h2 className="mb-4 text-lg font-semibold">{title}</h2>
        {children}
      </div>
    </div>
  )
}

/**
 * A yes/no sheet: the body, then Cancel and the action as two equal buttons side by side.
 * `tone="danger"` makes the action solid red. The action can be held off with `disabled`
 * (e.g. until a word is typed); it is also disabled while `onConfirm` runs.
 */
export function ConfirmSheet({
  open,
  onClose,
  title,
  children,
  confirmLabel,
  onConfirm,
  tone = 'accent',
  disabled = false,
}: {
  open: boolean
  onClose: () => void
  title: string
  children?: ReactNode
  confirmLabel: string
  onConfirm: () => void | Promise<void>
  tone?: 'accent' | 'danger'
  disabled?: boolean
}) {
  const [busy, setBusy] = useState(false)
  const action =
    tone === 'danger'
      ? 'bg-danger-solid text-on-danger-solid enabled:hover:brightness-95 disabled:bg-danger-solid/35 disabled:text-on-danger-solid/60'
      : 'bg-accent text-on-accent enabled:hover:brightness-110 disabled:opacity-40'
  return (
    <Sheet open={open} onClose={onClose} title={title}>
      {children && <div className="flex flex-col gap-3 text-sm leading-relaxed text-text-2">{children}</div>}
      <div className={`grid grid-cols-2 gap-2.5 ${children ? 'mt-5' : ''}`}>
        <button
          type="button"
          onClick={onClose}
          className="h-12 rounded-control border border-border-strong bg-surface-2 text-[15px] font-semibold text-text hover:bg-border-strong"
        >
          Cancel
        </button>
        <button
          type="button"
          disabled={disabled || busy}
          onClick={async () => {
            setBusy(true)
            try {
              await onConfirm()
            } finally {
              setBusy(false)
            }
          }}
          className={`h-12 rounded-control text-[15px] font-semibold transition-colors disabled:cursor-not-allowed ${action}`}
        >
          {confirmLabel}
        </button>
      </div>
    </Sheet>
  )
}
