import { useEffect, useState, type ReactNode } from 'react'
import { IconBack, IconChevron, IconPlay } from '../components/icons'
import type { ArrayPanel, ClassPanel, FlowPanel, GraphPanel, RingPanel, GridPanel, IntervalsPanel, ListPanel, MapPanel, Mark, Panel, StackPanel, TreePanel, Visual } from './types'

const MARK: Record<Mark, string> = {
  active: 'border-accent bg-heat-1 text-text',
  compare: 'border-warning bg-warning-soft text-on-warning-soft',
  good: 'border-success bg-success-soft text-on-success-soft',
  found: 'border-success bg-success text-bg font-bold',
  bad: 'border-danger bg-danger-soft text-on-danger-soft',
  done: 'border-border-strong bg-surface-2 text-text-muted',
  muted: 'border-border bg-transparent text-text-muted opacity-40',
  window: 'border-heat-3 bg-accent-soft text-text',
}
const NEUTRAL = 'border-border-strong bg-bg text-text-2'

const SVG_FILL: Record<Mark | 'none', [string, string, string]> = {
  // [fill, stroke, text]
  none: ['var(--color-bg)', 'var(--color-border-strong)', 'var(--color-text-2)'],
  active: ['var(--color-heat-1)', 'var(--color-accent)', 'var(--color-text)'],
  compare: ['var(--color-warning-soft)', 'var(--color-warning)', 'var(--color-on-warning-soft)'],
  good: ['var(--color-success-soft)', 'var(--color-success)', 'var(--color-on-success-soft)'],
  found: ['var(--color-success)', 'var(--color-success)', 'var(--color-bg)'],
  bad: ['var(--color-danger-soft)', 'var(--color-danger)', 'var(--color-on-danger-soft)'],
  done: ['var(--color-surface-2)', 'var(--color-border-strong)', 'var(--color-text-muted)'],
  muted: ['var(--color-bg)', 'var(--color-border)', 'var(--color-text-faint)'],
  window: ['var(--color-accent-soft)', 'var(--color-heat-3)', 'var(--color-text)'],
}

function Label({ children }: { children: string }) {
  return <div className="mb-1 text-micro text-text-muted first-letter:uppercase">{children}</div>
}

function ArrayView({ p }: { p: ArrayPanel }) {
  const n = p.items.length
  const max = Math.max(1, ...p.items.map((v) => (typeof v === 'number' ? v : 0)), ...(p.fill ?? []))
  const pointersAt = (i: number) => (p.pointers ?? []).filter((x) => x.index === i).map((x) => x.name)
  const inRange = (i: number) => !!p.range && i >= p.range[0] && i <= p.range[1]
  const pointerOff = (p.pointers ?? []).filter((x) => x.index < 0 || x.index >= n)
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <div className="flex gap-1" style={{ maxWidth: n * 52 }}>
        {p.items.map((v, i) => {
          const mark = p.marks?.[i] ?? (inRange(i) ? 'window' : undefined)
          const ptrs = pointersAt(i)
          return (
            <div key={i} className="flex min-w-0 flex-1 flex-col items-center gap-1">
              {p.bars ? (
                <div className="relative flex h-28 w-full items-end justify-center">
                  {p.fill && p.fill[i] > (v as number) && (
                    <div
                      className="absolute right-0 left-0 bg-heat-3/35"
                      style={{ bottom: `${((v as number) / max) * 100}%`, height: `${((p.fill[i] - (v as number)) / max) * 100}%` }}
                    />
                  )}
                  <div
                    className={`relative w-7/10 rounded-t-chart border ${mark ? MARK[mark] : 'border-viz-edge bg-viz-edge'}`}
                    style={{ height: `${Math.max(2, ((v as number) / max) * 100)}%` }}
                  />
                </div>
              ) : null}
              <div
                className={`flex min-h-9 w-full items-center justify-center rounded-inner border py-0.5 text-center font-mono text-small leading-tight transition-colors ${mark ? MARK[mark] : NEUTRAL} ${
                  inRange(i) && p.marks?.[i] ? 'ring-1 ring-heat-3' : ''
                }`}
              >
                <span className="px-0.5 wrap-anywhere">{String(v)}</span>
              </div>
              {p.indices !== false && <span className="font-mono text-diagram text-text-faint">{i}</span>}
              <div className="flex min-h-4 flex-col items-center">
                {ptrs.map((name) => (
                  <span key={name} className="font-mono text-diagram-md leading-tight font-bold text-accent">
                    ↑{name}
                  </span>
                ))}
              </div>
            </div>
          )
        })}
      </div>
      {pointerOff.length > 0 && (
        <div className="mt-1 font-mono text-diagram-md text-text-muted">
          {pointerOff.map((x) => `${x.name} = ${x.index}`).join(' · ')} (outside the array)
        </div>
      )}
    </div>
  )
}

function MapView({ p }: { p: MapPanel }) {
  return (
    <div>
      <Label>{p.label}</Label>
      <div className="flex flex-wrap gap-1.5">
        {p.entries.length === 0 && <span className="font-mono text-micro font-normal text-text-faint">empty</span>}
        {p.entries.map(([k, v]) => {
          const m = p.marks?.[k]
          return (
            <span key={k} className={`rounded-inner border px-2 py-1 font-mono text-micro font-normal transition-colors ${m ? MARK[m] : NEUTRAL}`}>
              {k}
              {v !== undefined && v !== null && <span className="text-text-muted"> → </span>}
              {v}
            </span>
          )
        })}
      </div>
    </div>
  )
}

