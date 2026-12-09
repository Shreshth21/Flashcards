import { useEffect, useMemo, useRef, useState } from 'react'
import { clearTab, loadTab, saveTab } from '../data/tabSession'
import { useNavigate } from 'react-router-dom'
import { IconArrow } from '../components/icons'
import { Badge, Button, Card, Inset, Page, PageHeader, SectionLabel, Select, SessionHeader, StatLine, TextField } from '../components/ui'
import { chapterBySlug, SD_DECK } from '../content/sd'
import { availableTypes, buildSession, fmtValue, grade, parseNumber, SESSION_LENGTH, TYPES, UNITS, type Ask, type Grade, type Question, type Result } from '../estimation/engine'
import { useCards } from '../data/hooks'
import { recordEstimate } from '../data/practice'

// Focus the first answer box only with a mouse; on touch it would pop the keyboard before you've read the question.
const FINE_POINTER = typeof window !== 'undefined' && window.matchMedia?.('(pointer: fine)').matches

interface Answered {
  q: Question
  results: { ask: Ask; value: number; result: Result }[]
}

const GRADE_STYLE: Record<Grade, { text: string; fill: string; box: string; label: string; tone: 'success' | 'warning' | 'danger' }> = {
  green: { text: 'text-success', fill: 'bg-success', box: 'border-success/60 bg-success-soft', label: 'Correct', tone: 'success' },
  amber: { text: 'text-warning', fill: 'bg-warning', box: 'border-warning/60 bg-warning-soft', label: 'Close', tone: 'warning' },
  red: { text: 'text-danger', fill: 'bg-danger', box: 'border-danger/60 bg-danger-soft', label: 'Off', tone: 'danger' },
}

const SESSION_KEY = 'drill:estimation:session'
interface SavedEstimates {
  questions: Question[]
  index: number
  answered: Answered[]
  sessionId: string
}

/** Back-of-the-envelope drill: fixed assumptions, you work out the numbers, graded on how close you get. */
export default function EstimationDrill() {
  const navigate = useNavigate()
  const sdCards = useCards(SD_DECK)
  const read = useMemo(() => new Set([...(sdCards?.values() ?? [])].filter((c) => c.solved && chapterBySlug.has(c.slug)).map((c) => c.slug)), [sdCards])
  // An unfinished session resumes on the same question after leaving the screen.
  const [saved] = useState(() => loadTab<SavedEstimates>(SESSION_KEY))
  const [questions, setQuestions] = useState<Question[] | null>(saved?.questions ?? null)
  const [index, setIndex] = useState(saved?.index ?? 0)
  const [answered, setAnswered] = useState<Answered[]>(saved?.answered ?? [])
  const [sessionId, setSessionId] = useState(() => saved?.sessionId ?? crypto.randomUUID())
  useEffect(() => {
    if (questions && questions.length) saveTab(SESSION_KEY, { questions, index, answered, sessionId })
    else clearTab(SESSION_KEY)
  }, [questions, index, answered, sessionId])
  const leave = () => {
    clearTab(SESSION_KEY)
    navigate('/practice')
  }

  const start = () => {
    setQuestions(buildSession(read, Date.now()))
    setIndex(0)
    setAnswered([])
    setSessionId(crypto.randomUUID())
  }

  if (!questions) return <Setup read={read} onStart={start} onClose={leave} />
  if (index >= questions.length) return <End answered={answered} onAgain={start} onDone={leave} />
  return (
    <QuestionView
      key={`${sessionId}:${index}`}
      q={questions[index]}
      prior={answered[index]}
      n={index}
      total={questions.length}
      onChecked={(results, ms) => {
        const q = questions[index]
        setAnswered((a) => [...a, { q, results }])
        for (const r of results) {
          void recordEstimate({ type: q.type, ask: r.ask.key, grade: r.result.grade, value: r.value, expected: r.ask.answer, durationMs: ms, sessionId })
        }
      }}
      onNext={() => setIndex((i) => i + 1)}
      onClose={leave}
    />
  )
}

