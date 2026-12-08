import { useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { DrillPeek, type Peek } from '../components/DrillPeek'
import { clearTab, loadTab, saveTab } from '../data/tabSession'
import { IconArrow, IconCheck, IconClose } from '../components/icons'
import { Statement } from '../components/problem'
import { Chip, Page, ProgressBar, Segmented } from '../components/ui'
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
      <Page width="medium" className="min-h-dvh justify-center md:max-w-lg">
        <div className="flex flex-col gap-4 rounded-[22px] border border-line bg-surface p-6">
          <h1 className="m-0 text-xl font-bold">No problems in this pool</h1>
          <p className="m-0 text-sm text-ink-2">Pick a different pool, or mark some problems as solved first.</p>
          <button type="button" onClick={() => setQuestions(null)} className="h-12 rounded-xl bg-accent font-bold text-bg">
            Back
          </button>
        </div>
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
    <Page width="medium" className="min-h-dvh gap-5 md:max-w-xl">
      <div className="flex items-center gap-3">
        <button type="button" onClick={onClose} aria-label="Close" className="flex h-11 w-11 items-center justify-center rounded-full bg-surface text-ink-2">
          <IconClose size={20} />
        </button>
        <h1 className="m-0 text-xl font-bold">Pattern drill</h1>
      </div>
      <p className="m-0 text-sm leading-relaxed text-ink-2">
        You'll see {DRILL_LENGTH} problem statements without their titles. Pick the pattern you'd reach for. You get the answer and the key
        insight straight after each one.
      </p>
      {focus && patternById.has(focus) && (
        <div className="flex flex-wrap items-center gap-2 rounded-xl border border-line bg-surface px-3 py-2.5">
          <span className="text-sm text-ink-2">Focus:</span>
          <span className="rounded-full bg-accent-soft px-2.5 py-0.5 text-sm font-semibold text-[#B7C5FF]">{patternName(focus)}</span>
          <span className="text-xs text-muted">mixed with look-alike patterns</span>
          <button type="button" onClick={clearFocus} className="ml-auto text-xs font-semibold text-accent">
            Remove
          </button>
        </div>
      )}
      <div className="flex flex-col gap-2">
        <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Problems from</span>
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
          <div className="flex flex-wrap gap-1.5 pt-1">
            {categories.map((c) => (
              <Chip key={c.id} active={settings.category === c.id} onClick={() => update({ category: c.id })}>
                {c.name}
              </Chip>
            ))}
          </div>
        )}
      </div>
      <div className="flex flex-col gap-2">
        <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Time per question</span>
        <Segmented
          label="Time per question"
          value={String(settings.timer)}
          onChange={(v) => update({ timer: Number(v) })}
          options={TIMERS.map((t) => ({ value: String(t), label: t ? `${t}s` : 'Off' }))}
        />
      </div>
      <button type="button" onClick={onStart} className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110">
        Start <IconArrow size={18} />
      </button>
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
    <Page className="min-h-dvh gap-3.5 md:max-w-6xl">
      <DrillPeek peek={peek} onClose={() => setPeek(null)} />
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
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Which pattern?</span>
            {picked ? (
              <button type="button" onClick={() => setPeek({ kind: 'problem', slug: q.slug })} className="text-right text-xs font-semibold text-accent">
                {problem.title}
              </button>
            ) : titleShown ? (
              <span className="text-right text-xs font-semibold text-ink-2">{problem.title}</span>
            ) : (
              <button
                type="button"
                onClick={() => setTitleShown(true)}
                className="-my-2 flex min-h-10 items-center gap-1.5 rounded-lg px-2 text-xs font-semibold text-muted hover:bg-surface-2 hover:text-ink-2"
              >
                Show title
                <kbd className="hidden rounded bg-bg px-1 font-mono text-[10px] md:inline">T</kbd>
              </button>
            )}
          </div>
          {content ? <Statement c={content} /> : <p className="text-sm text-muted">Loading…</p>}
        </article>

        <div className="flex flex-col gap-3 lg:sticky lg:top-8">
          {timer > 0 && !picked && (
            <div className="flex items-center gap-3">
              <ProgressBar value={left / timer} color={left < 6 ? 'bg-hard' : left < 12 ? 'bg-medium' : 'bg-accent'} className="h-1.5 flex-1" />
              <span className="w-10 text-right font-mono text-[13px] text-muted">{Math.ceil(left)}s</span>
            </div>
          )}
          <div className="flex flex-col gap-2">
            {q.options.map((id, i) => {
              const isRight = picked && id === q.correct
              const isWrongPick = picked && id === picked && !right
              const cls = isRight
                ? 'border-easy bg-[#143326] text-[#9FE6C6]'
                : isWrongPick
                  ? 'border-hard bg-[#3A1A1C] text-[#FFB3B5]'
                  : picked
                    ? 'border-line text-muted'
                    : 'border-line-2 text-ink hover:border-muted hover:bg-surface'
              return (
                <button
                  key={id}
                  type="button"
                  disabled={!!picked || !content}
                  onClick={() => answer(id)}
                  className={`flex min-h-[56px] items-center gap-3 rounded-2xl border px-4 py-3 text-left text-[15px] font-semibold transition-colors ${cls}`}
                >
                  <span className="hidden w-5 flex-none font-mono text-xs text-muted md:inline">{i + 1}</span>
                  <span className="min-w-0 flex-1 leading-snug">{patternName(id)}</span>
                  {isRight && <IconCheck size={18} />}
                </button>
              )
            })}
          </div>

          {picked && content && (
            <section className="flex flex-col gap-2.5 rounded-[18px] border border-line bg-surface p-4">
              <span className={`text-[15px] font-bold ${right ? 'text-easy' : 'text-hard'}`}>
                {right ? 'Correct' : picked === 'timeout' ? `Time's up: it's ${patternName(q.correct)}` : `Not quite: it's ${patternName(q.correct)}`}
              </span>
              <p className="m-0 text-sm leading-relaxed text-ink-2">{content.pattern.insight}</p>
              {q.secondary && <p className="m-0 text-xs text-muted">Also uses: {patternName(q.secondary)}</p>}
              {titleShown && <p className="m-0 text-xs text-muted">Title shown: this answer isn't counted in your recognition accuracy.</p>}
              <button type="button" onClick={() => setPeek({ kind: 'pattern', id: q.correct })} className="text-left text-[13px] font-semibold text-accent">
                {patternName(q.correct)}: when to use it and traps
              </button>
            </section>
          )}

          {picked && (
            <button
              type="button"
              onClick={onNext}
              className="flex h-[52px] items-center justify-center gap-2 rounded-[14px] bg-accent text-base font-bold text-bg transition hover:brightness-110"
            >
              {n + 1 < total ? 'Next' : 'See results'} <IconArrow size={18} />
              <kbd className="ml-1 hidden rounded-md bg-bg/20 px-1.5 py-0.5 font-mono text-xs md:inline">Space</kbd>
            </button>
          )}
          {!picked && <p className="m-0 hidden text-center text-xs text-muted md:block">Keys 1–4 pick an answer · T shows the title.</p>}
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
    <Page width="medium" className="min-h-dvh justify-center md:max-w-lg">
      <DrillPeek peek={peek} onClose={() => setPeek(null)} />
      <div className="flex flex-col gap-5 rounded-[22px] border border-line bg-surface p-6">
        <h1 className="m-0 text-2xl font-bold">Drill done</h1>
        <div className="grid grid-cols-3 gap-2">
          {[
            [`${correct}/${answers.length}`, 'correct', 'text-easy'],
            [`${avg.toFixed(1)}s`, 'avg answer', 'text-ink'],
            [String(misses.length), 'missed', 'text-hard'],
          ].map(([v, k, cls]) => (
            <div key={k} className="flex flex-col gap-0.5 rounded-xl border border-line bg-bg p-3">
              <span className={`text-2xl font-bold ${cls}`}>{v}</span>
              <span className="text-xs text-muted">{k}</span>
            </div>
          ))}
        </div>
        {hinted.length > 0 && (
          <p className="m-0 text-xs leading-relaxed text-muted">
            {hinted.length} answered with the title shown. Without the title: {blindCorrect}/{blind.length} correct. Only those count towards your
            accuracy on Stats.
          </p>
        )}
        {misses.length > 0 && (
          <div className="flex flex-col gap-1">
            <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">Missed</span>
            {misses.map((a) => (
              <button type="button" key={a.q.slug} onClick={() => setPeek({ kind: 'pattern', id: a.q.correct })} className="-mx-2 flex flex-col gap-0.5 rounded-lg px-2 py-2 text-left hover:bg-surface-2">
                <span className="text-sm text-ink">{problemBySlug.get(a.q.slug)?.title}</span>
                <span className="text-xs leading-snug text-muted">
                  {a.picked === 'timeout' ? 'Ran out of time' : `You picked ${patternName(a.picked)}`} · it's{' '}
                  <span className="text-easy">{patternName(a.q.correct)}</span>
                  {a.titleShown && ' · title shown'}
                </span>
              </button>
            ))}
          </div>
        )}
        <div className="flex flex-col gap-2">
          <button type="button" onClick={onAgain} className="h-12 rounded-xl border border-line-2 text-sm font-semibold text-accent">
            Another {DRILL_LENGTH}
          </button>
          <button type="button" onClick={onDone} className="h-[52px] rounded-[14px] bg-accent font-bold text-bg">
            Done
          </button>
        </div>
      </div>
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
