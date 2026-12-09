import { saveSettings } from '../data/actions'
import { useSettings } from '../data/hooks'
import { useBacklog } from '../data/useBacklog'
import { Card } from './ui/legacy'

/** One-time offer on Revise after a big import. */
export function CatchUpOffer() {
  const s = useSettings()
  const backlog = useBacklog()
  if (!s.catchUpOffer || s.catchUp || backlog === 0) return null
  const k = Math.max(s.catchUpNewPerDay, s.newPerDay + 1)
  const days = Math.ceil(backlog / k)
  return (
    <Card className="flex flex-col gap-3 border-accent/40">
      <div className="flex flex-col gap-1">
        <span className="text-[15px] font-semibold">Catch up faster?</span>
        <span className="text-sm leading-relaxed text-ink-2">
          {backlog} imported problems are waiting for their first review. Allow {k} new cards a day (instead of {s.newPerDay}) until
          they've all been seen, about {days} days. It switches itself off when they're done.
        </span>
      </div>
      <div className="grid grid-cols-2 gap-2">
        <button
          type="button"
          onClick={() => saveSettings({ catchUp: true, catchUpNewPerDay: k, catchUpOffer: false })}
          className="h-11 rounded-xl bg-accent text-sm font-bold text-bg transition hover:brightness-110"
        >
          Yes, catch up
        </button>
        <button
          type="button"
          onClick={() => saveSettings({ catchUpOffer: false })}
          className="h-11 rounded-xl border border-line-2 text-sm font-semibold text-ink-2 hover:bg-surface-2"
        >
          No thanks
        </button>
      </div>
    </Card>
  )
}
