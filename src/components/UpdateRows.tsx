import { applyUpdate, buildDateLabel, runUpdateCheck, updateLine, useUpdateState, versionLabel } from '../lib/appUpdate'
import { toneText } from '../lib/tone'
import { Button, ListRow } from './ui'

/** Settings → About: the version with its build date, and the check-for-updates row under it. */
export function VersionRows() {
  const s = useUpdateState()
  const line = updateLine(s)
  const subtitle = (
    <span aria-live="polite" className={line?.tone ? toneText[line.tone] : undefined}>
      {line?.text}
    </span>
  )
  const built = buildDateLabel()
  return (
    <>
      <ListRow title="Version" subtitle={built ? `Built ${built}` : undefined} trailing={versionLabel()} />
      {s.status === 'available' ? (
        <ListRow
          title="Update available"
          subtitle={subtitle}
          trailing={
            <Button size="sm" onClick={() => void applyUpdate()}>
              Update now
            </Button>
          }
        />
      ) : (
        <ListRow
          title="Check for updates"
          subtitle={subtitle}
          tone={s.status === 'checking' ? 'default' : 'accent'}
          chevron={false}
          onClick={s.status === 'checking' ? undefined : () => void runUpdateCheck()}
        />
      )}
    </>
  )
}
