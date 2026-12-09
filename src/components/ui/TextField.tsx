import { useId, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes } from 'react'

const field =
  'h-11 w-full rounded-control border border-border-strong bg-inset px-3 text-body text-text outline-none placeholder:text-text-muted focus:border-accent disabled:opacity-40'

function Wrap({ id, label, hint, error, children }: { id: string; label?: ReactNode; hint?: ReactNode; error?: ReactNode; children: ReactNode }) {
  return (
    <div className="flex flex-col gap-1.5">
      {label && (
        <label htmlFor={id} className="text-small font-semibold text-text-muted">
          {label}
        </label>
      )}
      {children}
      {error ? (
        <p id={`${id}-msg`} className="text-small text-danger">
          {error}
        </p>
      ) : (
        hint && (
          <p id={`${id}-msg`} className="text-small text-text-muted">
            {hint}
          </p>
        )
      )}
    </div>
  )
}

/**
 * A text input with an optional label above and a hint or error below. `mono` only for answers
 * that are code-like or numeric (estimation answers, "RESET"); everything else is Inter.
 */
export function TextField({
  label,
  hint,
  error,
  mono = false,
  leading,
  className = '',
  id,
  ...rest
}: { label?: ReactNode; hint?: ReactNode; error?: ReactNode; mono?: boolean; /** An icon inside the field on the left (search). */ leading?: ReactNode } & InputHTMLAttributes<HTMLInputElement>) {
  const auto = useId()
  const fid = id ?? auto
  const input = (
    <input
      id={fid}
      aria-invalid={error ? true : undefined}
      aria-describedby={error || hint ? `${fid}-msg` : undefined}
      className={`${field} ${mono ? 'font-mono' : ''} ${error ? 'border-danger' : ''} ${leading ? 'pl-10' : ''} ${className}`}
      {...rest}
    />
  )
  return (
    <Wrap id={fid} label={label} hint={hint} error={error}>
      {leading ? (
        <div className="relative">
          <span className="pointer-events-none absolute inset-y-0 left-3 flex items-center text-text-muted">{leading}</span>
          {input}
        </div>
      ) : (
        input
      )}
    </Wrap>
  )
}

/** A native select styled like TextField. */
export function Select({ label, hint, error, className = '', id, children, ...rest }: { label?: ReactNode; hint?: ReactNode; error?: ReactNode } & SelectHTMLAttributes<HTMLSelectElement>) {
  const auto = useId()
  const fid = id ?? auto
  return (
    <Wrap id={fid} label={label} hint={hint} error={error}>
      <select id={fid} className={`${field} ${className}`} {...rest}>
        {children}
      </select>
    </Wrap>
  )
}
