import { useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { DrillPeek, type Peek } from '../components/DrillPeek'
import { clearTab, loadTab, saveTab } from '../data/tabSession'
import { IconArrow } from '../components/icons'
import { Statement } from '../components/problem'
import { Badge, Button, Card, Chip, EmptyState, ListRow, OptionButton, Page, PageHeader, ProgressBar, SectionLabel, Segmented, SessionHeader, StatLine, Kbd, KeyHints } from '../components/ui'
import { categories, preloadProblems, problemBySlug, useProblemContent } from '../content'
import { patternById, patternName } from '../content/patterns'
import { useCards } from '../data/hooks'
import { buildDrill, DRILL_LENGTH, loadDrillSettings, saveDrillSettings, type DrillQuestion, type DrillSettings } from '../data/drill'
import { recordDrillAnswer } from '../data/practice'

interface Answer {
  q: DrillQuestion
  picked: string // pattern id or 'timeout'
  ms: number
  titleShown: boolean
}

const TIMERS = [0, 20, 30, 45]

/** Pattern drill: read a problem, pick its pattern from four, against an optional timer. */
export default function PatternDrill() {
  const [params, setParams] = useSearchParams()
  const navigate = useNavigate()
  const focus = params.get('pattern') ?? undefined
  const cards = useCards()
  const [settings, setSettings] = useState<DrillSettings>(loadDrillSettings)
  // An unfinished drill is kept in this tab's session storage, so leaving (a full page, another tab) and
  // coming back resumes it on the same question.
  const [saved] = useState(loadSession)
  const [questions, setQuestions] = useState<DrillQuestion[] | null>(saved?.questions ?? null)
  const [index, setIndex] = useState(saved?.index ?? 0)
  const [answers, setAnswers] = useState<Answer[]>(saved?.answers ?? [])
  const [sessionId, setSessionId] = useState(() => saved?.sessionId ?? crypto.randomUUID())
  useEffect(() => {
    // Kept through the results screen too, so Back from a pattern page lands on the results.
    if (questions && questions.length) saveSession({ questions, index, answers, sessionId })
    else clearSession()
  }, [questions, index, answers, sessionId])
  const leave = () => {
    clearSession()
    navigate('/practice')
  }

  const solved = new Set([...(cards?.values() ?? [])].filter((c) => c.solved).map((c) => c.slug))
  const update = (patch: Partial<DrillSettings>) => {
    const next = { ...settings, ...patch }
    setSettings(next)
    saveDrillSettings(next)
  }
  const start = () => {
    const qs = buildDrill(settings, solved, Date.now(), focus)
    preloadProblems(qs.map((q) => q.slug))
    setQuestions(qs)
    setIndex(0)
    setAnswers([])
    setSessionId(crypto.randomUUID())
  }

  if (!questions)
    return (
      <Setup
        settings={settings}
        update={update}
        focus={focus}
        clearFocus={() => setParams({}, { replace: true })}
        solvedCount={solved.size}
        onStart={start}
        onClose={leave}
      />
    )

  if (questions.length === 0)
    return (
      <Page width="narrow" className="min-h-dvh justify-center">
        <EmptyState
          title="No problems in this pool"
          action={
            <Button block onClick={() => setQuestions(null)}>
              Back
            </Button>
          }
        >
          Pick a different pool, or mark some problems as solved first.
        </EmptyState>
      </Page>
    )

  if (index >= questions.length) return <DrillEnd answers={answers} onAgain={start} onDone={leave} />

  return (
    <Question
      key={`${sessionId}:${index}`}
      q={questions[index]}
      prior={answers[index]}
      n={index}
      total={questions.length}
      timer={settings.timer}
      onAnswer={(picked, ms, titleShown) => {
        const q = questions[index]
        setAnswers((a) => [...a, { q, picked, ms, titleShown }])
        void recordDrillAnswer({ slug: q.slug, answer: picked, expected: q.correct, durationMs: ms, sessionId, titleShown })
      }}
      onNext={() => setIndex((i) => i + 1)}
      onClose={leave}
    />
  )
}

function Setup({
  settings,
  update,
  focus,
  clearFocus,
  solvedCount,
  onStart,
  onClose,
}: {
  settings: DrillSettings
  update: (p: Partial<DrillSettings>) => void
  focus?: string
  clearFocus: () => void
  solvedCount: number
  onStart: () => void
  onClose: () => void
}) {
  return (
    <Page width="narrow" className="min-h-dvh gap-6">
      <PageHeader mode="detail" title="Pattern drill" onBack={onClose} />
      <p className="text-body text-text-2">
        You'll see {DRILL_LENGTH} problem statements without their titles. Pick the pattern you'd reach for. You get the answer and the key
        insight straight after each one.
      </p>
      {focus && patternById.has(focus) && (
        <Card className="flex flex-wrap items-center gap-2">
          <span className="text-body text-text-2">Focus:</span>
          <Badge tone="accent">{patternName(focus)}</Badge>
          <span className="text-small text-text-muted">mixed with look-alike patterns</span>
          <Button variant="ghost" size="sm" onClick={clearFocus} className="-my-2 -mr-3 ml-auto">
            Remove
          </Button>
        </Card>
      )}
      <div className="flex flex-col gap-2">
        <SectionLabel as="p">Problems from</SectionLabel>
        <Segmented
          label="Problems from"
          value={settings.pool}
          onChange={(pool) => update({ pool })}
          options={[
            { value: 'all', label: 'All 150' },
            { value: 'solved', label: `Solved ${solvedCount}` },
            { value: 'category', label: 'A category' },
          ]}
        />
        {settings.pool === 'category' && (
          <div className="flex flex-wrap gap-2 pt-1">
            {categories.map((c) => (
              <Chip key={c.id} selected={settings.category === c.id} onClick={() => update({ category: c.id })}>
                {c.name}
              </Chip>
            ))}
          </div>
        )}
      </div>
      <div className="flex flex-col gap-2">
        <SectionLabel as="p">Time per question</SectionLabel>
        <Segmented
          label="Time per question"
          value={String(settings.timer)}
          onChange={(v) => update({ timer: Number(v) })}
          options={TIMERS.map((t) => ({ value: String(t), label: t ? `${t}s` : 'Off' }))}
        />
      </div>
      <Button size="lg" block onClick={onStart}>
        Start <IconArrow size={18} />
      </Button>
    </Page>
  )
}

function Question({
  q,
  n,
  total,
  timer,
  onAnswer,
  onNext,
  onClose,
  prior,
}: {
  q: DrillQuestion
  n: number
  total: number
  timer: number
  onAnswer: (picked: string, ms: number, titleShown: boolean) => void
  onNext: () => void
  onClose: () => void
  prior?: Answer
}) {
  const content = useProblemContent(q.slug)
  const [peek, setPeek] = useState<Peek>(null)
  const problem = problemBySlug.get(q.slug)!
  const [picked, setPicked] = useState<string | null>(prior?.picked ?? null)
  const [left, setLeft] = useState(timer)
  const [titleShown, setTitleShown] = useState(prior?.titleShown ?? false)
  const shownAt = useRef<number | null>(null)

  // The clock starts once the statement is on screen.
  useEffect(() => {
    if (content && shownAt.current === null) shownAt.current = Date.now()
  }, [content])

  const answer = (id: string) => {
    if (picked || shownAt.current === null) return
    const ms = Date.now() - shownAt.current
    setPicked(id)
    onAnswer(id, ms, titleShown)
  }
  const answerRef = useRef(answer)
  useEffect(() => {
    answerRef.current = answer
  })

  useEffect(() => {
    if (!timer || picked || !content) return
    const id = setInterval(() => {
      if (shownAt.current === null) return
      const remaining = Math.max(0, timer - (Date.now() - shownAt.current) / 1000)
      setLeft(remaining)
      if (remaining <= 0) answerRef.current('timeout')
    }, 100)
    return () => clearInterval(id)
  }, [timer, picked, content])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey || peek) return
      if (!picked && ['1', '2', '3', '4'].includes(e.key)) {
        e.preventDefault()
        answerRef.current(q.options[Number(e.key) - 1])
      } else if (!picked && (e.key === 't' || e.key === 'T')) {
        e.preventDefault()
        setTitleShown(true)
      } else if (picked && (e.key === ' ' || e.key === 'Enter')) {
        e.preventDefault()
        onNext()
      } else if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [picked, q, onNext, onClose, peek])

  useEffect(() => {
    window.scrollTo({ top: 0 })
  }, [])

  const right = picked === q.correct
  return (
    <Page className="min-h-dvh">
      <DrillPeek peek={peek} onClose={() => setPeek(null)} />
      <SessionHeader done={n} total={total} onClose={onClose} closeLabel="End drill" />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2 lg:items-start lg:gap-6">
        <Card as="article" className="flex min-w-0 flex-col gap-4">
          <div className="flex min-h-5 items-center justify-between gap-2">
            <SectionLabel as="p">Which pattern?</SectionLabel>
            {picked ? (
              <Button variant="ghost" size="sm" wrap onClick={() => setPeek({ kind: 'problem', slug: q.slug })} className="-my-2 -mr-3">
                {problem.title}
              </Button>
            ) : titleShown ? (
              <span className="text-right text-small font-semibold text-text-2">{problem.title}</span>
            ) : (
              <Button variant="ghost" muted size="sm" onClick={() => setTitleShown(true)} className="-my-2 -mr-3">
                Show title
                <kbd className="hidden rounded-inner bg-inset px-1 font-mono text-micro md:inline">T</kbd>
              </Button>
            )}
          </div>
          {content ? <Statement c={content} /> : <p className="text-body text-text-muted">Loading…</p>}
        </Card>

        <div className="flex min-w-0 flex-col gap-3 lg:sticky lg:top-8">
          {timer > 0 && !picked && (
            <div className="flex items-center gap-3">
              <div className="flex-1">
                <ProgressBar value={left / timer} tone={left < 6 ? 'danger' : left < 12 ? 'warning' : 'accent'} label="Time left" />
              </div>
              <span className="w-10 text-right text-small text-text-muted tabular-nums">{Math.ceil(left)}s</span>
            </div>
          )}
          <div className="flex flex-col gap-2">
            {q.options.map((id, i) => (
              <OptionButton
                key={id}
                index={i + 1}
                state={picked && id === q.correct ? 'right' : picked && id === picked && !right ? 'wrong' : picked ? 'dim' : 'idle'}
                disabled={!!picked || !content}
                onClick={() => answer(id)}
              >
                {patternName(id)}
              </OptionButton>
            ))}
          </div>

          {picked && content && (
            <Card className="flex flex-col gap-3">
              <span className={`text-heading ${right ? 'text-success' : 'text-danger'}`}>
                {right ? 'Correct' : picked === 'timeout' ? `Time's up: it's ${patternName(q.correct)}` : `Not quite: it's ${patternName(q.correct)}`}
              </span>
              <p className="text-body text-text-2">{content.pattern.insight}</p>
              {q.secondary && <p className="text-small text-text-muted">Also uses: {patternName(q.secondary)}</p>}
              {titleShown && <p className="text-small text-text-muted">Title shown: this answer isn't counted in your recognition accuracy.</p>}
              <Button variant="ghost" size="sm" wrap onClick={() => setPeek({ kind: 'pattern', id: q.correct })} className="-ml-3 self-start">
                {patternName(q.correct)}: when to use it and traps
              </Button>
            </Card>
          )}

          {picked && (
            <Button size="lg" block onClick={onNext}>
              {n + 1 < total ? 'Next' : 'See results'} <IconArrow size={18} />
              <Kbd tone="onAccent">Space</Kbd>
            </Button>
          )}
          {!picked && (
            <KeyHints
              keys={[
                ['1–4', 'pick an answer'],
                ['T', 'show the title'],
              ]}
            />
          )}
        </div>
      </div>
    </Page>
  )
}

