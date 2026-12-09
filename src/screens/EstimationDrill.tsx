import { useEffect, useMemo, useRef, useState } from 'react'
import { clearTab, loadTab, saveTab } from '../data/tabSession'
import { useNavigate } from 'react-router-dom'
import { IconArrow, IconClose } from '../components/icons'
import { Page } from '../components/ui'
import { ProgressBar } from '../components/ui/legacy'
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

const GRADE_STYLE: Record<Grade, { text: string; box: string; label: string }> = {
  green: { text: 'text-easy', box: 'border-easy/60 bg-[#143326]', label: 'Correct' },
  amber: { text: 'text-medium', box: 'border-medium/60 bg-[#33290F]', label: 'Close' },
  red: { text: 'text-hard', box: 'border-hard/60 bg-[#3A1A1C]', label: 'Off' },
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
    <Page width="medium" className="min-h-dvh gap-5 md:max-w-xl">
      <div className="flex items-center gap-3">
        <button type="button" onClick={onClose} aria-label="Close" className="flex h-11 w-11 items-center justify-center rounded-full bg-surface text-ink-2">
          <IconClose size={20} />
        </button>
        <h1 className="m-0 text-xl font-bold">Estimation drill</h1>
      </div>
      <p className="m-0 text-sm leading-relaxed text-ink-2">
        {SESSION_LENGTH} questions. Each one fixes the assumptions; you work out the numbers. Answers are graded on how far off you are:
      </p>
      <div className="flex flex-col gap-1.5 text-sm">
        <span>
          <span className="font-semibold text-easy">Within 2×</span> <span className="text-ink-2">correct: it leads to the same design.</span>
        </span>
        <span>
          <span className="font-semibold text-medium">Within 10×</span> <span className="text-ink-2">close: you'd size something wrong.</span>
        </span>
        <span>
          <span className="font-semibold text-hard">Further</span> <span className="text-ink-2">a real slip, usually a unit or seconds-per-day mix-up.</span>
        </span>
      </div>
      <p className="m-0 text-sm leading-relaxed text-ink-2">Rough maths is the point: ÷ 86,400 ≈ ÷ 10⁵ is fine. Paper helps.</p>
      <div className="flex flex-col gap-2 rounded-[18px] border border-line bg-surface p-4">
        <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">
          Question types · {avail.length} of {TYPES.length} unlocked
        </span>
        <div className="flex flex-wrap gap-1.5">
          {general.map((t) => (
            <span key={t.id} className="rounded-full bg-surface-2 px-2.5 py-1 text-xs text-ink-2">
              {t.title}
            </span>
          ))}
          {chapterTypes.map((t) => {
            const open = read.has(t.chapter!)
            return (
              <span
                key={t.id}
                title={open ? undefined : `Unlocks when you mark “${chapterBySlug.get(t.chapter!)?.title}” read`}
                className={`rounded-full px-2.5 py-1 text-xs ${open ? 'bg-accent-soft text-[#B7C5FF]' : 'border border-dashed border-line-2 text-muted'}`}
              >
                {t.title}
              </span>
            )
          })}
        </div>
        {/* Legend: what each chip style means. */}
        <p className="m-0 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs leading-relaxed text-muted">
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-4 rounded-full bg-surface-2" aria-hidden /> Always on
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-4 rounded-full bg-accent-soft" aria-hidden /> Unlocked by a chapter you've read
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-4 rounded-full border border-dashed border-line-2" aria-hidden /> Unlocks with its chapter
          </span>
        </p>
      </div>
      <button type="button" onClick={onStart} className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
        Start <IconArrow size={18} />
      </button>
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
    <div className={`flex flex-col gap-2.5 rounded-[18px] border p-4 ${style ? style.box : 'border-line bg-surface'}`}>
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
        <label htmlFor={`ask-${ask.key}`} className="text-[15px] font-semibold text-ink">
          {ask.label}
        </label>
        {style && <span className={`text-sm font-bold ${style.text}`}>{style.label}</span>}
      </div>
      {!result ? (
        <>
          <div className="flex items-stretch gap-2">
            <input
              id={`ask-${ask.key}`}
              inputMode="decimal"
              autoComplete="off"
              autoFocus={autoFocus}
              placeholder="Your estimate"
              value={value}
              onChange={(e) => onValue(e.target.value)}
              aria-invalid={invalid}
              className={`h-12 min-w-0 flex-1 rounded-xl border bg-bg px-3 font-mono text-[17px] text-ink placeholder:font-sans placeholder:text-[15px] placeholder:text-muted focus:border-accent focus:outline-none ${invalid ? 'border-hard' : 'border-line-2'}`}
            />
            {units.length > 1 && units.some((u) => u.label) && (
              <select
                aria-label={`${ask.label}: unit`}
                value={unit}
                onChange={(e) => onUnit(Number(e.target.value))}
                className="h-12 rounded-xl border border-line-2 bg-bg px-2 font-mono text-[15px] text-ink focus:border-accent focus:outline-none"
              >
                {units.map((u, i) => (
                  <option key={u.label || 'plain'} value={i}>
                    {u.label || (ask.kind === 'count' ? 'count' : '–')}
                  </option>
                ))}
              </select>
            )}
          </div>
          {invalid && <span className="text-xs text-hard">Enter a number (e.g. 1.5 or 1,500).</span>}
        </>
      ) : (
        <div className="flex flex-col gap-1 text-sm">
          <span className="text-ink-2">
            You: <span className="font-mono text-ink">{fmtValue(result.value, ask.kind)}</span>
            {ask.kind !== 'exact' && result.result.ratio > 0 && result.result.grade !== 'green' && (
              <span className="text-muted">
                {' '}
                ({result.result.ratio >= 1 ? `${fmtRatio(result.result.ratio)}× too high` : `${fmtRatio(1 / result.result.ratio)}× too low`})
              </span>
            )}
          </span>
          <span className="text-ink-2">
            Worked answer: <span className="font-mono font-semibold text-ink">{fmtValue(ask.answer, ask.kind)}</span>
          </span>
          {result.result.hint && <span className="text-[13px] leading-snug text-medium">{result.result.hint}</span>}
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
    <Page className="min-h-dvh gap-3.5 md:max-w-5xl">
      <div className="flex items-center gap-3">
        <button type="button" onClick={onClose} aria-label="End drill" className="flex h-11 w-11 items-center justify-center rounded-full bg-surface text-ink-2">
          <IconClose size={20} />
        </button>
        <ProgressBar value={n / total} className="h-1.5 flex-1" />
        <span className="font-mono text-[13px] text-muted">
          {n + 1}/{total}
        </span>
      </div>

      <div className="grid grid-cols-[minmax(0,1fr)] gap-3.5 lg:grid-cols-2 lg:items-start lg:gap-6 [&>*]:min-w-0">
        <article className="flex flex-col gap-4 rounded-[22px] border border-line bg-surface p-5 lg:p-6">
          <div className="flex flex-col gap-1">
            <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">{chapter ? `Ch. ${chapter.number} · ${chapter.title}` : 'General'}</span>
            <h1 className="m-0 text-[19px] leading-snug font-bold">{q.title}</h1>
          </div>
          <dl className="m-0 flex flex-col divide-y divide-line">
            {q.facts.map((f) => (
              <div key={f.label} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-0.5 py-2.5">
                <dt className="text-sm text-ink-2">{f.label}</dt>
                <dd className="m-0 font-mono text-[14px] font-semibold text-ink">{f.value}</dd>
              </div>
            ))}
          </dl>
          {results && (
            <section className="flex flex-col gap-2 rounded-xl border border-line bg-bg p-4">
              <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Worked solution</span>
              <ol className="m-0 flex list-decimal flex-col gap-1.5 pl-5 text-sm leading-relaxed text-ink-2 marker:text-muted">
                {q.steps.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ol>
            </section>
          )}
        </article>

        <div className="flex flex-col gap-3 lg:sticky lg:top-8">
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
            <button type="button" onClick={check} className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
              Check
              <kbd className="ml-1 hidden rounded-md bg-bg/20 px-1.5 py-0.5 font-mono text-xs md:inline">Enter</kbd>
            </button>
          ) : (
            <button type="button" onClick={onNext} className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
              {n + 1 < total ? 'Next' : 'See results'} <IconArrow size={18} />
              <kbd className="ml-1 hidden rounded-md bg-bg/20 px-1.5 py-0.5 font-mono text-xs md:inline">Enter</kbd>
            </button>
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
    <Page width="medium" className="min-h-dvh justify-center md:max-w-lg">
      <div className="flex flex-col gap-5 rounded-[22px] border border-line bg-surface p-6">
        <h1 className="m-0 text-2xl font-bold">Drill done</h1>
        <p className="m-0 -mt-2 text-sm text-muted">
          {(['green', 'amber', 'red'] as Grade[]).map((g, i) => (
            <span key={g}>
              {i > 0 && ' · '}
              <span className={`font-semibold ${GRADE_STYLE[g].text}`}>{count(g)}</span> {g === 'green' ? 'within 2×' : g === 'amber' ? 'within 10×' : 'further off'}
            </span>
          ))}
        </p>
        <div className="flex flex-col gap-2">
          {answered.map((a, i) => (
            <div key={i} className="flex flex-col gap-1 border-t border-line pt-2 first:border-t-0 first:pt-0">
              <span className="text-sm font-semibold text-ink">{a.q.title}</span>
              {a.results.map((r) => (
                <span key={r.ask.key} className="flex flex-wrap items-baseline gap-x-2 text-xs leading-snug">
                  <span className={`font-semibold ${GRADE_STYLE[r.result.grade].text}`}>●</span>
                  <span className="text-ink-2">{r.ask.label}:</span>
                  <span className="font-mono text-muted">
                    {fmtValue(r.value, r.ask.kind)} vs {fmtValue(r.ask.answer, r.ask.kind)}
                  </span>
                </span>
              ))}
            </div>
          ))}
        </div>
        <div className="flex flex-col gap-2">
          <button type="button" onClick={onAgain} className="h-12 rounded-xl border border-line-2 text-sm font-semibold text-accent">
            Another {SESSION_LENGTH}
          </button>
          <button type="button" onClick={onDone} className="h-[52px] rounded-[14px] bg-accent font-bold text-bg">
            Done
          </button>
        </div>
      </div>
    </Page>
  )
}
