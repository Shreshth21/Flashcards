import { useCachedLiveQuery } from '../data/cache'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { LLD_DECK } from '../content/lld'
import { SD_DECK } from '../content/sd'
import { TECH_DECK } from '../content/tech'
import { loadSize, practiceUrl, saveSize, SIZES, type ReviseMode } from '../data/practice'
import { weakGroups } from '../data/practiceSets'
import { Badge, Button, ButtonLink, ListRow, RowGroup, Segmented, Sheet } from './ui'
import { PracticeCard } from './PracticeCard'
import { IconShuffle } from './icons'
import { useDeck } from '../data/deck'
import { useCards } from '../data/hooks'

/**
 * "Revise differently" on the Practice tab: Weak spots, Random and Interview sessions for the
 * current deck. They are extra practice: only the daily plan on Revise moves the schedule.
 */
export function ModeChooser() {
  const deck = useDeck()
  const cards = useCards(deck)
  const sd = deck === SD_DECK || deck === LLD_DECK || deck === TECH_DECK
  const lld = deck === LLD_DECK
  const tech = deck === TECH_DECK
  const hasCards = [...(cards?.values() ?? [])].some((c) => c.solved)
  const [size, setSize] = useState(loadSize)
  const [weakOpen, setWeakOpen] = useState(false)
  const navigate = useNavigate()
  const weak = useCachedLiveQuery(`weak:${deck}`, () => weakGroups(deck), [deck])
  const go = (mode: ReviseMode, filter: { pattern?: string; chapter?: string } = {}) => navigate(practiceUrl(deck, mode, size, filter))

  const tiles: { mode: ReviseMode; title: string; text: string; disabled?: boolean; extra?: string }[] = [
    {
      mode: 'weak',
      title: 'Weak spots',
      text: lld ? 'Cards you forgot or found hard, by problem or pattern.' : tech ? 'Cards you forgot or found hard, by topic.' : sd ? 'Cards you forgot or found hard, by chapter.' : 'Problems you forgot or found hard, by pattern.',
      disabled: !weak || weak.all.length === 0,
      extra: weak ? String(weak.all.length) : undefined,
    },
    { mode: 'random', title: 'Random', text: lld ? 'Any card from problems you solved and patterns you read.' : tech ? 'Any card from topics you have read.' : sd ? 'Any card from chapters you have read.' : 'Any problem you have solved.' },
    { mode: 'interview', title: 'Interview', text: lld ? 'Problem cards only: what to ask first and the key decisions.' : tech ? 'A rapid round across topics, from your Settings focus.' : sd ? 'Design walkthroughs only, in random order.' : 'Medium and hard, spread across patterns.' },
  ]

  return (
    <PracticeCard
      icon={<IconShuffle size={22} />}
      title="Revise differently"
      text="Weak spots, a random mix, or an interview-style round. Extra practice: only the daily plan on Revise changes your schedule."
    >
      {!hasCards ? (
        <p className="text-body text-text-2">{lld ? 'Mark a problem solved or a pattern read to unlock these.' : tech ? 'Mark a topic as read to unlock these.' : sd ? 'Mark a chapter as read to unlock these.' : 'Mark problems as solved to unlock these.'}</p>
      ) : (
        <>
          <RowGroup>
            {tiles.map((t) => (
              <ListRow
                key={t.mode}
                title={t.title}
                subtitle={t.mode === 'weak' && t.disabled && weak ? 'Nothing weak yet. Cards land here after Again or Hard.' : t.text}
                onClick={t.disabled ? undefined : () => (t.mode === 'weak' ? setWeakOpen(true) : go(t.mode))}
                trailing={t.extra && !t.disabled ? <Badge tone="danger">{t.extra}</Badge> : undefined}
                chevron={!t.disabled}
              />
            ))}
          </RowGroup>
          <div className="flex items-center gap-3">
            <span className="flex-none text-small text-text-muted">Cards per session</span>
            <div className="flex-1">
              <Segmented
                label="Cards per session"
                value={String(size)}
                options={SIZES.map((n) => ({ value: String(n), label: String(n) }))}
                onChange={(v) => {
                  setSize(Number(v))
                  saveSize(Number(v))
                }}
              />
            </div>
          </div>
        </>
      )}

      <Sheet open={weakOpen} onClose={() => setWeakOpen(false)} title="Weak spots">
        <div className="flex flex-col gap-4 pb-4">
          <Button block onClick={() => go('weak')}>
            Weakest first, all {lld ? 'of them' : tech ? 'topics' : sd ? 'chapters' : 'patterns'}
            <span className="tabular-nums">{Math.min(size, weak?.all.length ?? 0)}</span>
          </Button>
          <RowGroup label={lld ? 'By problem or pattern' : tech ? 'By topic' : sd ? 'By chapter' : 'By pattern'}>
            {weak?.groups.map((g) => (
              <ListRow
                key={g.id}
                title={g.name}
                onClick={() => go('weak', sd ? { chapter: g.id } : { pattern: g.id })}
                trailing={g.slugs.length}
                chevron
              />
            ))}
          </RowGroup>
          {!sd && (
            <ButtonLink to="/browse?view=patterns" variant="ghost" size="sm" className="self-center">
              See every pattern
            </ButtonLink>
          )}
        </div>
      </Sheet>
    </PracticeCard>
  )
}
