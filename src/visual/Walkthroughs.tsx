import { useState } from 'react'
import { walkthroughs } from '../content'
import type { ProblemContent } from '../content/types'
import Player from './Player'

/**
 * The walkthrough player for a problem. When several approaches have a walkthrough,
 * a picker above the animation switches between them; it starts on the optimal one.
 */
export default function Walkthroughs({ c }: { c: ProblemContent }) {
  const list = walkthroughs(c)
  const opt = list.findIndex((a) => a.optimal)
  const [i, setI] = useState(opt === -1 ? list.length - 1 : opt)
  if (!list.length) return null
  const cur = list[Math.min(i, list.length - 1)]

  const picker =
    list.length > 1 ? (
      <div role="radiogroup" aria-label="Approach to watch" className="flex gap-1 rounded-[10px] border border-line bg-bg p-[3px]">
        {list.map((a, k) => (
          <button
            key={a.name}
            type="button"
            role="radio"
            aria-checked={k === i}
            onClick={() => setI(k)}
            className={`min-h-9 flex-1 rounded-lg px-2 py-1.5 text-[13px] leading-tight font-semibold transition-colors ${
              k === i ? 'bg-line-2 text-ink' : 'text-muted hover:text-ink'
            }`}
          >
            {a.name}
          </button>
        ))}
      </div>
    ) : null

  return <Player key={`${c.slug}:${cur.name}`} visual={cur.visual} picker={picker} title={list.length > 1 ? 'Walkthrough' : `Walkthrough · ${cur.name}`} />
}
