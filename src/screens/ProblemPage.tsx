import { useLiveQuery } from 'dexie-react-hooks'
import { useState } from 'react'
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { IconBack, IconCheck } from '../components/icons'
import { ApproachList, ApproachTable, NoteEditor, Pattern, Pitfalls, ProblemLinks, Statement, SolveSheet } from '../components/problem'
import { Page, Segmented, Sheet } from '../components/ui'
import { diffText } from '../components/styles'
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
        <p className="text-muted">Problem not found.</p>
        <Link to="/browse" className="text-accent">Back to Browse</Link>
      </Page>
    )

  const c = content ?? undefined
  const solved = !!card?.solved
  const hidden = !solved && settings.hideUnsolved && !peek
  const back = () => (location.key !== 'default' ? navigate(-1) : navigate('/browse'))
  const dueIn = card?.fsrs ? (card.fsrs.due - Date.now()) / 86_400_000 : null

  return (
    <Page className="gap-3.5">
      <div className="flex items-start gap-3">
        <button type="button" onClick={back} aria-label="Back" className="flex h-11 w-11 flex-none items-center justify-center rounded-full bg-surface text-ink-2">
          <IconBack size={20} />
        </button>
        <div className="flex min-w-0 flex-1 flex-col gap-0.5 pt-0.5">
          <h1 className="m-0 text-[19px] leading-snug font-bold tracking-tight">{p.title}</h1>
          <span className="text-xs text-muted">
            LC #{p.id} · {categoryById.get(p.category)?.name}
            {solved && c && dueIn !== null && <> · {dueIn <= 0 ? 'due now' : `next review in ${formatInterval(dueIn)}`}</>}
          </span>
        </div>
        {solved ? (
          <button
            type="button"
            onClick={() => setUnmarkOpen(true)}
            aria-label="Solved. Tap to undo"
            className="mt-1 flex h-9 flex-none items-center gap-1.5 rounded-full bg-easy/15 px-3 text-[13px] font-semibold text-easy"
          >
            Solved <IconCheck size={14} strokeWidth={3} />
          </button>
        ) : (
          <button
            type="button"
            onClick={() => setSolveOpen(true)}
            className="mt-1 flex h-9 flex-none items-center gap-1.5 rounded-full border border-line-2 px-3 text-[13px] font-semibold text-accent hover:bg-surface-2"
          >
            <IconCheck size={14} strokeWidth={2.6} /> Mark solved
          </button>
        )}
      </div>

      {content === undefined ? (
        <p className="text-sm text-muted">Loading…</p>
      ) : !c ? (
        <article className="flex flex-col gap-4 rounded-[22px] border border-line bg-surface p-5">
          <MetaChips d={p.difficulty} tags={[]} />
          <p className="m-0 text-sm leading-relaxed text-ink-2">
            The write-up for this problem hasn't been added yet. You can still mark it solved to track progress; it joins your reviews once its
            write-up is in.
          </p>
          <ProblemLinks p={p} />
        </article>
      ) : (
        <>
          <div className="lg:hidden">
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
          {/* Phone: one tab at a time. Laptop: statement on the left, approaches on the right. */}
          <div className="grid grid-cols-[minmax(0,1fr)] gap-4 lg:grid-cols-2 lg:items-start lg:gap-6 [&>*]:min-w-0">
            <div className={`${tab === 'algorithm' ? 'hidden' : 'flex'} flex-col gap-4 lg:flex`}>
            <article
              className={`${tab === 'problem' ? 'flex' : 'hidden'} flex-col gap-4 rounded-[22px] border border-line bg-surface p-5 lg:flex lg:p-6`}
            >
              <MetaChips d={p.difficulty} tags={c.tags} />
              <Statement c={c} />
              <ProblemLinks p={p} />
            </article>
            {hasWalkthrough(c) && (
              <div className={`${tab === 'visual' ? 'block' : 'hidden'} lg:block`}>
                {hidden ? <HiddenSolution onShow={() => setPeek(true)} /> : <Walkthroughs key={slug} c={c} />}
              </div>
            )}
            </div>
            <div className={`${tab === 'algorithm' ? 'flex' : 'hidden'} flex-col gap-4 lg:flex`}>
              {hidden ? (
                <HiddenSolution onShow={() => setPeek(true)} />
              ) : (
              <>
              <ApproachTable c={c} />
              <ApproachList c={c} />
              <section className="flex flex-col gap-4 rounded-[22px] border border-line bg-surface p-5">
                <Pattern c={c} />
                <Pitfalls c={c} />
                <NoteEditor key={card?.note ?? ''} slug={slug} note={card?.note} />
              </section>
              </>
              )}
            </div>
          </div>
        </>
      )}

      {history && history.length > 0 && (
        <section className="flex flex-col gap-2 rounded-[18px] border border-line bg-surface p-4">
          <h2 className="m-0 text-[15px] font-semibold">Review history</h2>
          {history.slice(0, 12).map((h) => (
            <div key={h.id} className="flex justify-between text-sm">
              <span className="text-muted">{new Date(h.reviewedAt).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })}</span>
              <span className={h.rating === 'again' || h.rating === 'hard' ? 'text-hard' : 'text-easy'}>{h.rating}</span>
            </div>
          ))}
        </section>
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
      <Sheet open={unmarkOpen} onClose={() => setUnmarkOpen(false)} title="Unmark as solved?">
        <p className="mt-0 text-sm text-ink-2">It leaves your reviews. Its history is kept, so marking it again picks up where you left off.</p>
        <div className="flex flex-col gap-2 pb-2">
          <button
            type="button"
            onClick={async () => {
              await unmarkSolved(slug)
              setUnmarkOpen(false)
            }}
            className="h-12 rounded-xl bg-[#3A1A1C] font-semibold text-[#FFB3B5]"
          >
            Unmark
          </button>
          <button type="button" onClick={() => setUnmarkOpen(false)} className="h-12 text-sm text-muted">
            Cancel
          </button>
        </div>
      </Sheet>
    </Page>
  )
}

/** Shown instead of solutions on unsolved problems while "Hide solutions until solved" is on. */
function HiddenSolution({ onShow }: { onShow: () => void }) {
  return (
    <section className="flex flex-col items-start gap-3 rounded-[22px] border border-dashed border-line-2 bg-surface p-5">
      <h2 className="m-0 text-[17px] font-semibold">Solution hidden</h2>
      <p className="m-0 text-sm leading-relaxed text-muted">
        You haven't marked this one solved yet. Try it on LeetCode first; the approaches and walkthrough unlock once it's marked solved. You can
        turn this off in Settings.
      </p>
      <button type="button" onClick={onShow} className="h-11 rounded-xl border border-line-2 px-4 text-sm font-semibold text-accent hover:bg-surface-2">
        Show solution anyway
      </button>
    </section>
  )
}

/** Difficulty and tags as small muted chips; the difficulty keeps its colour. */
function MetaChips({ d, tags }: { d: Difficulty; tags: string[] }) {
  return (
    <div className="flex flex-wrap gap-1.5 text-[11px]">
      <span className={`rounded-md bg-surface-2 px-2 py-0.5 font-semibold ${diffText[d]}`}>{d}</span>
      {tags.map((t) => (
        <span key={t} className="rounded-md bg-surface-2 px-2 py-0.5 text-muted">
          {t}
        </span>
      ))}
    </div>
  )
}
