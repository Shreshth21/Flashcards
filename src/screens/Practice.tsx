import { useEffect } from 'react'
import { useCachedLiveQuery } from '../data/cache'
import { useDeck } from '../data/deck'
import { clearTab, loadTab } from '../data/tabSession'
import { LLD_DECK } from '../content/lld'
import { SD_DECK } from '../content/sd'
import { TECH_DECK } from '../content/tech'
import { DeckHeader } from '../components/DeckSwitcher'
import { IconArrow, IconCode, IconTarget, IconTimer } from '../components/icons'
import { ButtonLink, Page, StatLine } from '../components/ui'
import { PracticeCard } from '../components/PracticeCard'
import { ModeChooser } from '../components/ModeChooser'
import { db } from '../data/db'
import { summariseDrill } from '../data/drill'
import { DRILL_DECK, ESTIMATE_DECK, LLD_DRILL_DECK } from '../data/practice'
import { summariseEstimates } from '../data/estimates'

// A finished drill is kept so Back from a linked page lands on its results; coming back through
// Practice means a new drill, so finished ones are cleared here.
function clearFinishedDrills() {
  for (const key of ['drill:patterns:session', 'drill:estimation:session', 'drill:lld:session']) {
    const s = loadTab<{ questions: unknown[]; index: number }>(key)
    if (s && s.index >= s.questions.length) clearTab(key)
  }
}

/** Practice: the current deck's drill (a skill rather than recall) and extra revision sessions. */
export default function Practice() {
  useEffect(clearFinishedDrills, [])
  const deck = useDeck()
  const logs = useCachedLiveQuery('practice:drill', () => db.reviews.where('deck').equals(DRILL_DECK).toArray(), [])
  const s = logs ? summariseDrill(logs) : undefined
  const last = s?.sessions.at(-1)
  const elogs = useCachedLiveQuery('practice:estimate', () => db.reviews.where('deck').equals(ESTIMATE_DECK).toArray(), [])
  const e = elogs ? summariseEstimates(elogs) : undefined
  const lastE = e?.sessions.at(-1)
  const llogs = useCachedLiveQuery('practice:lld', () => db.reviews.where('deck').equals(LLD_DRILL_DECK).toArray(), [])
  const l = llogs ? summariseLld(llogs) : undefined

  // Tech has no drill: its Practice tab is the extra revision sessions.
  const drill =
    deck === TECH_DECK ? null : deck === SD_DECK ? (
      <PracticeCard
        icon={<IconTimer size={22} />}
        title="Estimation drill"
        text="Back-of-the-envelope numbers: peak QPS, storage, bandwidth, servers, plus questions from each HLD chapter you've read. Graded on how close you get."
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
        <ButtonLink to="/practice/estimation" size="lg" block>
          Start a drill <IconArrow size={18} />
        </ButtonLink>
      </PracticeCard>
    ) : deck === LLD_DECK ? (
      <PracticeCard
        icon={<IconCode size={22} />}
        title="Patterns and principles drill"
        text="Ten quick questions: pick the pattern a requirement calls for, or the principle a piece of Java breaks. Each has one best answer and a short why."
      >
        {l && l.answers > 0 && (
          <StatLine
            align="center"
            items={[
              { value: `${Math.round((l.correct / l.answers) * 100)}%`, label: 'accuracy', accuracy: l.correct / l.answers },
              ...(l.last ? [{ value: `${l.last.correct}/${l.last.total}`, label: 'last drill', accuracy: l.last.correct / l.last.total }] : []),
            ]}
          />
        )}
        <ButtonLink to="/practice/lld" size="lg" block>
          Start a drill <IconArrow size={18} />
        </ButtonLink>
        <ButtonLink to="/browse?view=patterns" variant="ghost" size="sm" className="self-center">
          Study the patterns first
        </ButtonLink>
      </PracticeCard>
    ) : (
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
        <ButtonLink to="/practice/patterns" size="lg" block>
          Start a drill <IconArrow size={18} />
        </ButtonLink>
        <ButtonLink to="/browse?view=patterns" variant="ghost" size="sm" className="self-center">
          Study the patterns first
        </ButtonLink>
      </PracticeCard>
    )

  return (
    <Page>
      <DeckHeader title="Practice" overline="Drills and extra revision. None of it changes your schedule." />
      <div className="grid gap-4 md:grid-cols-2 md:items-start lg:gap-6">
        {drill}
        <ModeChooser />
      </div>
    </Page>
  )
}

/** LLD drill accuracy overall and for the last drill. */
function summariseLld(logs: { sessionId: string; rating: string; reviewedAt: number }[]) {
  const correct = logs.filter((r) => r.rating === 'good').length
  const bySession = new Map<string, { correct: number; total: number; at: number }>()
  for (const r of logs) {
    const cur = bySession.get(r.sessionId) ?? { correct: 0, total: 0, at: 0 }
    cur.total++
    if (r.rating === 'good') cur.correct++
    cur.at = Math.max(cur.at, r.reviewedAt)
    bySession.set(r.sessionId, cur)
  }
  const last = [...bySession.values()].sort((a, b) => a.at - b.at).at(-1)
  return { answers: logs.length, correct, last }
}