function DrillEnd({ answers, onAgain, onDone }: { answers: Answer[]; onAgain: () => void; onDone: () => void }) {
  const [peek, setPeek] = useState<Peek>(null)
  const correct = answers.filter((a) => a.picked === a.q.correct).length
  const avg = answers.length ? answers.reduce((s, a) => s + a.ms, 0) / answers.length / 1000 : 0
  const misses = answers.filter((a) => a.picked !== a.q.correct)
  const hinted = answers.filter((a) => a.titleShown)
  const blind = answers.filter((a) => !a.titleShown)
  const blindCorrect = blind.filter((a) => a.picked === a.q.correct).length
  return (
    <Page width="narrow" className="min-h-dvh justify-center">
      <DrillPeek peek={peek} onClose={() => setPeek(null)} />
      <Card className="flex flex-col gap-5">
        <h1 className="text-title text-text">Drill done</h1>
        <StatLine
          items={[
            { value: `${correct}/${answers.length}`, label: 'correct', accuracy: answers.length ? correct / answers.length : undefined },
            { value: `${avg.toFixed(1)} s`, label: 'avg' },
            ...(misses.length > 0 ? [{ value: misses.length, label: 'missed', tone: 'danger' as const }] : []),
          ]}
        />
        {hinted.length > 0 && (
          <p className="text-small text-text-muted">
            {hinted.length} answered with the title shown. Without the title: {blindCorrect}/{blind.length} correct. Only those count towards your
            accuracy on Stats.
          </p>
        )}
        {misses.length > 0 && (
          <div className="flex flex-col">
            <SectionLabel as="p">Missed</SectionLabel>
            {misses.map((a) => (
              <ListRow
                key={a.q.slug}
                flush
                wrap
                chevron={false}
                onClick={() => setPeek({ kind: 'pattern', id: a.q.correct })}
                title={problemBySlug.get(a.q.slug)?.title}
                subtitle={
                  <>
                    {a.picked === 'timeout' ? 'Ran out of time' : `You picked ${patternName(a.picked)}`} · it's{' '}
                    <span className="text-success">{patternName(a.q.correct)}</span>
                    {a.titleShown && ' · title shown'}
                  </>
                }
              />
            ))}
          </div>
        )}
        <div className="flex flex-col gap-2">
          <Button variant="secondary" block onClick={onAgain}>
            Another {DRILL_LENGTH}
          </Button>
          <Button size="lg" block onClick={onDone}>
            Done
          </Button>
        </div>
      </Card>
    </Page>
  )
}

const SESSION_KEY = 'drill:patterns:session'
interface SavedDrill {
  questions: DrillQuestion[]
  index: number
  answers: Answer[]
  sessionId: string
}
function loadSession(): SavedDrill | null {
  return loadTab<SavedDrill>(SESSION_KEY)
}
function saveSession(s: SavedDrill) {
  saveTab(SESSION_KEY, s)
}
function clearSession() {
  clearTab(SESSION_KEY)
}
