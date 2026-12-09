import { IconCheck } from '../icons'

/**
 * The one "done" marker: solved (DSA) or read (System Design). 20px circle.
 * Done: success tint with a tick. Not done: an empty ring. Pass `label` when it stands alone
 * (e.g. "Solved"); inside a row whose text already says it, leave it out.
 */
export function CheckMark({ done, label }: { done: boolean; label?: string }) {
  return (
    <span
      role={label ? 'img' : undefined}
      aria-label={label}
      aria-hidden={label ? undefined : true}
      className={`inline-flex h-5 w-5 flex-none items-center justify-center rounded-full ${done ? 'bg-success-soft text-success' : 'border-2 border-border-strong'}`}
    >
      {done && <IconCheck size={13} strokeWidth={3} />}
    </span>
  )
}
