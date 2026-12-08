import { useCachedLiveQuery } from '../data/cache'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { SD_DECK } from '../content/sd'
import { loadSize, practiceUrl, saveSize, SIZES, type ReviseMode } from '../data/practice'
import { weakGroups } from '../data/practiceSets'
import { Card, Segmented, Sheet } from './ui'

/**
 * "More ways to revise" on the Revise screen: Weak spots, Random and Interview sessions.
 * They are extra practice: the default plan above is the only thing that moves the schedule.
 */
export function ModeChooser({ deck, hasCards }: { deck: string; hasCards: boolean }) {
  const sd = deck === SD_DECK
  const [size, setSize] = useState(loadSize)
  const [weakOpen, setWeakOpen] = useState(false)
  const navigate = useNavigate()
  const weak = useCachedLiveQuery(`weak:${deck}`, () => weakGroups(deck), [deck])
  const go = (mode: ReviseMode, filter: { pattern?: string; chapter?: string } = {}) => navigate(practiceUrl(deck, mode, size, filter))

  const tiles: { mode: ReviseMode; title: string; text: string; disabled?: boolean; extra?: string }[] = [
    {
      mode: 'weak',
      title: 'Weak spots',
      text: sd ? 'Cards you forgot or found hard, by chapter.' : 'Problems you forgot or found hard, by pattern.',
      disabled: !weak || weak.all.length === 0,
      extra: weak ? String(weak.all.length) : undefined,
    },
    { mode: 'random', title: 'Random', text: sd ? 'Any card from chapters you have read.' : 'Any problem you have solved.' },
    { mode: 'interview', title: 'Interview', text: sd ? 'Design walkthroughs only, in random order.' : 'Medium and hard, spread across patterns.' },
  ]

  return (
    <Card className="flex flex-col gap-3.5 rounded-[20px] p-5">
      <div className="flex flex-col gap-1">
        <h2 className="m-0 text-[17px] font-semibold">More ways to revise</h2>
        <p className="m-0 text-[13px] leading-relaxed text-muted">Extra practice. Only the plan above changes your schedule.</p>
      </div>
      {!hasCards ? (
        <p className="m-0 text-sm text-ink-2">{sd ? 'Mark a chapter as read to unlock these.' : 'Mark problems as solved to unlock these.'}</p>
      ) : (
        <>
          <div className="flex flex-col gap-2">
            {tiles.map((t) => (
              <button
                key={t.mode}
                type="button"
                disabled={t.disabled}
                onClick={() => (t.mode === 'weak' ? setWeakOpen(true) : go(t.mode))}
                className="flex min-h-[64px] items-center gap-3 rounded-2xl border border-line-2 bg-bg px-4 py-3 text-left transition-colors hover:border-muted disabled:opacity-50 disabled:hover:border-line-2"
              >
                <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                  <span className="text-[15px] font-semibold text-ink">{t.title}</span>
                  <span className="text-[13px] leading-snug text-muted">
                    {t.mode === 'weak' && t.disabled && weak ? 'Nothing weak yet. Cards land here after Again or Hard.' : t.text}
                  </span>
                </span>
                {t.extra && !t.disabled && <span className="rounded-full bg-[#3A1A1C] px-2.5 py-0.5 font-mono text-xs text-hard">{t.extra}</span>}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-3">
            <span className="text-[13px] text-muted">Cards per session</span>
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
        <div className="flex max-h-[60dvh] flex-col gap-2 overflow-y-auto pb-4">
          <button
            type="button"
            onClick={() => go('weak')}
            className="flex min-h-12 items-center justify-between gap-3 rounded-xl bg-accent px-4 text-left text-[15px] font-bold text-bg"
          >
            Weakest first, all {sd ? 'chapters' : 'patterns'}
            <span className="font-mono text-sm">{Math.min(size, weak?.all.length ?? 0)}</span>
          </button>
          <span className="mt-2 text-xs font-semibold tracking-[0.06em] text-muted uppercase">{sd ? 'By chapter' : 'By pattern'}</span>
          {weak?.groups.map((g) => (
            <button
              key={g.id}
              type="button"
              onClick={() => go('weak', sd ? { chapter: g.id } : { pattern: g.id })}
              className="flex min-h-12 items-center justify-between gap-3 rounded-xl border border-line-2 px-4 py-2.5 text-left text-sm text-ink hover:border-muted"
            >
              <span className="min-w-0 leading-snug">{g.name}</span>
              <span className="flex-none font-mono text-xs text-muted">{g.slugs.length}</span>
            </button>
          ))}
          {!sd && (
            <Link to="/browse?view=patterns" className="mt-1 text-center text-[13px] text-accent">
              See every pattern
            </Link>
          )}
        </div>
      </Sheet>
    </Card>
  )
}
