import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { CodeBlock } from '../../components/code'
import { IconArrow } from '../../components/icons'
import { Button, ButtonLink, Card, EmptyState, Kbd, KeyHints, ListRow, OptionButton, Page, SectionLabel, SessionHeader, StatLine } from '../../components/ui'
import { lld } from '../../content/lld'
import { clearTab, loadTab, saveTab } from '../../data/tabSession'
import { recordLldAnswer } from '../../data/practice'
import { buildLldDrill, LLD_DRILL_LENGTH, type LldQuestion } from '../../data/lldDrill'

const SESSION_KEY = 'drill:lld:session'
const nameOf = (slug: string) => lld.chapterBySlug.get(slug)?.title ?? slug

interface Answer {
  q: LldQuestion
  picked: string
  ms: number
}
interface Saved {
  questions: LldQuestion[]
  index: number
  answers: Answer[]
  sessionId: string
}

export default function LldDrill() {
  const navigate = useNavigate()
  const [saved] = useState(() => loadTab<Saved>(SESSION_KEY))
  const [questions, setQuestions] = useState<LldQuestion[]>(() => saved?.questions ?? buildLldDrill(Date.now()))
  const [index, setIndex] = useState(saved?.index ?? 0)
  const [answers, setAnswers] = useState<Answer[]>(saved?.answers ?? [])
  const [sessionId, setSessionId] = useState(() => saved?.sessionId ?? crypto.randomUUID())
  useEffect(() => {
    // Kept through the results screen too, so Back from a pattern page lands on the results.
    saveTab(SESSION_KEY, { questions, index, answers, sessionId })
  }, [questions, index, answers, sessionId])
  const leave = () => {
    clearTab(SESSION_KEY)
    navigate('/practice')
  }
  const again = () => {
    setQuestions(buildLldDrill(Date.now()))
    setIndex(0)
    setAnswers([])
    setSessionId(crypto.randomUUID())
  }

  if (!questions.length)
    return (
      <Page width="narrow" className="min-h-dvh justify-center">
        <EmptyState title="No questions yet" action={<Button block onClick={leave}>Back</Button>}>
          Questions arrive with the pattern write-ups.
        </EmptyState>
      </Page>
    )
  if (index >= questions.length) return <DrillEnd answers={answers} onAgain={again} onDone={leave} />
  return (
    <Question
      key={`${sessionId}:${index}`}
      q={questions[index]}
      prior={answers[index]}
      n={index}
      total={questions.length}
      onAnswer={(picked, ms) => {
        const q = questions[index]
        setAnswers((a) => [...a, { q, picked, ms }])
        void recordLldAnswer({ id: q.id, answer: picked, expected: q.answer, durationMs: ms, sessionId })
      }}
      onNext={() => setIndex((i) => i + 1)}
      onClose={leave}
    />
  )
}

function Question({ q, n, total, prior, onAnswer, onNext, onClose }: { q: LldQuestion; n: number; total: number; prior?: Answer; onAnswer: (picked: string, ms: number) => void; onNext: () => void; onClose: () => void }) {
  const [picked, setPicked] = useState<string | null>(prior?.picked ?? null)
  const shownAt = useRef(Date.now())
  const answer = (slug: string) => {
    if (picked) return
    setPicked(slug)
    onAnswer(slug, Date.now() - shownAt.current)
  }
  const answerRef = useRef(answer)
  useEffect(() => {
    answerRef.current = answer
  })
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return
      const k = Number(e.key)
      if (!picked && k >= 1 && k <= q.options.length) {
        e.preventDefault()
        answerRef.current(q.options[k - 1])
      } else if (picked && (e.key === ' ' || e.key === 'Enter')) {
        e.preventDefault()
        onNext()
      } else if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [picked, q, onNext, onClose])
  useEffect(() => {
    window.scrollTo({ top: 0 })
  }, [])

  const right = picked === q.answer
  const answerPage = lld.chapterBySlug.get(q.answer)
  return (
    <Page className="min-h-dvh">
      <SessionHeader done={n} total={total} onClose={onClose} closeLabel="End drill" />
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2 lg:items-start lg:gap-6">
        <Card as="article" className="flex min-w-0 flex-col gap-3">
          <SectionLabel as="p">{q.type === 'pattern' ? 'Which pattern fits?' : 'Which principle does this break?'}</SectionLabel>
          <p className="text-body text-text">{q.prompt}</p>
          {q.code && <CodeBlock code={q.code} lang="java" />}
        </Card>

        <div className="flex min-w-0 flex-col gap-3 lg:sticky lg:top-8">
          <div className="flex flex-col gap-2">
            {q.options.map((slug, i) => (
              <OptionButton
                key={slug}
                index={i + 1}
                state={picked && slug === q.answer ? 'right' : picked && slug === picked && !right ? 'wrong' : picked ? 'dim' : 'idle'}
                disabled={!!picked}
                onClick={() => answer(slug)}
              >
                {nameOf(slug)}
              </OptionButton>
            ))}
          </div>
          {picked && (
            <Card className="flex flex-col gap-3">
              <span className={`text-heading ${right ? 'text-success' : 'text-danger'}`}>{right ? 'Correct' : `Not quite: it's ${nameOf(q.answer)}`}</span>
              <p className="text-body text-text-2">{q.why}</p>
              {answerPage?.hasContent && (
                <ButtonLink to={lld.chapterPath(q.answer)} variant="ghost" size="sm" wrap className="-ml-3 self-start">
                  {nameOf(q.answer)}: when to use it
                </ButtonLink>
              )}
            </Card>
          )}
          {picked ? (
            <Button size="lg" block onClick={onNext}>
              {n + 1 < total ? 'Next' : 'See results'} <IconArrow size={18} />
              <Kbd tone="onAccent">Space</Kbd>
            </Button>
          ) : (
            <KeyHints keys={[[`1–${q.options.length}`, 'pick an answer']]} />
          )}
        </div>
      </div>
    </Page>
  )
}

function DrillEnd({ answers, onAgain, onDone }: { answers: Answer[]; onAgain: () => void; onDone: () => void }) {
  const correct = answers.filter((a) => a.picked === a.q.answer).length
  const misses = answers.filter((a) => a.picked !== a.q.answer)
  return (
    <Page width="narrow" className="min-h-dvh justify-center">
      <Card className="flex flex-col gap-5">
        <h1 className="text-title text-text">Drill done</h1>
        <StatLine
          items={[
            { value: `${correct}/${answers.length}`, label: 'correct', accuracy: answers.length ? correct / answers.length : undefined },
            ...(misses.length > 0 ? [{ value: misses.length, label: 'missed', tone: 'danger' as const }] : []),
          ]}
        />
        {misses.length > 0 && (
          <div className="flex flex-col">
            <SectionLabel as="p">Missed</SectionLabel>
            {misses.map((a) => (
              <ListRow
                key={a.q.id}
                flush
                chevron={false}
                to={lld.chapterBySlug.get(a.q.answer)?.hasContent ? lld.chapterPath(a.q.answer) : undefined}
                title={a.q.prompt}
                subtitle={
                  <>
                    You picked {nameOf(a.picked)} · it's <span className="text-success">{nameOf(a.q.answer)}</span>
                  </>
                }
              />
            ))}
          </div>
        )}
        <div className="flex flex-col gap-2">
          <Button variant="secondary" block onClick={onAgain}>
            Another {LLD_DRILL_LENGTH}
          </Button>
          <Button size="lg" block onClick={onDone}>
            Done
          </Button>
        </div>
      </Card>
    </Page>
  )
}
