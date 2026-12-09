import { saveSettings } from '../data/actions'
import { useSettings } from '../data/hooks'
import { useBacklog } from '../data/useBacklog'
import { Button, Card, CardHeader } from './ui'

/** One-time offer on Revise after a big import. */
export function CatchUpOffer() {
  const s = useSettings()
  const backlog = useBacklog()
  if (!s.catchUpOffer || s.catchUp || backlog === 0) return null
  const k = Math.max(s.catchUpNewPerDay, s.newPerDay + 1)
  const days = Math.ceil(backlog / k)
  return (
    <Card className="flex flex-col gap-3">
      <CardHeader title="Catch up faster?" />
      <p className="text-body text-text-2">
        {backlog} imported problems are waiting for their first review. Allow {k} new cards a day (instead of {s.newPerDay}) until
        they've all been seen, about {days} days. It switches itself off when they're done.
      </p>
      <div className="grid grid-cols-2 gap-2">
        <Button block onClick={() => saveSettings({ catchUp: true, catchUpNewPerDay: k, catchUpOffer: false })}>
          Yes, catch up
        </Button>
        <Button block variant="secondary" onClick={() => saveSettings({ catchUpOffer: false })}>
          No thanks
        </Button>
      </div>
    </Card>
  )
}