function StackView({ p }: { p: StackPanel }) {
  if (p.horizontal)
    return (
      <div>
        <Label>{p.label}</Label>
        <div className="flex flex-wrap items-center gap-1">
          <span className="mr-1 font-mono text-diagram text-text-faint">front</span>
          {p.items.length === 0 && <span className="font-mono text-micro font-normal text-text-faint">empty</span>}
          {p.items.map((v, i) => (
            <span key={i} className={`min-w-9 rounded-inner border px-2 py-1.5 text-center font-mono text-micro font-normal ${p.marks?.[i] ? MARK[p.marks[i]] : NEUTRAL}`}>
              {v}
            </span>
          ))}
          <span className="ml-1 font-mono text-diagram text-text-faint">back</span>
        </div>
      </div>
    )
  return (
    <div className="flex flex-col items-start">
      <Label>{p.label}</Label>
      <div className="flex min-h-10 w-24 flex-col-reverse gap-1 rounded-b-control border-x-2 border-b-2 border-border-strong p-1">
        {p.items.length === 0 && <span className="py-1 text-center font-mono text-micro font-normal text-text-faint">empty</span>}
        {p.items.map((v, i) => (
          <span key={i} className={`rounded-inner border px-2 py-1 text-center font-mono text-micro font-normal ${p.marks?.[i] ? MARK[p.marks[i]] : NEUTRAL}`}>
            {v}
          </span>
        ))}
      </div>
      {p.items.length > 0 && <span className="mt-0.5 font-mono text-diagram text-text-faint">top ↑ is last</span>}
    </div>
  )
}

function ListView({ p }: { p: ListPanel }) {
  const byId = new Map(p.nodes.map((n) => [n.id, n]))
  const order = p.order ?? p.nodes.map((n) => n.id)
  const ptrs = (id: string) => (p.pointers ?? []).filter((x) => x.node === id).map((x) => x.name)
  const nullPtrs = (p.pointers ?? []).filter((x) => x.node === null).map((x) => x.name)
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <div className="flex flex-wrap items-start gap-y-2">
        {order.map((id, idx) => {
          const n = byId.get(id)!
          const nextId = n.next ?? null
          const after = order[idx + 1]
          const before = order[idx - 1]
          const afterNode = after ? byId.get(after) : undefined
          // Connector to the right-hand neighbour: → if this points to it, ← if it points back, ⇄ both.
          const fwd = after !== undefined && nextId === after
          const back = afterNode?.next === id
          const connector = after === undefined ? '' : fwd && back ? '⇄' : fwd ? '→' : back ? '←' : ' '
          // A next pointer that isn't drawn by a neighbouring connector gets a small label.
          const drawn = fwd || (before !== undefined && before === nextId)
          const m = p.marks?.[id]
          return (
            <div key={id} className="flex items-start">
              <div className="flex flex-col items-center gap-0.5">
                <span className={`flex h-9 min-w-9 items-center justify-center rounded-inner border px-2 font-mono text-small ${m ? MARK[m] : NEUTRAL}`}>
                  {n.val}
                </span>
                {!drawn && (
                  <span className="font-mono text-diagram leading-tight text-text-muted">
                    next: {nextId === null ? '∅' : (byId.get(nextId)?.val ?? '?')}
                  </span>
                )}
                <div className="flex min-h-4 flex-col items-center">
                  {ptrs(id).map((name) => (
                    <span key={name} className="font-mono text-diagram-md leading-tight font-bold text-accent">
                      ↑{name}
                    </span>
                  ))}
                </div>
              </div>
              {connector && <span className="mt-2 w-5 text-center font-mono text-small text-text-muted">{connector}</span>}
            </div>
          )
        })}
        {nullPtrs.length > 0 && (
          <span className="mt-2 ml-1 font-mono text-diagram-md font-bold text-accent">{nullPtrs.join(', ')} = null</span>
        )}
      </div>
    </div>
  )
}

function TreeView({ p }: { p: TreePanel }) {
  const byId = new Map(p.nodes.map((n) => [n.id, n]))
  const pos = new Map<string, { x: number; y: number }>()
  let counter = 0
  let maxDepth = 0
  const nary = p.nodes.some((n) => n.children)
  // Binary: x = in-order position. N-ary: leaves take the next slot, parents sit over their children.
  const walk = (id: string | null | undefined, depth: number): number | undefined => {
    if (!id || !byId.has(id)) return undefined
    const n = byId.get(id)!
    maxDepth = Math.max(maxDepth, depth)
    if (nary) {
      const xs = (n.children ?? []).map((c) => walk(c, depth + 1)).filter((x): x is number => x !== undefined)
      const x = xs.length ? (xs[0] + xs[xs.length - 1]) / 2 : counter++
      pos.set(id, { x, y: depth })
      return x
    }
    walk(n.left, depth + 1)
    const x = counter++
    pos.set(id, { x, y: depth })
    walk(n.right, depth + 1)
    return x
  }
  walk(p.root, 0)
  const W = 40
  const H = 52
  const width = Math.max(1, counter) * W
  const height = (maxDepth + 1) * H + 14
  const cx = (id: string) => pos.get(id)!.x * W + W / 2
  const cy = (id: string) => pos.get(id)!.y * H + 20
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      {p.root === null ? (
        <span className="font-mono text-micro font-normal text-text-faint">empty tree</span>
      ) : (
        <svg viewBox={`0 0 ${width} ${height}`} className="mx-auto block h-auto w-full" style={{ maxWidth: width * 1.25, maxHeight: 260 }} role="img" aria-label="Tree">
          {[...pos.keys()].map((id) => {
            const n = byId.get(id)!
            return (n.children ?? [n.left, n.right])
              .filter((c): c is string => !!c && pos.has(c))
              .map((c) => <line key={`${id}-${c}`} x1={cx(id)} y1={cy(id)} x2={cx(c)} y2={cy(c)} stroke="var(--color-viz-edge)" strokeWidth={1.5} />)
          })}
          {[...pos.keys()].map((id) => {
            const [fill, stroke, text] = SVG_FILL[p.marks?.[id] ?? 'none']
            const val = byId.get(id)!.val
            return (
              <g key={id}>
                <circle cx={cx(id)} cy={cy(id)} r={14} fill={fill} stroke={stroke} strokeWidth={1.5} />
                <text x={cx(id)} y={cy(id) + 4} textAnchor="middle" className={val.length > 2 ? 'text-diagram-sm' : 'text-diagram-md'} fontFamily="JetBrains Mono Variable, monospace" fill={text}>
                  {val}
                </text>
                {p.notes?.[id] && (
                  <text x={cx(id)} y={cy(id) + 27} textAnchor="middle" className="text-diagram-xs" fontFamily="JetBrains Mono Variable, monospace" fill="var(--color-accent)">
                    {p.notes[id]}
                  </text>
                )}
              </g>
            )
          })}
        </svg>
      )}
    </div>
  )
}