function Setup({ read, onStart, onClose }: { read: Set<string>; onStart: () => void; onClose: () => void }) {
  const avail = availableTypes(read)
  const general = TYPES.filter((t) => !t.chapter)
  const chapterTypes = TYPES.filter((t) => t.chapter)
  return (
    <Page width="narrow" className="min-h-dvh gap-6">
      <PageHeader mode="detail" title="Estimation drill" onBack={onClose} />
      <p className="text-body text-text-2">
        {SESSION_LENGTH} questions. Each one fixes the assumptions; you work out the numbers. Answers are graded on how far off you are:
      </p>
      <div className="flex flex-col gap-1 text-body">
        <span>
          <span className="font-semibold text-success">Within 2×</span> <span className="text-text-2">correct: it leads to the same design.</span>
        </span>
        <span>
          <span className="font-semibold text-warning">Within 10×</span> <span className="text-text-2">close: you'd size something wrong.</span>
        </span>
        <span>
          <span className="font-semibold text-danger">Further</span> <span className="text-text-2">a real slip, usually a unit or seconds-per-day mix-up.</span>
        </span>
      </div>
      <p className="text-body text-text-2">Rough maths is the point: ÷ 86,400 ≈ ÷ 10⁵ is fine. Paper helps.</p>
      <Card className="flex flex-col gap-3">
        <SectionLabel as="p">
          Question types · {avail.length} of {TYPES.length} unlocked
        </SectionLabel>
        <div className="flex flex-wrap gap-2">
          {general.map((t) => (
            <Badge key={t.id}>{t.title}</Badge>
          ))}
          {chapterTypes.map((t) => {
            const open = read.has(t.chapter!)
            return (
              <span key={t.id} title={open ? undefined : `Unlocks when you mark “${chapterBySlug.get(t.chapter!)?.title}” read`}>
                <Badge tone="accent" dashed={!open}>
                  {t.title}
                </Badge>
              </span>
            )
          })}
        </div>
        {/* Legend: what each badge style means. */}
        <p className="flex flex-wrap items-center gap-x-3 gap-y-1 text-small text-text-muted">
          <span className="inline-flex items-center gap-2">
            <span className="h-2.5 w-4 rounded-inner bg-surface-2" aria-hidden /> Always on
          </span>
          <span className="inline-flex items-center gap-2">
            <span className="h-2.5 w-4 rounded-inner bg-accent-soft" aria-hidden /> Unlocked by a chapter you've read
          </span>
          <span className="inline-flex items-center gap-2">
            <span className="h-2.5 w-4 rounded-inner border border-dashed border-border-strong" aria-hidden /> Unlocks with its chapter
          </span>
        </p>
      </Card>
      <Button size="lg" block onClick={onStart}>
        Start <IconArrow size={18} />
      </Button>
    </Page>
  )
}

