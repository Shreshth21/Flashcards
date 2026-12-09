/*
 * DEPRECATED. The one pre-design-system primitive still in use: the old Card, kept byte-for-byte
 * for the Revise screen (Today, TodaySD, ReviseHero, CatchUp), which is being redesigned
 * separately. Delete this file when Revise moves to Card / Inset from ./index.ts.
 * `npm run lint:design` counts every import of this file as a violation.
 */
import type { ReactNode } from 'react'

/** @deprecated Use Card, Inset or RowGroup. */
export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <section className={`rounded-[18px] border border-line bg-surface p-4 ${className}`}>{children}</section>
}
