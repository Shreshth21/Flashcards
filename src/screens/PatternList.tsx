import { Link } from 'react-router-dom'
import { ProgressBar } from '../components/ui'
import { patternGroups, patterns, slugsForPattern } from '../content/patterns'
import { useCards } from '../data/hooks'

/** Browse → Patterns: every interview pattern, grouped, with how many of its problems are solved. */
export default function PatternList() {
  const cards = useCards()
  const solved = (s: string) => !!cards?.get(s)?.solved
  return (
    <div className="flex flex-col gap-6">
      <p className="m-0 text-sm leading-relaxed text-muted">
        One page per pattern: when to reach for it, a code skeleton, the usual traps and every problem that uses it.
      </p>
      {patternGroups.map((g) => {
        const inGroup = patterns.filter((p) => p.group === g)
        if (!inGroup.length) return null
        return (
          <section key={g} className="flex flex-col gap-1.5">
            <h2 className="m-0 text-xs font-semibold tracking-[0.06em] text-muted uppercase">{g}</h2>
            <div className="grid grid-cols-[minmax(0,1fr)] border-t border-line md:grid-cols-2 md:gap-x-10">
              {inGroup.map((p) => {
                const { primary, secondary } = slugsForPattern(p.id)
                const done = primary.filter(solved).length
                return (
                  <Link
                    key={p.id}
                    to={`/pattern/${p.id}`}
                    className="flex min-h-12 items-center gap-3 border-b border-line px-0.5 transition-colors hover:bg-surface/60"
                  >
                    <span className="flex min-w-0 flex-1 items-baseline gap-1.5">
                      <span className="min-w-0 truncate text-[15px] leading-snug text-ink">{p.name}</span>
                      {secondary.length > 0 && <span className="flex-none text-xs text-muted">+{secondary.length} related</span>}
                    </span>
                    {/* Fixed widths so every bar is the same length. */}
                    <ProgressBar
                      value={primary.length ? done / primary.length : 0}
                      color={primary.length && done === primary.length ? 'bg-easy' : 'bg-accent'}
                      className="h-1 w-16 flex-none"
                    />
                    <span className="w-[5ch] flex-none text-right font-mono text-xs text-muted">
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