function AskInput({
  ask,
  value,
  unit,
  onValue,
  onUnit,
  result,
  invalid,
  autoFocus,
}: {
  ask: Ask
  value: string
  unit: number
  onValue: (v: string) => void
  onUnit: (u: number) => void
  result?: { value: number; result: Result }
  invalid: boolean
  autoFocus?: boolean
}) {
  const units = UNITS[ask.kind]
  const style = result ? GRADE_STYLE[result.result.grade] : undefined
  return (
    <div className={`flex flex-col gap-3 rounded-card border p-4 ${style ? style.box : 'border-border bg-surface'}`}>
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
        <label htmlFor={`ask-${ask.key}`} className="text-body font-semibold text-text">
          {ask.label}
        </label>
        {style && <span className={`text-body font-bold ${style.text}`}>{style.label}</span>}
      </div>
      {!result ? (
        <div className="flex items-start gap-2">
          <div className="min-w-0 flex-1">
            <TextField
              id={`ask-${ask.key}`}
              mono
              inputMode="decimal"
              autoComplete="off"
              autoFocus={autoFocus}
              placeholder="Your estimate"
              value={value}
              onChange={(e) => onValue(e.target.value)}
              error={invalid ? 'Enter a number (e.g. 1.5 or 1,500).' : undefined}
              className="placeholder:font-sans"
            />
          </div>
          {units.length > 1 && units.some((u) => u.label) && (
            <div className="flex-none">
              <Select aria-label={`${ask.label}: unit`} value={unit} onChange={(e) => onUnit(Number(e.target.value))}>
                {units.map((u, i) => (
                  <option key={u.label || 'plain'} value={i}>
                    {u.label || (ask.kind === 'count' ? 'count' : '–')}
                  </option>
                ))}
              </Select>
            </div>
          )}
        </div>
      ) : (
        <div className="flex flex-col gap-1 text-body">
          <span className="text-text-2">
            You: <span className="font-mono text-text">{fmtValue(result.value, ask.kind)}</span>
            {ask.kind !== 'exact' && result.result.ratio > 0 && result.result.grade !== 'green' && (
              <span className="text-text-muted">
                {' '}
                ({result.result.ratio >= 1 ? `${fmtRatio(result.result.ratio)}× too high` : `${fmtRatio(1 / result.result.ratio)}× too low`})
              </span>
            )}
          </span>
          <span className="text-text-2">
            Worked answer: <span className="font-mono font-semibold text-text">{fmtValue(ask.answer, ask.kind)}</span>
          </span>
          {result.result.hint && <span className="text-small text-warning">{result.result.hint}</span>}
        </div>
      )}
    </div>
  )
}

function fmtRatio(r: number) {
  return r >= 10 ? Math.round(r).toLocaleString('en-US') : r.toFixed(1)
}

/** Starting unit for each kind. Fixed, so the picker never hints at the size of the answer. */
const DEFAULT_UNIT: Record<Ask['kind'], number> = { rate: 1, bytes: 2, bandwidth: 1, count: 0, exact: 0 }
const defaultUnit = (ask: Ask) => DEFAULT_UNIT[ask.kind]

