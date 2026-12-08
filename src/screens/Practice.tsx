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
            <DrillStats
              items={[
                [`${Math.round((s.correct / s.answers) * 100)}%`, 'accuracy', rateColor(s.correct / s.answers)],
                [`${(s.avgMs / 1000).toFixed(1)} s`, 'avg'],
                ...(last ? [[`${last.correct}/${last.total}`, 'last drill', rateColor(last.correct / last.total)] as Stat] : []),
              ]}
            />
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
            <DrillStats
              items={[
                [`${Math.round((e.green / e.answers) * 100)}%`, 'within 2×', rateColor(e.green / e.answers)],
                [String(e.answers), e.answers === 1 ? 'number' : 'numbers'],
                ...(lastE ? [[`${lastE.green}/${lastE.total}`, 'last drill', rateColor(lastE.green / lastE.total)] as Stat] : []),
              ]}
            />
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

/** [value, label, value colour]: values without a colour use the accent. */
type Stat = [string, string, string?]

/** Green from 80%, amber from 50%, red below: the same thresholds as Stats' drill bars. */
const rateColor = (r: number) => (r >= 0.8 ? 'text-easy' : r >= 0.5 ? 'text-medium' : 'text-hard')

/** One quiet, centred line of drill numbers under a Practice card's description. Wraps centred, never truncates. */
function DrillStats({ items }: { items: Stat[] }) {
  return (
    <p className="m-0 flex flex-wrap items-baseline justify-center gap-x-2 gap-y-0.5 text-center text-[13px] text-muted">
      {items.map(([v, k, cls], i) => (
        <span key={k} className="flex items-baseline gap-2 whitespace-nowrap">
          {i > 0 && (
            <span aria-hidden="true" className="text-muted/50">
              ·
            </span>
          )}
          <span>
            <span className={`font-semibold tabular-nums ${cls ?? 'text-accent'}`}>{v}</span> {k}
          </span>
        </span>
      ))}
    </p>
  )
}
