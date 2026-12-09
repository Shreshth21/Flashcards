import { useState } from 'react'
import { walkthroughs } from '../content'
import type { ProblemContent } from '../content/types'
import Player from './Player'
import { Segmented } from '../components/ui'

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
      <Segmented label="Approach to watch" value={String(i)} onChange={(v) => setI(Number(v))} options={list.map((a, k) => ({ value: String(k), label: a.name }))} wrap />
    ) : null

  return <Player key={`${c.slug}:${cur.name}`} visual={cur.visual} picker={picker} title={list.length > 1 ? 'Walkthrough' : `Walkthrough · ${cur.name}`} />
}