function QuestionView({
  q,
  n,
  total,
  onChecked,
  onNext,
  onClose,
  prior,
}: {
  prior?: Answered
  q: Question
  n: number
  total: number
  onChecked: (results: { ask: Ask; value: number; result: Result }[], ms: number) => void
  onNext: () => void
  onClose: () => void
}) {
  // Coming back to a question already checked shows it as it was, rather than asking again.
  const [values, setValues] = useState<string[]>(() =>
    q.asks.map((ask, i) => (prior ? String(Number((prior.results[i].value / UNITS[ask.kind][defaultUnit(ask)].factor).toPrecision(6))) : '')),
  )
  const [units, setUnits] = useState<number[]>(() => q.asks.map(defaultUnit))
  const [tried, setTried] = useState(!!prior)
  const [results, setResults] = useState<{ ask: Ask; value: number; result: Result }[] | null>(prior?.results ?? null)
  const shownAt = useRef(Date.now())
  const chapter = q.chapter ? chapterBySlug.get(q.chapter) : undefined

  const parsed = values.map(parseNumber)
  const check = () => {
    setTried(true)
    if (parsed.some((v) => !Number.isFinite(v))) return
    const out = q.asks.map((ask, i) => {
      const value = parsed[i] * UNITS[ask.kind][units[i]].factor
      return { ask, value, result: grade(ask, value) }
    })
    setResults(out)
    onChecked(out, Date.now() - shownAt.current)
  }
  const checkRef = useRef(check)
  useEffect(() => {
    checkRef.current = check
  })

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
      else if (e.key === 'Enter') {
        e.preventDefault()
        if (results) onNext()
        else checkRef.current()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [results, onNext, onClose])

  useEffect(() => {
    window.scrollTo({ top: 0 })
  }, [])

  return (
    <Page className="min-h-dvh">
      <SessionHeader done={n} total={total} onClose={onClose} closeLabel="End drill" />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2 lg:items-start lg:gap-6">
        <Card as="article" className="flex min-w-0 flex-col gap-4">
          <div className="flex flex-col gap-1">
            <SectionLabel as="p">{chapter ? `Ch. ${chapter.number} · ${chapter.title}` : 'General'}</SectionLabel>
            <h1 className="text-title text-text">{q.title}</h1>
          </div>
          <dl className="flex flex-col divide-y divide-border">
            {q.facts.map((f) => (
              <div key={f.label} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 py-2">
                <dt className="text-body text-text-2">{f.label}</dt>
                <dd className="text-body font-semibold text-text tabular-nums">{f.value}</dd>
              </div>
            ))}
          </dl>
          {results && (
            <Inset className="flex flex-col gap-2">
              <SectionLabel as="p">Worked solution</SectionLabel>
              <ol className="flex list-decimal flex-col gap-1 pl-5 text-body text-text-2 marker:text-text-muted">
                {q.steps.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ol>
            </Inset>
          )}
        </Card>

        <div className="flex min-w-0 flex-col gap-3 lg:sticky lg:top-8">
          {q.asks.map((ask, i) => (
            <AskInput
              key={ask.key}
              ask={ask}
              value={values[i]}
              unit={units[i]}
              onValue={(v) => setValues((vs) => vs.map((x, k) => (k === i ? v : x)))}
              onUnit={(u) => setUnits((us) => us.map((x, k) => (k === i ? u : x)))}
              result={results?.[i]}
              invalid={tried && !results && !Number.isFinite(parsed[i])}
              autoFocus={i === 0 && FINE_POINTER}
            />
          ))}
          {!results ? (
            <Button size="lg" block onClick={check}>
              Check
              <kbd className="hidden rounded-inner bg-bg/20 px-1.5 font-mono text-micro md:inline">Enter</kbd>
            </Button>
          ) : (
            <Button size="lg" block onClick={onNext}>
              {n + 1 < total ? 'Next' : 'See results'} <IconArrow size={18} />
              <kbd className="hidden rounded-inner bg-bg/20 px-1.5 font-mono text-micro md:inline">Enter</kbd>
            </Button>
          )}
        </div>
      </div>
    </Page>
  )
}

function End({ answered, onAgain, onDone }: { answered: Answered[]; onAgain: () => void; onDone: () => void }) {
  const all = answered.flatMap((a) => a.results)
  const count = (g: Grade) => all.filter((r) => r.result.grade === g).length
  return (
    <Page width="narrow" className="min-h-dvh justify-center">
      <Card className="flex flex-col gap-5">
        <h1 className="text-title text-text">Drill done</h1>
        <StatLine
          items={(['green', 'amber', 'red'] as Grade[]).map((g) => ({
            value: count(g),
            label: g === 'green' ? 'within 2×' : g === 'amber' ? 'within 10×' : 'further off',
            tone: GRADE_STYLE[g].tone,
          }))}
        />
        <div className="flex flex-col divide-y divide-border">
          {answered.map((a, i) => (
            <div key={i} className="flex flex-col gap-1 py-2 first:pt-0">
              <span className="text-body font-semibold text-text">{a.q.title}</span>
              {a.results.map((r) => (
                <span key={r.ask.key} className="flex flex-wrap items-center gap-x-2 text-small">
                  <span className={`h-2 w-2 flex-none rounded-full ${GRADE_STYLE[r.result.grade].fill}`} aria-label={GRADE_STYLE[r.result.grade].label} role="img" />
                  <span className="text-text-2">{r.ask.label}:</span>
                  <span className="font-mono text-text-muted">
                    {fmtValue(r.value, r.ask.kind)} vs {fmtValue(r.ask.answer, r.ask.kind)}
                  </span>
                </span>
              ))}
            </div>
          ))}
        </div>
        <div className="flex flex-col gap-2">
          <Button variant="secondary" block onClick={onAgain}>
            Another {SESSION_LENGTH}
          </Button>
          <Button size="lg" block onClick={onDone}>
            Done
          </Button>
        </div>
      </Card>
    </Page>
  )
}
