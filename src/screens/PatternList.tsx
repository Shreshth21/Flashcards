import { useLocation } from 'react-router-dom'
import { BROWSE_STATE } from '../components/browseList'
import { GroupHeader, ListRow, RowCard } from '../components/ui'
import { patternGroups, patterns, slugsForPattern } from '../content/patterns'
import { useCards } from '../data/hooks'

/**
 * Browse → Patterns: every interview pattern, grouped like the Problems tab (a heading with the
 * group's solved count and bar, then a card of rows). Two groups side by side when the pane is wide.
 */
export default function PatternList() {
  const cards = useCards()
  const { pathname } = useLocation()
  const solved = (s: string) => !!cards?.get(s)?.solved
  return (
    <div className="grid grid-cols-1 items-start gap-x-6 gap-y-5 @xl:grid-cols-2">
      {patternGroups.map((g) => {
        const inGroup = patterns.filter((p) => p.group === g)
        if (!inGroup.length) return null
        const groupDone = inGroup.reduce((n, p) => n + slugsForPattern(p.id).primary.filter(solved).length, 0)
        const groupTotal = inGroup.reduce((n, p) => n + slugsForPattern(p.id).primary.length, 0)
        return (
          <section key={g} className="flex flex-col gap-2">
            <GroupHeader title={g} meta={`${groupDone}/${groupTotal}`} progress={groupTotal ? groupDone / groupTotal : 0} progressLabel={`${g}: solved`} />
            <RowCard>
              {inGroup.map((p) => {
                const { primary, secondary } = slugsForPattern(p.id)
                const done = primary.filter(solved).length
                return (
                  <ListRow
                    key={p.id}
                    to={`/pattern/${p.id}`}
                    state={BROWSE_STATE}
                    current={pathname === `/pattern/${p.id}`}
                    title={
                      <>
                        {p.name}
                        {secondary.length > 0 && <span className="text-small text-text-muted"> +{secondary.length} related</span>}
                      </>
                    }
                    trailing={`${done}/${primary.length}`}
                  />
                )
              })}
            </RowCard>
          </section>
        )
      })}
    </div>
  )
}