function GridView({ p }: { p: GridPanel }) {
  const cols = p.cells[0]?.length ?? 0
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <div className="grid w-full gap-1" style={{ gridTemplateColumns: `repeat(${cols}, minmax(0, 2.25rem))` }}>
        {p.cells.flatMap((row, r) =>
          row.map((v, c) => {
            const m = p.marks?.[`${r},${c}`]
            return (
              <span key={`${r},${c}`} className={`flex aspect-square min-w-0 items-center justify-center rounded-inner border font-mono text-micro font-normal ${m ? MARK[m] : NEUTRAL}`}>
                {String(v)}
              </span>
            )
          }),
        )}
      </div>
    </div>
  )
}

const EDGE: Record<Mark | 'none', string> = {
  none: 'var(--color-viz-edge)',
  active: 'var(--color-accent)',
  compare: 'var(--color-warning)',
  good: 'var(--color-success)',
  found: 'var(--color-success)',
  bad: 'var(--color-danger)',
  done: 'var(--color-text-faint)',
  muted: 'var(--color-border)',
  window: 'var(--color-heat-3)',
}

function GraphView({ p }: { p: GraphPanel }) {
  const xs = p.nodes.map((n) => n.x)
  const ys = p.nodes.map((n) => n.y)
  const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys)
  const S = 64
  const pad = 26
  const width = (maxX - minX) * S + pad * 2
  const height = (maxY - minY) * S + pad * 2 + 10
  const pos = new Map(p.nodes.map((n) => [n.id, { x: (n.x - minX) * S + pad, y: (n.y - minY) * S + pad }]))
  const r = 15
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <svg viewBox={`0 0 ${width} ${height}`} className="mx-auto block h-auto w-full" style={{ maxWidth: width * 1.3, maxHeight: 300 }} role="img" aria-label="Graph">
        <defs>
          {Object.entries(EDGE).map(([k, c]) => (
            <marker key={k} id={`arrow-${k}`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M0,0 L10,5 L0,10 z" fill={c} />
            </marker>
          ))}
        </defs>
        {p.edges.map((e) => {
          const a = pos.get(e.from), b = pos.get(e.to)
          if (!a || !b) return null
          const m = p.edgeMarks?.[`${e.from}-${e.to}`] ?? p.edgeMarks?.[`${e.to}-${e.from}`]
          const color = EDGE[m ?? 'none']
          const dx = b.x - a.x, dy = b.y - a.y
          const len = Math.hypot(dx, dy) || 1
          const x1 = a.x + (dx / len) * r, y1 = a.y + (dy / len) * r
          const x2 = b.x - (dx / len) * (r + (p.directed ? 2 : 0)), y2 = b.y - (dy / len) * (r + (p.directed ? 2 : 0))
          return (
            <g key={`${e.from}-${e.to}`}>
              <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={color} strokeWidth={m ? 2.4 : 1.5} markerEnd={p.directed ? `url(#arrow-${m ?? 'none'})` : undefined} />
              {e.w !== undefined && (
                <text x={(a.x + b.x) / 2 + (dy / len) * 8} y={(a.y + b.y) / 2 - (dx / len) * 8 + 3} textAnchor="middle" className="text-diagram" fontFamily="JetBrains Mono Variable, monospace" fill="var(--color-warning)">
                  {e.w}
                </text>
              )}
            </g>
          )
        })}
        {p.nodes.map((n) => {
          const q = pos.get(n.id)!
          const [fill, stroke, text] = SVG_FILL[p.marks?.[n.id] ?? 'none']
          return (
            <g key={n.id}>
              <circle cx={q.x} cy={q.y} r={r} fill={fill} stroke={stroke} strokeWidth={1.5} />
              <text x={q.x} y={q.y + 4} textAnchor="middle" fontSize={n.label.length > 2 ? 9 : 11} fontFamily="JetBrains Mono Variable, monospace" fill={text}>
                {n.label}
              </text>
              {p.notes?.[n.id] && (
                <text x={q.x} y={q.y + r + 11} textAnchor="middle" className="text-diagram-sm" fontFamily="JetBrains Mono Variable, monospace" fill="var(--color-accent)">
                  {p.notes[n.id]}
                </text>
              )}
            </g>
          )
        })}
      </svg>
    </div>
  )
}

