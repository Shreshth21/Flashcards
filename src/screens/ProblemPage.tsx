import { useLiveQuery } from 'dexie-react-hooks'
import { useState } from 'react'
import { useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { ApproachList, ApproachTable, EdgeCases, NoteEditor, Pattern, Pitfalls, ProblemLinks, Statement, SolveSheet } from '../components/problem'
import { Badge, Button, ButtonLink, Card, CardHeader, CheckMark, ConfirmSheet, EmptyState, ListRow, Page, PageHeader, Segmented } from '../components/ui'
import { ratingText } from '../lib/tone'
import type { RatingName } from '../data/types'
import type { Difficulty } from '../content/types'
import { categoryById, DECK, hasWalkthrough, problemBySlug, useProblemContent } from '../content'
import { markSolved, unmarkSolved } from '../data/actions'
import { db } from '../data/db'
import { useCard, useSettings } from '../data/hooks'
import { formatInterval } from '../srs/scheduler'
import Walkthroughs from '../visual/Walkthroughs'

type Tab = 'problem' | 'algorithm' | 'visual'

export default function ProblemPage() {
  const { slug = '' } = useParams()
  const [params, setParams] = useSearchParams()
  const navigate = useNavigate()
  const p = problemBySlug.get(slug)
  const tabParam = params.get('tab')
  const content = useProblemContent(p ? slug : undefined)
  const tab: Tab = tabParam === 'algorithm' ? 'algorithm' : tabParam === 'visual' && content && hasWalkthrough(content) ? 'visual' : 'problem'
  const card = useCard(slug)
  // Scheduled reviews only; practice and drill rows live under other decks.
  const history = useLiveQuery(async () => (await db.reviews.where('slug').equals(slug).reverse().sortBy('reviewedAt')).filter((r) => (r.deck ?? DECK) === DECK), [slug])
  const [solveOpen, setSolveOpen] = useState(false)
  const [unmarkOpen, setUnmarkOpen] = useState(false)
  const settings = useSettings()
  const [peek, setPeek] = useState(false)
  const location = useLocation()

  if (!p)
    return (
      <Page>
        <EmptyState
          title="Problem not found"
          action={
            <ButtonLink to="/browse" variant="secondary" className="self-start">
              Back to Browse
            </ButtonLink>
          }
        />
      </Page>
    )

  const c = content ?? undefined
  const solved = !!card?.solved
  const hidden = !solved && settings.hideUnsolved && !peek
  const back = () => (location.key !== 'default' ? navigate(-1) : navigate('/browse'))
  const dueIn = card?.fsrs ? (card.fsrs.due - Date.now()) / 86_400_000 : null

  return (
    <Page>
      <PageHeader
        mode="detail"
        onBack={back}
        title={p.title}
        subtitle={
          <>
            LC #{p.id} · {categoryById.get(p.category)?.name}
            {solved && c && dueIn !== null && <> · {dueIn <= 0 ? 'due now' : `next review in ${formatInterval(dueIn)}`}</>}
          </>
        }
        aside={
          solved ? (
            <Button variant="secondary" size="sm" onClick={() => setUnmarkOpen(true)} aria-label="Solved. Tap to undo">
              <CheckMark done /> Solved
            </Button>
          ) : (
            <Button variant="secondary" size="sm" onClick={() => setSolveOpen(true)}>
              Mark solved
            </Button>
          )
        }
      />

      {content === undefined ? (
        <p className="text-body text-text-muted">Loading…</p>
      ) : !c ? (
        <Card as="article" className="flex flex-col gap-4">
          <MetaChips d={p.difficulty} tags={[]} />
          <p className="text-body text-text-2">
            The write-up for this problem hasn't been added yet. You can still mark it solved to track progress; it joins your reviews once its
            write-up is in.
          </p>
          <ProblemLinks p={p} />
        </Card>
      ) : (
        <>
          <div className="@4xl:hidden">
            <Segmented
              label="Section"
              value={tab}
              onChange={(t) => setParams(t === 'problem' ? {} : { tab: t }, { replace: true })}
              options={[
                { value: 'problem', label: 'Problem' },
                { value: 'algorithm', label: `Algorithm · ${c.approaches.length}` },
                ...(hasWalkthrough(c) ? [{ value: 'visual' as const, label: 'Visual' }] : []),
              ]}
            />
          </div>
          {/* Narrow (phone, tablet, beside the Browse list): one tab at a time. Wide page: statement on the left, approaches on the right. */}
          <div className="grid grid-cols-1 gap-4 @4xl:grid-cols-2 @4xl:items-start @4xl:gap-6">
            <div className={`${tab === 'algorithm' ? 'hidden' : 'flex'} min-w-0 flex-col gap-4 @4xl:flex`}>
            <Card as="article" className={`${tab === 'problem' ? 'flex' : 'hidden'} flex-col gap-4 @4xl:flex`}>
              <MetaChips d={p.difficulty} tags={c.tags} />
              <Statement c={c} />
              <ProblemLinks p={p} />
            </Card>
            {hasWalkthrough(c) && (
              // Side by side, the hidden-solution card in the right column covers the walkthrough too.
              <div className={`${tab === 'visual' ? 'block' : 'hidden'} ${hidden ? '@4xl:hidden' : '@4xl:block'}`}>
                {hidden ? <HiddenSolution onShow={() => setPeek(true)} /> : <Walkthroughs key={slug} c={c} />}
              </div>
            )}
            </div>
            <div className={`${tab === 'algorithm' ? 'flex' : 'hidden'} min-w-0 flex-col gap-4 @4xl:flex`}>
              {hidden ? (
                <HiddenSolution onShow={() => setPeek(true)} />
              ) : (
              <>
              <ApproachTable c={c} />
              <ApproachList c={c} />
              <Card className="flex flex-col gap-4">
                <Pattern c={c} />
                <EdgeCases c={c} />
                <Pitfalls c={c} />
                <NoteEditor key={card?.note ?? ''} slug={slug} note={card?.note} />
              </Card>
              </>
              )}
            </div>
          </div>
        </>
      )}

      {history && history.length > 0 && (
        <Card className="flex flex-col gap-1">
          <CardHeader title="Review history" />
          <div className="flex flex-col">
            {history.slice(0, 12).map((h) => (
              <ListRow
                key={h.id}
                compact
                flush
                title={new Date(h.reviewedAt).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })}
                trailing={<span className={ratingText[h.rating]}>{RATING_LABEL[h.rating]}</span>}
              />
            ))}
          </div>
        </Card>
      )}

      <SolveSheet
        open={solveOpen}
        title={`How did ${p.title} go?`}
        onClose={() => setSolveOpen(false)}
        onPick={async (q) => {
          await markSolved(slug, q)
          setSolveOpen(false)
        }}
      />
      <ConfirmSheet
        open={unmarkOpen}
        onClose={() => setUnmarkOpen(false)}
        title="Unmark as solved?"
        confirmLabel="Unmark"
        onConfirm={async () => {
          await unmarkSolved(slug)
          setUnmarkOpen(false)
        }}
      >
        <p>It leaves your reviews. Its history is kept, so marking it again picks up where you left off.</p>
      </ConfirmSheet>
    </Page>
  )
}

const RATING_LABEL: Record<RatingName, string> = { again: 'Again', hard: 'Hard', good: 'Good', easy: 'Easy' }

/** Shown instead of solutions on unsolved problems while "Hide solutions until solved" is on. */
function HiddenSolution({ onShow }: { onShow: () => void }) {
  return (
    <EmptyState
      title="Solution hidden"
      action={
        <Button variant="secondary" onClick={onShow} className="self-start">
          Show solution anyway
        </Button>
      }
    >
      You haven't marked this one solved yet. Try it on LeetCode first; the approaches and walkthrough unlock once it's marked solved. You can turn
      this off in Settings.
    </EmptyState>
  )
}

/** Difficulty (the shared difficulty badge) and tags (neutral badges). */
function MetaChips({ d, tags }: { d: Difficulty; tags: string[] }) {
  return (
    <div className="flex flex-wrap gap-2">
      <Badge difficulty={d} />
      {tags.map((t) => (
        <Badge key={t}>{t}</Badge>
      ))}
    </div>
  )
}
