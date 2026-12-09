import { IconClose } from '../icons'
import { IconButton } from './Button'
import { ProgressBar } from './Progress'

/**
 * The top of a review or drill session: a close button, the session's progress bar and "3/10".
 * The same in every session (review, System Design review, pattern drill, estimation drill).
 */
export function SessionHeader({ done, total, onClose, closeLabel }: { done: number; total: number; onClose: () => void; closeLabel: string }) {
  return (
    <div className="flex items-center gap-3">
      <IconButton label={closeLabel} onClick={onClose}>
        <IconClose size={20} />
      </IconButton>
      <div className="flex-1">
        <ProgressBar value={total ? done / total : 0} label="Session progress" />
      </div>
      <span className="text-small text-text-muted tabular-nums">
        {Math.min(done + 1, total)}/{total}
      </span>
    </div>
  )
}
