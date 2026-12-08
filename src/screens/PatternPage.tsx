import { useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { IconArrow, IconBack, IconCheck } from '../components/icons'
import { CodeToggle } from '../components/problem'
import { DifficultyBadge, Page } from '../components/ui'
import { DECK, problemBySlug } from '../content'
import type { Approach, Difficulty, Problem } from '../content/types'
import { patternById, slugsForPattern, useTemplate } from '../content/patterns'
import { useCards } from '../data/hooks'
import { loadSize, practiceUrl } from '../data/practice'

const RANK: Record<Difficulty, number> = { Easy: 0, Medium: 1, Hard: 2 }
const easiestFirst = (a: Problem, b: Problem) => RANK[a.difficulty] - RANK[b.difficulty] || a.order - b.order

/** One interview pattern: when to use it, a skeleton, traps, and every problem filed under it. */
export default function PatternPage() {
  const { id = '' } = useParams()
  const info = patternById.get(id)
  const t = useTemplate(info ? id : undefined)
  const cards = useCards()
  const [size] = useState(loadSize)
  const navigate = useNavigate()
  const location = useLocation()
  // Back returns to wherever you came from (a drill, a problem, the list); a direct visit goes to the list.
  const back = () => (location.key !== 'default' ? navigate(-1) : navigate('/browse?view=patterns'))

  if (!info)
    return (
      <Page>
        <p className="text-muted">Unknown pattern.</p>
        <Link to="/browse?view=patterns" className="text-accent">
          All patterns
        </Link>
      </Page>
    )

  const { primary, secondary } = slugsForPattern(id)
  const prim = primary.map((s) => problemBySlug.get(s)!).filter(Boolean).sort(easiestFirst)
  const sec = secondary.map((s) => problemBySlug.get(s)!).filter(Boolean).sort(easiestFirst)
  const isSolved = (p: Problem) => !!cards?.get(p.slug)?.solved
  const solvedHere = [...prim, ...sec].filter(isSolved).length
  const skeleton: Approach | undefined = t
    ? { name: 'Skeleton', idea: '', time: '', space: '', pseudocode: t.pseudocode, java: t.java, source: 'added' }
    : undefined

  const row = (p: Problem) => (
    <Link key={p.slug} to={`/p/${p.slug}`} className="-mx-2 flex min-h-12 items-center gap-3 rounded-lg px-2 py-1.5 hover:bg-surface-2">
      <span
        className={`flex h-6 w-6 flex-none items-center justify-center rounded-full border ${isSolved(p) ? 'border-easy bg-easy text-bg' : 'border-line-2 text-transparent'}`}
        aria-label={isSolved(p) ? 'Solved' : 'Not solved'}
      >
        <IconCheck size={14} strokeWidth={2.6} />
      </span>
      <span className="min-w-0 flex-1 text-sm leading-snug text-ink">{p.title}</span>
      <DifficultyBadge d={p.difficulty} />
    </Link>
  )

  const list = (title: string, items: Problem[], note?: string) =>
    items.length > 0 && (
      <div className="flex flex-col gap-1">
        <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">{title}</span>
        {note && <span className="text-xs text-muted">{note}</span>}
        {items.map(row)}
      </div>
    )

  return (
    <Page className="gap-5">
      <div className="flex items-center gap-3 pt-1">
        <button type="button" onClick={back} aria-label="Back" className="flex h-11 w-11 flex-none items-center justify-center rounded-full bg-surface text-ink-2">
          <IconBack size={20} />
        </button>
        <div className="flex min-w-0 flex-col">
          <span className="text-xs text-muted">{info.group}</span>
          <h1 className="m-0 text-[24px] leading-tight font-bold tracking-tight md:text-[30px]">{info.name}</h1>
        </div>
      </div>

      <div className="grid grid-cols-[minmax(0,1fr)] gap-5 lg:grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)] lg:items-start lg:gap-8 [&>*]:min-w-0">
        <div className="flex flex-col gap-5">
          {!t ? (
            <p className="text-sm text-muted">{t === undefined ? 'Loading…' : 'No template yet.'}</p>
          ) : (
            <>
              <section className="flex flex-col gap-3 rounded-[20px] border border-line bg-surface p-5">
                <h2 className="m-0 text-[15px] font-semibold">When to reach for it</h2>
                <ul className="m-0 flex list-disc flex-col gap-1.5 pl-5 text-sm leading-relaxed text-ink-2">
                  {t.when.map((w) => (
                    <li key={w}>{w}</li>
                  ))}
                </ul>
                <h3 className="m-0 mt-1 text-xs font-semibold tracking-[0.06em] text-muted uppercase">Signals in the question</h3>
                <ul className="m-0 flex flex-col gap-1.5 p-0">
                  {t.signals.map((s) => (
                    <li key={s} className="list-none rounded-xl border border-line bg-bg px-3 py-2 text-[13px] leading-relaxed text-ink-2">
                      {s}
                    </li>
                  ))}
                </ul>
              </section>
              <section className="flex flex-col gap-3 rounded-[20px] border border-line bg-surface p-5">
                <div className="flex flex-wrap items-baseline justify-between gap-2">
                  <h2 className="m-0 text-[15px] font-semibold">Skeleton</h2>
                  <span className="font-mono text-xs text-muted">{t.complexity}</span>
                </div>
                {skeleton && <CodeToggle a={skeleton} />}
              </section>
              <section className="flex flex-col gap-2 rounded-[20px] border border-line bg-surface p-5">
                <h2 className="m-0 text-[15px] font-semibold">Common traps</h2>
                <ul className="m-0 flex list-disc flex-col gap-1.5 pl-5 text-sm leading-relaxed text-ink-2">
                  {t.traps.map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
              </section>
            </>
          )}
        </div>

        <div className="flex flex-col gap-4 lg:sticky lg:top-8">
          <section className="flex flex-col gap-4 rounded-[20px] border border-line bg-surface p-5">
            <div className="flex items-baseline justify-between gap-2">
              <h2 className="m-0 text-[15px] font-semibold">Problems</h2>
              <span className="text-xs text-muted">
                {solvedHere} of {prim.length + sec.length} solved
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <Link
                to={`/practice/patterns?pattern=${id}`}
                className="flex min-h-12 items-center justify-center gap-1.5 rounded-xl bg-accent px-3 text-center text-sm font-bold text-bg transition hover:brightness-110"
              >
                Drill this pattern <IconArrow size={16} />
              </Link>
              {solvedHere > 0 ? (
                <Link
                  to={practiceUrl(DECK, 'random', size, { pattern: id })}
                  className="flex min-h-12 items-center justify-center rounded-xl border border-line-2 px-3 text-center text-sm font-semibold text-accent hover:bg-surface-2"
                >
                  Revise these
                </Link>
              ) : (
                <span className="flex min-h-12 items-center justify-center rounded-xl border border-dashed border-line-2 px-3 text-center text-xs leading-snug text-muted">
                  Solve one to revise these
                </span>
              )}
            </div>
            {list('Uses this pattern', prim)}
            {list('Also uses it', sec, 'Filed under another pattern, but this one plays a part.')}
          </section>
        </div>
      </div>
    </Page>
  )
}