function IntervalsView({ p }: { p: IntervalsPanel }) {
  const lo = Math.min(...p.items.map((i) => i.start), p.cursor ?? Infinity)
  const hi = Math.max(...p.items.map((i) => i.end), p.cursor ?? -Infinity)
  const span = Math.max(1, hi - lo)
  const pct = (v: number) => ((v - lo) / span) * 100
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <div className="relative flex flex-col gap-1.5 pt-1">
        {p.cursor !== undefined && (
          <div className="absolute top-0 bottom-5 z-10 w-px bg-warning" style={{ left: `${pct(p.cursor)}%` }}>
            <span className="absolute -top-0.5 left-1 font-mono text-diagram text-warning">{p.cursor}</span>
          </div>
        )}
        {p.items.length === 0 && <span className="font-mono text-micro font-normal text-text-faint">none</span>}
        {p.items.map((it, i) => {
          const m = p.marks?.[i]
          return (
            <div key={i} className="relative h-6">
              <div
                className={`absolute flex h-6 items-center justify-center rounded-inner border px-1 font-mono text-diagram whitespace-nowrap ${m ? MARK[m] : NEUTRAL}`}
                style={{ left: `${pct(it.start)}%`, width: `max(${pct(it.end) - pct(it.start)}%, 1.5rem)` }}
              >
                {it.label ?? `${it.start}–${it.end}`}
              </div>
            </div>
          )
        })}
        <div className="flex justify-between border-t border-border-strong pt-0.5 font-mono text-diagram text-text-faint">
          <span>{lo}</span>
          <span>{hi}</span>
        </div>
      </div>
    </div>
  )
}

/** Server colours on the hash ring (A, B, C, D, E). */
const PALETTE = ['var(--color-accent)', 'var(--color-success)', 'var(--color-warning)', 'var(--color-danger)', 'var(--color-viz-violet)']
const MONO = 'JetBrains Mono Variable, monospace'

function RingView({ p }: { p: RingPanel }) {
  const W = 300
  const cx = W / 2
  const cy = W / 2
  const R = 100
  const at = (deg: number, r = R) => {
    const t = (deg / 360) * Math.PI * 2
    return { x: cx + r * Math.sin(t), y: cy - r * Math.cos(t) }
  }
  const arcPath = (from: number, to: number, r = R) => {
    const sweep = (((to - from) % 360) + 360) % 360 || 360
    const a = at(from, r)
    const b = at(from + sweep - 0.01, r)
    return `M ${a.x} ${a.y} A ${r} ${r} 0 ${sweep > 180 ? 1 : 0} 1 ${b.x} ${b.y}`
  }
  const servers = p.points.filter((q) => q.type === 'server')
  const keys = p.points.filter((q) => q.type === 'key')
  // Each live server owns the arc from the previous live server (clockwise) up to itself.
  const live = [...servers].sort((a, b) => a.pos - b.pos)
  const owned = live.map((sv, i) => ({ sv, from: live[(i - 1 + live.length) % live.length].pos, to: sv.pos }))
  const colorOf = (sv: RingPanel['points'][number]) => PALETTE[(sv.color ?? 0) % PALETTE.length]
  // Stagger labels of keys that sit close together so they never overlap.
  const labelR = new Map<string, number>()
  const sortedKeys = [...keys].sort((a, b) => a.pos - b.pos)
  sortedKeys.forEach((k, i) => {
    const prev = sortedKeys[i - 1]
    const inner = R - 20
    let r = inner
    if (prev && labelR.get(prev.id) === inner) {
      // Only move inward when the two labels would actually touch.
      const a = at(k.pos, inner), b = at(prev.pos, inner)
      // Labels are about 20 × 10 px: they collide only if their boxes overlap.
      if (Math.abs(a.x - b.x) < 22 && Math.abs(a.y - b.y) < 12) r = R - 36
    }
    labelR.set(k.id, r)
  })
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <svg viewBox={`0 0 ${W} ${W}`} className="mx-auto block h-auto w-full" style={{ maxWidth: 340 }} role="img" aria-label="Hash ring">
        <circle cx={cx} cy={cy} r={R} fill="none" stroke="var(--color-border-strong)" strokeWidth={6} />
        {owned.map(({ sv, from, to }) =>
          live.length === 1 ? (
            <circle key={sv.id} cx={cx} cy={cy} r={R} fill="none" stroke={colorOf(sv)} strokeWidth={6} />
          ) : (
            <path key={sv.id} d={arcPath(from, to)} fill="none" stroke={colorOf(sv)} strokeWidth={6} />
          ),
        )}
        {(p.arcs ?? []).map((a, i) => (
          <path key={i} d={arcPath(a.from, a.to, R + 11)} fill="none" stroke={EDGE[a.mark]} strokeOpacity={0.9} strokeWidth={3} strokeLinecap="round" />
        ))}
        {keys.map((k) => {
          const q = at(k.pos)
          const lab = at(k.pos, labelR.get(k.id) ?? R - 20)
          const m = p.marks?.[k.id]
          return (
            <g key={k.id}>
              {m && <circle cx={q.x} cy={q.y} r={8.5} fill="none" stroke={EDGE[m]} strokeWidth={2} />}
              <circle cx={q.x} cy={q.y} r={3.8} fill="var(--color-text)" stroke="var(--color-bg)" strokeWidth={1.2} />
              <text x={lab.x} y={lab.y + 3} textAnchor="middle" className="text-diagram-sm" fontFamily={MONO} fill={m ? 'var(--color-text)' : 'var(--color-text-muted)'}>
                {k.label}
              </text>
            </g>
          )
        })}
        {servers.map((sv) => {
          const q = at(sv.pos)
          const lab = at(sv.pos, R + 26)
          const m = p.marks?.[sv.id]
          const color = colorOf(sv)
          return (
            <g key={sv.id}>
              {m && <circle cx={q.x} cy={q.y} r={11.5} fill="none" stroke={EDGE[m]} strokeWidth={2} />}
              <circle cx={q.x} cy={q.y} r={7} fill={color} stroke="var(--color-text)" strokeWidth={1.6} />
              <text x={lab.x} y={lab.y + 4} textAnchor="middle" className="text-diagram-md" fontWeight={700} fontFamily={MONO} fill={color}>
                {sv.label}
              </text>
              {p.notes?.[sv.id] && (
                <text x={lab.x} y={lab.y + 15} textAnchor="middle" className="text-diagram-xs" fontFamily={MONO} fill="var(--color-text-muted)">
                  {p.notes[sv.id]}
                </text>
              )}
            </g>
          )
        })}
      </svg>
      <div className="mt-1 flex flex-wrap justify-center gap-x-4 gap-y-1 text-diagram-md text-text-muted">
        <span className="flex items-center gap-1.5"><span className="inline-block h-2.5 w-2.5 rounded-full border border-text bg-accent" />server</span>
        <span className="flex items-center gap-1.5"><span className="inline-block h-1 w-4 rounded-full bg-accent" />keys it owns</span>
        <span className="flex items-center gap-1.5"><span className="inline-block h-2 w-2 rounded-full bg-text" />key</span>
        <span>clockwise →</span>
      </div>
    </div>
  )
}

