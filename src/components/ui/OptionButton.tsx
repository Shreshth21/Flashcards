import type { ReactNode } from 'react'
import { IconCheck } from '../icons'

export type OptionState = 'idle' | 'right' | 'wrong' | 'dim'

/**
 * One answer in a multiple-choice question (the pattern drill). Before answering: a bordered row
 * with its key number on laptops. After: the right answer turns green with a tick, a wrong pick red,
 * the rest fade.
 */
export function OptionButton({ index, state = 'idle', disabled, onClick, children }: { index?: number; state?: OptionState; disabled?: boolean; onClick: () => void; children: ReactNode }) {
  const look = {
    idle: 'border-border-strong text-text hover:border-text-muted hover:bg-surface',
    right: 'border-success bg-success-soft text-on-success-soft',
    wrong: 'border-danger bg-danger-soft text-on-danger-soft',
    dim: 'border-border text-text-muted',
  }[state]
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      data-option
      className={`flex min-h-14 w-full items-center gap-3 rounded-control border px-4 py-3 text-left text-body font-semibold transition-colors ${look}`}
    >
      {index !== undefined && <span className="hidden w-5 flex-none text-small font-normal text-text-muted tabular-nums md:inline">{index}</span>}
      <span className="min-w-0 flex-1">{children}</span>
      {state === 'right' && <IconCheck size={18} />}
    </button>
  )
}
