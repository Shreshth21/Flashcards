import { Link } from 'react-router-dom'
import { IconChevron } from '../components/icons'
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
          <section key={g} className="flex flex-col gap-2">
            <h2 className="m-0 text-xs font-semibold tracking-[0.06em] text-muted uppercase">{g}</h2>
            <div className="grid gap-2 md:grid-cols-2 xl:grid-cols-3">
              {inGroup.map((p) => {
                const { primary, secondary } = slugsForPattern(p.id)
                const done = primary.filter(solved).length
                return (
                  <Link
                    key={p.id}
                    to={`/pattern/${p.id}`}
                    className="flex min-h-[72px] items-center gap-3 rounded-2xl border border-line bg-surface px-4 py-3 transition-colors hover:border-line-2"
                  >
                    <span className="flex min-w-0 flex-1 flex-col gap-1.5">
                      <span className="text-[15px] leading-snug font-semibold text-ink">
                        {p.name}
                        {secondary.length > 0 && <span className="ml-1.5 text-xs font-normal text-muted">+{secondary.length} related</span>}
                      </span>
                      <span className="flex items-center gap-2.5">
                        <ProgressBar value={primary.length ? done / primary.length : 0} color={primary.length && done === primary.length ? 'bg-easy' : 'bg-accent'} className="h-1.5 flex-1" />
                        {/* Fixed width so every bar is the same length. */}
                        <span className="w-[5ch] flex-none text-right font-mono text-xs text-muted">
                          {done}/{primary.length}
                        </span>
                      </span>
                    </span>
                    <IconChevron size={18} className="flex-none text-muted" />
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