type FlowNode = FlowPanel['nodes'][number] & { w: number; h: number }
type FlowHop = FlowPanel['hops'][number]

const FLOW = {
  cur: { stroke: 'var(--color-accent)', width: 2.4 },
  done: { stroke: 'var(--color-viz-done)', width: 1.6 },
  future: { stroke: 'var(--color-viz-future)', width: 1.2 },
}

function FlowView({ p }: { p: FlowPanel }) {
  const nodes = new Map<string, FlowNode>(p.nodes.map((n) => [n.id, { ...n, w: n.w ?? 104, h: n.h ?? 40 }]))
  const state = (n: number) => (n === p.current ? 'cur' : n < p.current ? 'done' : 'future') as keyof typeof FLOW
  const involved = new Set(p.hops.filter((h) => h.n === p.current).flatMap((h) => [h.from, h.to]))

  // Hops between the same two boxes get parallel lanes so they never overlap.
  const pairs = new Map<string, FlowHop[]>()
  for (const h of p.hops) {
    if (h.from === h.to || h.points) continue
    const k = [h.from, h.to].sort().join('|')
    pairs.set(k, [...(pairs.get(k) ?? []), h])
  }
  const border = (nd: FlowNode, dx: number, dy: number) => Math.min(nd.w / 2 / Math.max(Math.abs(dx), 1e-6), nd.h / 2 / Math.max(Math.abs(dy), 1e-6))

  const arrows = [...pairs.entries()].flatMap(([k, hs]) => {
    const [ia, ib] = k.split('|')
    const A = nodes.get(ia)!, B = nodes.get(ib)!
    const len = Math.hypot(B.x - A.x, B.y - A.y) || 1
    const nx = -(B.y - A.y) / len, ny = (B.x - A.x) / len
    const gap = hs.length <= 2 ? 16 : 22
    return [...hs].sort((a, b) => a.n - b.n).map((h, i) => {
      const o = (i - (hs.length - 1) / 2) * gap
      const F = nodes.get(h.from)!, T = nodes.get(h.to)!
      const sx = F.x + nx * o, sy = F.y + ny * o, ex = T.x + nx * o, ey = T.y + ny * o
      const L = Math.hypot(ex - sx, ey - sy) || 1
      const dx = (ex - sx) / L, dy = (ey - sy) / L
      const t0 = border(F, dx, dy) + 3, t1 = border(T, dx, dy) + 3
      const side = o !== 0 ? Math.sign(o) : h.side ?? 1
      const x1 = sx + dx * t0, y1 = sy + dy * t0, x2 = ex - dx * t1, y2 = ey - dy * t1
      const off = Math.abs(o) + 16
      return { h, x1, y1, x2, y2, px: nx * side * off, py: ny * side * off, bx: 0, by: 0 }
    })
  })
  // Hand-routed hops: badge beside the middle of the longest segment.
  for (const h of p.hops) {
    if (!h.points || h.points.length < 2) continue
    const pts = h.points
    let best = 0
    for (let i = 1; i < pts.length - 1; i++)
      if (Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) > Math.hypot(pts[best + 1][0] - pts[best][0], pts[best + 1][1] - pts[best][1])) best = i
    const [ax, ay] = pts[best], [bx2, by2] = pts[best + 1]
    const L = Math.hypot(bx2 - ax, by2 - ay) || 1
    const side = h.side ?? 1
    arrows.push({ h, x1: ax, y1: ay, x2: bx2, y2: by2, px: (-(by2 - ay) / L) * side * 16, py: ((bx2 - ax) / L) * side * 16, bx: 0, by: 0 })
  }
  // Number badges sit beside their arrow; slide along it if another badge is already there.
  const placed: { x: number; y: number }[] = []
  for (const a of [...arrows].sort((u, v) => u.h.n - v.h.n)) {
    for (const t of [0.5, 0.38, 0.62, 0.28, 0.72]) {
      const x = a.x1 + (a.x2 - a.x1) * t + a.px, y = a.y1 + (a.y2 - a.y1) * t + a.py
      a.bx = x
      a.by = y
      if (placed.every((q) => Math.hypot(q.x - x, q.y - y) > 22)) break
    }
    placed.push({ x: a.bx, y: a.by })
  }
  const links = (p.links ?? []).map((l) => {
    if (l.points) return { l, d: 'M ' + l.points.map(([x, y]) => `${x} ${y}`).join(' L ') }
    const F = nodes.get(l.from)!, T = nodes.get(l.to)!
    const L = Math.hypot(T.x - F.x, T.y - F.y) || 1
    const dx = (T.x - F.x) / L, dy = (T.y - F.y) / L
    const t0 = border(F, dx, dy) + 2, t1 = border(T, dx, dy) + 2
    return { l, d: `M ${F.x + dx * t0} ${F.y + dy * t0} L ${T.x - dx * t1} ${T.y - dy * t1}` }
  })
  const order = { future: 0, done: 1, cur: 2 }
  arrows.sort((a, b) => order[state(a.h.n)] - order[state(b.h.n)])
  const chips = p.hops.filter((h) => h.from === h.to && h.n <= p.current)
  const hasReply = p.hops.some((h) => h.reply)

  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <svg viewBox={`0 0 ${p.width} ${p.height}`} className="mx-auto block h-auto w-full" style={{ maxWidth: p.width * 1.3 }} role="img" aria-label="Architecture diagram">
        <defs>
          {Object.entries(FLOW).map(([k, v]) => (
            <marker key={k} id={`flow-${k}`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth={k === 'cur' ? 10 : 8} markerHeight={k === 'cur' ? 10 : 8} markerUnits="userSpaceOnUse" orient="auto-start-reverse">
              <path d="M0,0 L10,5 L0,10 z" fill={v.stroke} />
            </marker>
          ))}
        </defs>
        {links.map(({ l, d }, i) => (
          <path key={`l${i}`} d={d} fill="none" stroke="var(--color-viz-edge-strong)" strokeWidth={1.6} strokeDasharray={l.dashed ? '4 3' : undefined} />
        ))}
        {arrows.map((a) => {
          const st = state(a.h.n)
          const common = { stroke: FLOW[st].stroke, strokeWidth: FLOW[st].width, strokeDasharray: a.h.reply ? '5 4' : undefined, markerEnd: `url(#flow-${st})`, fill: 'none' }
          return a.h.points ? (
            <polyline key={`l${a.h.n}`} points={a.h.points.map((q) => q.join(',')).join(' ')} strokeLinejoin="round" {...common} />
          ) : (
            <line key={`l${a.h.n}`} x1={a.x1} y1={a.y1} x2={a.x2} y2={a.y2} {...common} />
          )
        })}
        {[...nodes.values()].map((n) => {
          const [fill, stroke, textColor] = SVG_FILL[p.marks?.[n.id] ?? (involved.has(n.id) ? 'active' : 'none')]
          const x = n.x - n.w / 2, y = n.y - n.h / 2
          return (
            <g key={n.id}>
              {n.shape === 'db' ? (
                <>
                  <path d={`M ${x} ${y + 6} v ${n.h - 12} a ${n.w / 2} 6 0 0 0 ${n.w} 0 v ${-(n.h - 12)}`} fill={fill} stroke={stroke} strokeWidth={1.5} />
                  <ellipse cx={n.x} cy={y + 6} rx={n.w / 2} ry={6} fill={fill} stroke={stroke} strokeWidth={1.5} />
                </>
              ) : (
                <rect x={x} y={y} width={n.w} height={n.h} rx={n.shape === 'client' ? n.h / 2 : 9} fill={fill} stroke={stroke} strokeWidth={1.5} strokeDasharray={n.shape === 'cache' ? '5 3' : undefined} />
              )}
              <text x={n.x} y={n.y + (n.shape === 'db' ? 7 : 4)} textAnchor="middle" className="text-diagram-lg" fontWeight={600} fontFamily="Inter Variable, sans-serif" fill={textColor}>
                {n.label}
              </text>
            </g>
          )
        })}
        {arrows
          .filter((a) => a.h.n <= p.current)
          .map((a) => {
            const cur = a.h.n === p.current
            return (
              <g key={`b${a.h.n}`}>
                <circle cx={a.bx} cy={a.by} r={9} fill={cur ? 'var(--color-accent)' : 'var(--color-surface-2)'} stroke={cur ? 'var(--color-accent)' : 'var(--color-viz-edge-strong)'} strokeWidth={1.2} />
                <text x={a.bx} y={a.by + 3.4} textAnchor="middle" className="text-diagram" fontWeight={700} fontFamily={MONO} fill={cur ? 'var(--color-bg)' : 'var(--color-text-2)'}>
                  {a.h.n}
                </text>
              </g>
            )
          })}
        {chips.map((h) => {
          const n = nodes.get(h.from)!
          const label = `${h.n} · ${h.note ?? ''}`
          const w = label.length * 6.4 + 16
          const cur = h.n === p.current
          // Several chips on one box stack downwards in hop order.
          const k = chips.filter((c) => c.from === h.from && c.n < h.n).length
          const top = n.y + n.h / 2 + 7 + k * 23
          return (
            <g key={`c${h.n}`}>
              <rect x={n.x - n.w / 2} y={top} width={w} height={19} rx={9.5} fill={cur ? 'var(--color-accent)' : 'var(--color-surface-2)'} stroke={cur ? 'var(--color-accent)' : 'var(--color-viz-edge-strong)'} strokeWidth={1.2} />
              <text x={n.x - n.w / 2 + w / 2} y={top + 13} textAnchor="middle" className="text-diagram" fontWeight={700} fontFamily={MONO} fill={cur ? 'var(--color-bg)' : 'var(--color-text-2)'}>
                {label}
              </text>
            </g>
          )
        })}
      </svg>
      {hasReply && (
        <div className="mt-1 flex justify-center gap-4 text-diagram-md text-text-muted">
          <span className="flex items-center gap-1.5"><span className="inline-block w-5 border-t-2 border-text-muted" />request</span>
          <span className="flex items-center gap-1.5"><span className="inline-block w-5 border-t-2 border-dashed border-text-muted" />reply</span>
        </div>
      )}
    </div>
  )
}

