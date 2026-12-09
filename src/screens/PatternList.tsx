import { Link } from 'react-router-dom'
import { ProgressBar } from '../components/ui/legacy'
import { patternGroups, patterns, slugsForPattern } from '../content/patterns'
import { useCards } from '../data/hooks'

/** Browse → Patterns: every interview pattern, grouped, with how many of its problems are solved. */
export default function PatternList() {
  const cards = useCards()
  const solved = (s: string) => !!cards?.get(s)?.solved
  return (
    <div className="flex flex-col">
      <p className="m-0 text-sm leading-relaxed text-muted">
        One page per pattern: when to reach for it, a code skeleton, the usual traps and every problem that uses it.
      </p>
      {patternGroups.map((g, i) => {
        const inGroup = patterns.filter((p) => p.group === g)
        if (!inGroup.length) return null
        const groupDone = inGroup.reduce((n, p) => n + slugsForPattern(p.id).primary.filter(solved).length, 0)
        const groupTotal = inGroup.reduce((n, p) => n + slugsForPattern(p.id).primary.length, 0)
        return (
          // Groups are headings, not rows: more air above, larger bold text in the normal colour.
          <section key={g} className={`flex flex-col ${i === 0 ? 'mt-5' : 'mt-8'}`}>
            <div className="flex items-baseline justify-between gap-3 pb-2">
              <h2 className="m-0 text-[17px] font-bold tracking-tight text-ink">{g}</h2>
              <span className="flex-none text-xs text-muted tabular-nums">
                {inGroup.length} {inGroup.length === 1 ? 'pattern' : 'patterns'} · {groupDone}/{groupTotal}
              </span>
            </div>
            <div className="grid grid-cols-[minmax(0,1fr)] border-t border-line-2 md:grid-cols-2 md:gap-x-10">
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
