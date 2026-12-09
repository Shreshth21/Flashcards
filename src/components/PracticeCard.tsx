import type { ReactNode } from 'react'
import { Card } from './ui'

/**
 * One Practice activity: an icon tile, a title and a short description, then its numbers and
 * actions. Shared by the drill cards and "Revise differently" (ModeChooser).
 */
export function PracticeCard({ icon, title, text, children }: { icon: ReactNode; title: string; text: string; children?: ReactNode }) {
  return (
    <Card className="flex flex-col gap-4">
      <div className="flex items-start gap-3">
        <span className="flex h-11 w-11 flex-none items-center justify-center rounded-control bg-accent-soft text-on-accent-soft">{icon}</span>
        <div className="flex min-w-0 flex-col gap-1">
          <h2 className="text-heading text-text">{title}</h2>
          <p className="text-body text-text-2">{text}</p>
        </div>
      </div>
      {children}
    </Card>
  )
}