const CLASS_HEAD = 22
const CLASS_LINE = 14

/** Height of a class box: the name row, then fields and methods (each a line), with padding. */
function classHeight(c: ClassPanel['classes'][number]) {
  const lines = (c.fields?.length ?? 0) + (c.methods?.length ?? 0)
  return headOf(c) + (lines ? lines * CLASS_LINE + 10 : 0) + (c.fields?.length && c.methods?.length ? 4 : 0)
}
/** The name row; a stereotype («interface») sits on its own small line above the name. */
const headOf = (c: ClassPanel['classes'][number]) => (c.stereo ? CLASS_HEAD + 12 : CLASS_HEAD)

function ClassView({ p }: { p: ClassPanel }) {
  const boxes = new Map(p.classes.map((c) => [c.id, { ...c, h: classHeight(c) }]))
  // Where a straight line from a box's centre towards (dx, dy) leaves the box.
  const exit = (b: { x: number; y: number; w: number; h: number }, dx: number, dy: number) => {
    const cx = b.x + b.w / 2, cy = b.y + b.h / 2
    const t = Math.min(b.w / 2 / Math.max(Math.abs(dx), 1e-6), b.h / 2 / Math.max(Math.abs(dy), 1e-6))
    return [cx + dx * t, cy + dy * t] as [number, number]
  }
  const lines = p.relations.map((r, i) => {
    let pts = r.points
    if (!pts) {
      const F = boxes.get(r.from)!, T = boxes.get(r.to)!
      const dx = T.x + T.w / 2 - (F.x + F.w / 2), dy = T.y + T.h / 2 - (F.y + F.h / 2)
      const L = Math.hypot(dx, dy) || 1
      pts = [exit(F, dx / L, dy / L), exit(T, -dx / L, -dy / L)]
    }
    return { r, pts, key: i }
  })
  const stroke = 'var(--color-viz-edge-strong)'
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <svg viewBox={`0 0 ${p.width} ${p.height}`} className="mx-auto block h-auto w-full" style={{ maxWidth: p.width * 1.3 }} role="img" aria-label="Class diagram">
        <defs>
          <marker id="uml-tri" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto-start-reverse">
            <path d="M1,1 L11,6 L1,11 z" fill="var(--color-surface)" stroke={stroke} strokeWidth="1.2" />
          </marker>
          <marker id="uml-dia" viewBox="0 0 14 10" refX="13" refY="5" markerWidth="14" markerHeight="10" markerUnits="userSpaceOnUse" orient="auto-start-reverse">
            <path d="M1,5 L7,1 L13,5 L7,9 z" fill={stroke} />
          </marker>
          <marker id="uml-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse">
            <path d="M1,1 L9,5 L1,9" fill="none" stroke={stroke} strokeWidth="1.4" />
          </marker>
        </defs>
        {lines.map(({ r, pts, key }) => {
          const tri = r.kind === 'extends' || r.kind === 'implements'
          const mid = pts[Math.floor((pts.length - 1) / 2)], next = pts[Math.floor((pts.length - 1) / 2) + 1]
          return (
            <g key={key}>
              <polyline
                points={pts.map((q) => q.join(',')).join(' ')}
                fill="none"
                stroke={stroke}
                strokeWidth={1.4}
                strokeLinejoin="round"
                strokeDasharray={r.kind === 'implements' || r.kind === 'uses' ? '5 4' : undefined}
                markerEnd={tri ? 'url(#uml-tri)' : r.kind === 'uses' ? 'url(#uml-arrow)' : undefined}
                markerStart={r.kind === 'has' ? 'url(#uml-dia)' : undefined}
              />
              {r.label && (
                <text x={(mid[0] + next[0]) / 2 + 4} y={(mid[1] + next[1]) / 2 - 4} className="text-diagram" fontFamily={MONO} fill="var(--color-text-muted)">
                  {r.label}
                </text>
              )}
            </g>
          )
        })}
        {[...boxes.values()].map((c) => {
          const [fill, border, textColor] = SVG_FILL[p.marks?.[c.id] ?? 'none']
          const body = [...(c.fields ?? []), ...(c.methods ?? [])]
          return (
            <g key={c.id}>
              <rect x={c.x} y={c.y} width={c.w} height={c.h} rx={7} fill={fill} stroke={border} strokeWidth={1.4} />
              {c.stereo && (
                <text x={c.x + 8} y={c.y + 13} className="text-diagram" fontFamily="Inter Variable, sans-serif" fill="var(--color-text-muted)">
                  «{c.stereo}»
                </text>
              )}
              <text x={c.x + 8} y={c.y + headOf(c) - 7} className="text-diagram-lg" fontWeight={600} fontStyle={c.stereo === 'abstract' || c.stereo === 'interface' ? 'italic' : undefined} fontFamily="Inter Variable, sans-serif" fill={textColor}>
                {c.name}
              </text>
              {body.length > 0 && <line x1={c.x} x2={c.x + c.w} y1={c.y + headOf(c)} y2={c.y + headOf(c)} stroke={border} strokeWidth={1} />}
              {body.map((t, i) => {
                const gap = c.fields?.length && i >= c.fields.length ? 4 : 0
                return (
                  <text key={i} x={c.x + 8} y={c.y + headOf(c) + 15 + i * CLASS_LINE + gap} className="text-diagram" fontFamily={MONO} fill="var(--color-text-2)">
                    {t}
                  </text>
                )
              })}
            </g>
          )
        })}
      </svg>
      <div className="mt-1 flex flex-wrap justify-center gap-x-4 gap-y-1 text-diagram-md text-text-muted">
        <span>△ is a</span>
        <span>◆ has a</span>
        <span>⇢ uses</span>
      </div>
    </div>
  )
}

