import { useEffect } from 'react'
import { useCachedLiveQuery } from '../data/cache'
import { setDeck } from '../data/deck'
import { clearTab, loadTab } from '../data/tabSession'
import { DECK } from '../content'
import { SD_DECK } from '../content/sd'
import { IconArrow, IconTarget, IconTimer } from '../components/icons'
import { ButtonLink, Page, PageHeader, StatLine } from '../components/ui'
import { PracticeCard } from '../components/PracticeCard'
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
      <PageHeader title="Practice" subtitle="Drills and extra revision. None of this changes your review schedule." />

      <div className="grid gap-4 md:grid-cols-2 md:items-start lg:gap-6">
        {/* Laptops: the two drills stacked on the left, Revise differently on the right. */}
        <div className="contents lg:flex lg:flex-col lg:gap-6">
        <PracticeCard
          icon={<IconTarget size={22} />}
          title="Pattern drill"
          text="Read a problem and pick its pattern from four. Ten questions, against the clock if you like. Spotting the pattern fast is half of an interview."
        >
          {s && s.answers > 0 && (
            <StatLine
              align="center"
              items={[
                { value: `${Math.round((s.correct / s.answers) * 100)}%`, label: 'accuracy', accuracy: s.correct / s.answers },
                { value: `${(s.avgMs / 1000).toFixed(1)} s`, label: 'avg' },
                ...(last ? [{ value: `${last.correct}/${last.total}`, label: 'last drill', accuracy: last.correct / last.total }] : []),
              ]}
            />
          )}
          <ButtonLink to="/practice/patterns" onClick={() => setDeck(DECK)} size="lg" block>
            Start a drill <IconArrow size={18} />
          </ButtonLink>
          <ButtonLink to="/browse?view=patterns" onClick={() => setDeck(DECK)} variant="ghost" size="sm" className="self-center">
            Study the patterns first
          </ButtonLink>
        </PracticeCard>

        <PracticeCard
          icon={<IconTimer size={22} />}
          title="Estimation drill"
          text="Back-of-the-envelope numbers: peak QPS, storage, bandwidth, servers, plus questions from each System Design chapter you've read. Graded on how close you get."
        >
          {e && e.answers > 0 && (
            <StatLine
              align="center"
              items={[
                { value: `${Math.round((e.green / e.answers) * 100)}%`, label: 'within 2×', accuracy: e.green / e.answers },
                { value: String(e.answers), label: e.answers === 1 ? 'number' : 'numbers' },
                ...(lastE ? [{ value: `${lastE.green}/${lastE.total}`, label: 'last drill', accuracy: lastE.green / lastE.total }] : []),
              ]}
            />
          )}
          <ButtonLink to="/practice/estimation" onClick={() => setDeck(SD_DECK)} size="lg" block>
            Start a drill <IconArrow size={18} />
          </ButtonLink>
        </PracticeCard>
        </div>

        <ModeChooser />
      </div>
    </Page>
  )
}
