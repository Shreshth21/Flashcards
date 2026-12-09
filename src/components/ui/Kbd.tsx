import type { ReactNode } from 'react'

/**
 * A keyboard key, for shortcut hints. Hidden on phones (no keyboard); shown from md up.
 * `onAccent` sits inside a primary button; `default` sits in muted hint text.
 * JetBrains Mono is allowed here: it is a key, not a label.
 */
export function Kbd({ children, tone = 'default' }: { children: ReactNode; tone?: 'default' | 'onAccent' | 'onSecondary' }) {
  const look = tone === 'onAccent' ? 'bg-bg/20 px-1.5' : tone === 'onSecondary' ? 'bg-border-strong px-1.5 text-text-muted' : 'border border-border-strong bg-surface-2 px-1 text-text-2'
  return <kbd className={`hidden rounded-inner font-mono text-micro md:inline ${look}`}>{children}</kbd>
}

/**
 * A line of shortcut hints: each key followed by what it does. Hidden on phones.
 * `align` follows the content it sits under.
 */
export function KeyHints({ keys, align = 'center' }: { keys: [ReactNode, string][]; align?: 'center' | 'start' }) {
  return (
    <p className={`hidden flex-wrap items-center gap-x-3 gap-y-1 text-small text-text-muted md:flex ${align === 'center' ? 'justify-center' : ''}`}>
      {keys.map(([k, label]) => (
        <span key={label} className="inline-flex items-center gap-1">
          <Kbd>{k}</Kbd> {label}
        </span>
      ))}
    </p>
  )
}