export function PanelView({ panel }: { panel: Panel }) {
  switch (panel.kind) {
    case 'classes':
      return <ClassView p={panel} />
    case 'array':
      return <ArrayView p={panel} />
    case 'map':
      return <MapView p={panel} />
    case 'stack':
      return <StackView p={panel} />
    case 'list':
      return <ListView p={panel} />
    case 'tree':
      return <TreeView p={panel} />
    case 'grid':
      return <GridView p={panel} />
    case 'graph':
      return <GraphView p={panel} />
    case 'intervals':
      return <IntervalsView p={panel} />
    case 'ring':
      return <RingView p={panel} />
    case 'flow':
      return <FlowView p={panel} />
    case 'text':
      return (
        <div>
          <Label>{panel.label}</Label>
          <div className="font-mono text-small break-words text-text">{panel.text}</div>
        </div>
      )
  }
}

/** Step-through player: Back / Play / Next, a caption per step and the variables at that moment. */
export default function Player({ visual, picker, title = 'Walkthrough' }: { visual: Visual; picker?: ReactNode; title?: string }) {
  const [i, setI] = useState(0)
  const [playing, setPlaying] = useState(false)
  const n = visual.steps.length
  const step = visual.steps[Math.min(i, n - 1)]

  // Playback stops by itself on the last step (derived, so no state update inside the effect).
  const running = playing && i < n - 1
  useEffect(() => {
    if (!running) return
    const t = setTimeout(() => setI((x) => Math.min(n - 1, x + 1)), 1400)
    return () => clearTimeout(t)
  }, [running, i, n])

  const go = (d: number) => {
    setPlaying(false)
    setI((x) => Math.max(0, Math.min(n - 1, x + d)))
  }

  return (
    <div
      className="flex min-w-0 flex-col gap-4 rounded-card border border-border bg-surface p-4 outline-none md:p-5"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'ArrowRight') {
          e.preventDefault()
          go(1)
        } else if (e.key === 'ArrowLeft') {
          e.preventDefault()
          go(-1)
        }
      }}
      aria-label="Visual walkthrough. Use the left and right arrow keys to step."
    >
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
        <span className="text-small font-semibold text-text-muted">{title}</span>
        <span className="min-w-0 font-mono text-micro font-normal text-text-muted wrap-anywhere">{visual.input}</span>
      </div>
      {picker}

      <div className="flex min-h-30 flex-col gap-4 overflow-x-auto">
        {step.panels.map((p, k) => (
          <PanelView key={k} panel={p} />
        ))}
      </div>

      {step.vars && Object.keys(step.vars).length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {Object.entries(step.vars).map(([k, v]) => (
            <span key={k} className="rounded-inner bg-surface-2 px-2 py-1 font-mono text-micro font-normal text-text-2">
              <span className="text-text-muted">{k} = </span>
              {String(v)}
            </span>
          ))}
        </div>
      )}

      <p className="m-0 min-h-12 rounded-control bg-inset px-3 py-3 text-body text-text" aria-live="polite">
        {step.caption}
      </p>

      {/* A single-step picture (a class diagram) has nothing to play. */}
      {n > 1 && (
      <>
      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={() => go(-1)}
          disabled={i === 0}
          aria-label="Previous step"
          className="flex h-11 w-12 items-center justify-center rounded-control border border-border-strong text-text-2 hover:bg-surface-2 disabled:opacity-30"
        >
          <IconBack size={18} />
        </button>
        <button
          type="button"
          onClick={() => {
            if (i >= n - 1) {
              setI(0)
              setPlaying(true)
            } else setPlaying(!running)
          }}
          className="flex h-11 flex-1 items-center justify-center gap-2 rounded-control bg-accent text-small font-bold text-bg transition hover:brightness-110"
        >
          {running ? (
            'Pause'
          ) : (
            <>
              <IconPlay size={16} /> {i >= n - 1 ? 'Replay' : i === 0 ? 'Play' : 'Resume'}
            </>
          )}
        </button>
        <button
          type="button"
          onClick={() => go(1)}
          disabled={i >= n - 1}
          aria-label="Next step"
          className="flex h-11 w-12 items-center justify-center rounded-control border border-border-strong text-text-2 hover:bg-surface-2 disabled:opacity-30"
        >
          <IconChevron size={18} />
        </button>
        <span className="w-14 text-right text-small text-text-muted tabular-nums">
          {i + 1}/{n}
        </span>
      </div>
      <input
        type="range"
        min={0}
        max={n - 1}
        value={i}
        onChange={(e) => {
          setPlaying(false)
          setI(Number(e.target.value))
        }}
        aria-label="Step"
        className="w-full accent-accent"
      />
      </>
      )}
    </div>
  )
}
