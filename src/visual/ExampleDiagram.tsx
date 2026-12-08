import type { ProblemContent } from '../content/types'
import { PanelView } from './Player'

/** A still picture of the first example's input, shown under the problem statement. */
export default function ExampleDiagram({ diagram }: { diagram: NonNullable<ProblemContent['exampleDiagram']> }) {
  return (
    <figure className="m-0 flex min-w-0 flex-col gap-3 rounded-xl border border-line bg-bg px-3.5 py-3">
      <figcaption className="text-[11px] font-semibold tracking-[0.06em] text-muted uppercase">Example 1, drawn</figcaption>
      <div className="flex min-w-0 flex-col gap-3 overflow-x-auto">
        {diagram.panels.map((p, i) => (
          <PanelView key={i} panel={p} />
        ))}
      </div>
      {diagram.caption && <p className="m-0 text-xs text-muted">{diagram.caption}</p>}
    </figure>
  )
}
