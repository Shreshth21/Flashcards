import { useEffect } from 'react'
import { useCachedLiveQuery } from '../data/cache'
import { Link } from 'react-router-dom'
import { setDeck } from '../data/deck'
import { clearTab, loadTab } from '../data/tabSession'
import { DECK } from '../content'
import { SD_DECK } from '../content/sd'
import { IconArrow, IconTarget, IconTimer } from '../components/icons'
import { Page } from '../components/ui'
import { ModeChooser } from '../components/ModeChooser'
import { db } from '../data/db'
import { summariseDrill } from '../data/drill'
import { DRILL_DECK, ESTIMATE_DECK } from '../data/practice'
import { summariseEstimates } from '../data/estimates'

/** Practice: activities and games that train a skill rather than recall a card. */
// A finished drill is kept so Back from a linked page lands on its results; coming back through
// Practice means a new drill, so finished ones are cleared here.
function clearFinishedDrills() {
  for (const key of ['drill:patterns:session', 'drill:estimation:session']) {
    const s = loadTab<{ questions: unknown[]; index: number }>(key)
    if (s && s.index >= s.questions.length) clearTab(key)
  }
}

export default function Practice() {
  useEffect(clearFinishedDrills, [])
  const logs = useCachedLiveQuery('practice:drill', () => db.reviews.where('deck').equals(DRILL_DECK).toArray(), [])
  const s = logs ? summariseDrill(logs) : undefined
  const last = s?.sessions.at(-1)
  const elogs = useCachedLiveQuery('practice:estimate', () => db.reviews.where('deck').equals(ESTIMATE_DECK).toArray(), [])
  const e = elogs ? summariseEstimates(elogs) : undefined
  const lastE = e?.sessions.at(-1)
  return (
    <Page>
      <header className="flex flex-col gap-1 pt-1">
        <h1 className="m-0 text-[26px] font-bold tracking-tight md:text-[32px]">Practice</h1>
        <p className="m-0 text-sm text-muted">Drills and extra revision. None of this changes your review schedule.</p>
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
          <Link to="/practice/patterns" onClick={() => setDeck(DECK)} className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
            Start a drill <IconArrow size={18} />
          </Link>
          <Link to="/browse?view=patterns" onClick={() => setDeck(DECK)} className="text-center text-[13px] font-semibold text-accent">
            Study the patterns first
          </Link>
        </section>

        <section className="flex flex-col gap-4 rounded-[20px] border border-line bg-surface p-5">
          <div className="flex items-start gap-3">
            <span className="flex h-11 w-11 flex-none items-center justify-center rounded-xl bg-accent-soft text-[#B7C5FF]">
              <IconTimer size={22} />
            </span>
            <div className="flex min-w-0 flex-col gap-1">
              <h2 className="m-0 text-[17px] font-semibold">Estimation drill</h2>
              <p className="m-0 text-sm leading-relaxed text-ink-2">
                Back-of-the-envelope numbers: peak QPS, storage, bandwidth, servers, plus questions from each System Design chapter you've
                read. Graded on how close you get.
              </p>
            </div>
          </div>
          {e && e.answers > 0 && (
            <div className="grid grid-cols-3 gap-2">
              {[
                [`${Math.round((e.green / e.answers) * 100)}%`, 'within 2×'],
                [String(e.answers), 'numbers'],
                [lastE ? `${lastE.green}/${lastE.total}` : '–', 'last drill'],
              ].map(([v, k]) => (
                <div key={k} className="flex flex-col gap-0.5 rounded-xl border border-line bg-bg p-3">
                  <span className="text-lg font-bold">{v}</span>
                  <span className="text-xs text-muted">{k}</span>
                </div>
              ))}
            </div>
          )}
          <Link to="/practice/estimation" onClick={() => setDeck(SD_DECK)} className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
            Start a drill <IconArrow size={18} />
          </Link>
        </section>

        <ModeChooser />
      </div>
    </Page>
  )
}
