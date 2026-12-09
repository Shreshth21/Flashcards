import type { ProblemContent } from '../content/types'
import { PanelView } from './Player'

/** A still picture of the first example's input, shown under the problem statement. */
export default function ExampleDiagram({ diagram }: { diagram: NonNullable<ProblemContent['exampleDiagram']> }) {
  return (
    <figure className="flex min-w-0 flex-col gap-3 rounded-control border border-border bg-inset p-3">
      <figcaption className="text-small font-semibold text-text-muted">Example 1, drawn</figcaption>
      <div className="flex min-w-0 flex-col gap-3 overflow-x-auto">
        {diagram.panels.map((p, i) => (
          <PanelView key={i} panel={p} />
        ))}
      </div>
      {diagram.caption && <p className="text-small text-text-muted">{diagram.caption}</p>}
    </figure>
  )
}
