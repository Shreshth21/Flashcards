import { Link, useLocation } from 'react-router-dom'
import { BROWSE_STATE } from '../components/browseList'
import { ProgressBar } from '../components/ui'
import { patternGroups, patterns, slugsForPattern } from '../content/patterns'
import { useCards } from '../data/hooks'

/** Browse → Patterns: every interview pattern, grouped, with how many of its problems are solved. */
export default function PatternList() {
  const cards = useCards()
  const { pathname } = useLocation()
  const solved = (s: string) => !!cards?.get(s)?.solved
  return (
    <div className="flex flex-col">
      <p className="text-body text-text-muted">
        One page per pattern: when to reach for it, a code skeleton, the usual traps and every problem that uses it.
      </p>
      {patternGroups.map((g, i) => {
        const inGroup = patterns.filter((p) => p.group === g)
        if (!inGroup.length) return null
        const groupDone = inGroup.reduce((n, p) => n + slugsForPattern(p.id).primary.filter(solved).length, 0)
        const groupTotal = inGroup.reduce((n, p) => n + slugsForPattern(p.id).primary.length, 0)
        return (
          // Groups are headings, not rows: more air above, heading text in the normal colour.
          <section key={g} className={`flex flex-col ${i === 0 ? 'mt-5' : 'mt-8'}`}>
            <div className="flex items-baseline justify-between gap-3 pb-2">
              <h2 className="text-heading text-text">{g}</h2>
              <span className="flex-none text-small text-text-muted tabular-nums">
                {inGroup.length} {inGroup.length === 1 ? 'pattern' : 'patterns'} · {groupDone}/{groupTotal}
              </span>
            </div>
            <div className="grid grid-cols-1 border-t border-border @xl:grid-cols-2 @xl:gap-x-10">
              {inGroup.map((p) => {
                const { primary, secondary } = slugsForPattern(p.id)
                const done = primary.filter(solved).length
                const open = pathname === `/pattern/${p.id}`
                return (
                  <Link
                    key={p.id}
                    to={`/pattern/${p.id}`}
                    state={BROWSE_STATE}
                    aria-current={open ? 'page' : undefined}
                    className={`flex min-h-12 items-center gap-3 border-b border-border transition-colors focus-visible:-outline-offset-2 ${open ? 'bg-surface-2' : 'hover:bg-surface/60'}`}
                  >
                    <span className="flex min-w-0 flex-1 items-baseline gap-1.5">
                      <span className="min-w-0 break-words text-body text-text">{p.name}</span>
                      {secondary.length > 0 && <span className="flex-none text-small text-text-muted">+{secondary.length} related</span>}
                    </span>
                    {/* Fixed widths so every bar is the same length. */}
                    <span className="w-16 flex-none">
                      <ProgressBar size="sm" value={primary.length ? done / primary.length : 0} tone={primary.length && done === primary.length ? 'success' : 'accent'} label={`${p.name}: solved`} />
                    </span>
                    <span className="w-10 flex-none text-right text-small text-text-muted tabular-nums">
                      {done}/{primary.length}
                    </span>
                  </Link>
                )
              })}
            </div>
          </section>
        )
      })}
    </div>
  )
}
