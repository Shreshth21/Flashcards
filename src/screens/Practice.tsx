import { useLiveQuery } from 'dexie-react-hooks'
import { Link } from 'react-router-dom'
import { IconArrow, IconTarget, IconTimer } from '../components/icons'
import { Page } from '../components/ui'
import { db } from '../data/db'
import { summariseDrill } from '../data/drill'
import { DRILL_DECK } from '../data/practice'

/** Practice: activities and games that train a skill rather than recall a card. */
export default function Practice() {
  const logs = useLiveQuery(() => db.reviews.where('deck').equals(DRILL_DECK).toArray(), [])
  const s = logs ? summariseDrill(logs) : undefined
  const last = s?.sessions.at(-1)
  return (
    <Page>
      <header className="flex flex-col gap-1 pt-1">
        <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">Practice</h1>
        <p className="m-0 text-sm text-muted">Short drills for the skills interviews test. None of this changes your review schedule.</p>
      </header>

      <div className="grid gap-4 md:grid-cols-2 md:items-start">
        <section className="flex flex-col gap-4 rounded-[20px] border border-line bg-surface p-5">
          <div className="flex items-start gap-3">
            <span className="flex h-11 w-11 flex-none items-center justify-center rounded-xl bg-accent-soft text-[#B7C5FF]">
              <IconTarget size={22} />
            </span>
            <div className="flex min-w-0 flex-col gap-1">
              <h2 className="m-0 text-[17px] font-semibold">Pattern drill</h2>
              <p className="m-0 text-sm leading-relaxed text-ink-2">
                Read a problem and pick its pattern from four. Ten questions, against the clock if you like. Spotting the pattern fast is
                half of an interview.
              </p>
            </div>
          </div>
          {s && s.answers > 0 && (
            <div className="grid grid-cols-3 gap-2">
              {[
                [`${Math.round((s.correct / s.answers) * 100)}%`, 'accuracy'],
                [`${(s.avgMs / 1000).toFixed(1)}s`, 'avg answer'],
                [last ? `${last.correct}/${last.total}` : '–', 'last drill'],
              ].map(([v, k]) => (
                <div key={k} className="flex flex-col gap-0.5 rounded-xl border border-line bg-bg p-3">
                  <span className="text-lg font-bold">{v}</span>
                  <span className="text-xs text-muted">{k}</span>
                </div>
              ))}
            </div>
          )}
          <Link to="/practice/patterns" className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
            Start a drill <IconArrow size={18} />
          </Link>
          <Link to="/browse?view=patterns" className="text-center text-[13px] font-semibold text-accent">
            Study the patterns first
          </Link>
        </section>

        <section aria-disabled="true" className="flex flex-col gap-3 rounded-[20px] border border-dashed border-line-2 p-5 opacity-70">
          <div className="flex items-start gap-3">
            <span className="flex h-11 w-11 flex-none items-center justify-center rounded-xl bg-surface-2 text-muted">
              <IconTimer size={22} />
            </span>
            <div className="flex min-w-0 flex-col gap-1">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="m-0 text-[17px] font-semibold">Estimation drill</h2>
                <span className="rounded-full bg-surface-2 px-2.5 py-0.5 text-xs text-muted">Coming next</span>
              </div>
              <p className="m-0 text-sm leading-relaxed text-ink-2">
                Back-of-the-envelope numbers: peak QPS, storage, bandwidth, plus questions from each System Design chapter. Graded on how
                close you get.
              </p>
            </div>
          </div>
        </section>
      </div>
    </Page>
  )
}
