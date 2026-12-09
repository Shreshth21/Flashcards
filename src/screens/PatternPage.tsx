import { useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { IconArrow } from '../components/icons'
import { CodeToggle } from '../components/problem'
import { Button, ButtonLink, Card, CardHeader, CheckMark, DifficultyDot, EmptyState, Inset, ListRow, Page, PageHeader, SectionLabel } from '../components/ui'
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
        <EmptyState
          title="Unknown pattern"
          action={
            <ButtonLink to="/browse?view=patterns" variant="secondary" className="self-start">
              All patterns
            </ButtonLink>
          }
        />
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
    <ListRow
      key={p.slug}
      flush
      wrap
      to={`/p/${p.slug}`}
      chevron={false}
      leading={
        <span className="flex items-center gap-3">
          <CheckMark done={isSolved(p)} label={isSolved(p) ? 'Solved' : 'Not solved'} />
          <DifficultyDot d={p.difficulty} />
        </span>
      }
      title={p.title}
    />
  )

  const list = (title: string, items: Problem[], note?: string) =>
    items.length > 0 && (
      <div className="flex flex-col">
        <SectionLabel as="p">{title}</SectionLabel>
        {note && <span className="text-small text-text-muted">{note}</span>}
        <div className="mt-1 flex flex-col">{items.map(row)}</div>
      </div>
    )

  return (
    <Page>
      <PageHeader mode="detail" onBack={back} title={info.name} subtitle={info.group} />

      <div className="grid grid-cols-1 gap-4 @4xl:grid-cols-2 @4xl:items-start @4xl:gap-6">
        <div className="flex min-w-0 flex-col gap-4">
          {!t ? (
            <p className="text-body text-text-muted">{t === undefined ? 'Loading…' : 'No template yet.'}</p>
          ) : (
            <>
              <Card className="flex flex-col gap-3">
                <CardHeader title="When to reach for it" />
                <ul className="flex list-disc flex-col gap-1 pl-5 text-body text-text-2">
                  {t.when.map((w) => (
                    <li key={w}>{w}</li>
                  ))}
                </ul>
                <SectionLabel className="mt-1">Signals in the question</SectionLabel>
                <ul className="flex flex-col gap-2">
                  {t.signals.map((s) => (
                    <li key={s} className="list-none">
                      <Inset className="text-small text-text-2">{s}</Inset>
                    </li>
                  ))}
                </ul>
              </Card>
              <Card className="flex flex-col gap-3">
                <div className="flex flex-col gap-1">
                  <CardHeader title="Skeleton" />
                  <p className="font-mono text-small text-text-muted">{t.complexity}</p>
                </div>
                {skeleton && <CodeToggle a={skeleton} />}
              </Card>
              <Card className="flex flex-col gap-3">
                <CardHeader title="Common traps" />
                <ul className="flex list-disc flex-col gap-1 pl-5 text-body text-text-2">
                  {t.traps.map((x) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
              </Card>
            </>
          )}
        </div>

        <div className="flex min-w-0 flex-col gap-4 @4xl:sticky @4xl:top-8">
          <Card className="flex flex-col gap-4">
            <CardHeader title="Problems" right={`${solvedHere} of ${prim.length + sec.length} solved`} />
            <div className="flex flex-col gap-2">
              <ButtonLink to={`/practice/patterns?pattern=${id}`} block>
                Drill this pattern <IconArrow size={16} />
              </ButtonLink>
              {solvedHere > 0 ? (
                <ButtonLink to={practiceUrl(DECK, 'random', size, { pattern: id })} variant="secondary" block>
                  Revise these
                </ButtonLink>
              ) : (
                <Button variant="secondary" block disabled>
                  Solve one to revise these
                </Button>
              )}
            </div>
            {list('Uses this pattern', prim)}
            {list('Also uses it', sec, 'Filed under another pattern, but this one plays a part.')}
          </Card>
        </div>
      </div>
    </Page>
  )
}
