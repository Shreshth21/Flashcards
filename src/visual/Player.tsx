import { useEffect, useState, type ReactNode } from 'react'
import { IconBack, IconChevron, IconPlay } from '../components/icons'
import type { ArrayPanel, BoxesPanel, GraphPanel, RingPanel, GridPanel, IntervalsPanel, ListPanel, MapPanel, Mark, Panel, StackPanel, TreePanel, Visual } from './types'

const MARK: Record<Mark, string> = {
  active: 'border-accent bg-[#24305a] text-ink',
  compare: 'border-medium bg-[#3a2e14] text-[#F6CF8A]',
  good: 'border-easy bg-[#143326] text-[#9FE6C6]',
  found: 'border-easy bg-easy text-bg font-bold',
  bad: 'border-hard bg-[#3a1a1c] text-[#FFB3B5]',
  done: 'border-line-2 bg-surface-2 text-muted',
  muted: 'border-line bg-transparent text-muted opacity-40',
  window: 'border-[#4E66C2] bg-accent-soft text-ink',
}
const NEUTRAL = 'border-line-2 bg-bg text-ink-2'

const SVG_FILL: Record<Mark | 'none', [string, string, string]> = {
  // [fill, stroke, text]
  none: ['#0F1115', '#2A2F3A', '#C9CEDA'],
  active: ['#24305a', '#8FA6FF', '#E8EAF0'],
  compare: ['#3a2e14', '#F0B45A', '#F6CF8A'],
  good: ['#143326', '#5CD6A8', '#9FE6C6'],
  found: ['#5CD6A8', '#5CD6A8', '#0F1115'],
  bad: ['#3a1a1c', '#FF8A8D', '#FFB3B5'],
  done: ['#1F2430', '#2A2F3A', '#9AA1B2'],
  muted: ['#0F1115', '#242833', '#5a6070'],
  window: ['#1E2540', '#4E66C2', '#E8EAF0'],
}

function Label({ children }: { children: string }) {
  return <div className="mb-1.5 text-[11px] font-semibold tracking-[0.06em] text-muted uppercase">{children}</div>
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
                      className="absolute right-0 left-0 bg-[#4E66C2]/35"
                      style={{ bottom: `${((v as number) / max) * 100}%`, height: `${((p.fill[i] - (v as number)) / max) * 100}%` }}
                    />
                  )}
                  <div
                    className={`relative w-[70%] rounded-t-[4px] border ${mark ? MARK[mark] : 'border-[#3A404D] bg-[#3A404D]'}`}
                    style={{ height: `${Math.max(2, ((v as number) / max) * 100)}%` }}
                  />
                </div>
              ) : null}
              <div
                className={`flex min-h-9 w-full items-center justify-center rounded-lg border py-0.5 text-center font-mono text-[13px] leading-tight transition-colors ${mark ? MARK[mark] : NEUTRAL} ${
                  inRange(i) && p.marks?.[i] ? 'ring-1 ring-[#4E66C2]' : ''
                }`}
              >
                <span className="px-0.5 [overflow-wrap:anywhere]">{String(v)}</span>
              </div>
              {p.indices !== false && <span className="font-mono text-[10px] text-[#5a6070]">{i}</span>}
              <div className="flex min-h-4 flex-col items-center">
                {ptrs.map((name) => (
                  <span key={name} className="font-mono text-[11px] leading-tight font-bold text-accent">
                    ↑{name}
                  </span>
                ))}
              </div>
            </div>
          )
        })}
      </div>
      {pointerOff.length > 0 && (
        <div className="mt-1 font-mono text-[11px] text-muted">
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
        {p.entries.length === 0 && <span className="font-mono text-xs text-[#5a6070]">empty</span>}
        {p.entries.map(([k, v]) => {
          const m = p.marks?.[k]
          return (
            <span key={k} className={`rounded-lg border px-2 py-1 font-mono text-xs transition-colors ${m ? MARK[m] : NEUTRAL}`}>
              {k}
              {v !== undefined && v !== null && <span className="text-muted"> → </span>}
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
          <span className="mr-1 font-mono text-[10px] text-[#5a6070]">front</span>
          {p.items.length === 0 && <span className="font-mono text-xs text-[#5a6070]">empty</span>}
          {p.items.map((v, i) => (
            <span key={i} className={`min-w-9 rounded-lg border px-2 py-1.5 text-center font-mono text-xs ${p.marks?.[i] ? MARK[p.marks[i]] : NEUTRAL}`}>
              {v}
            </span>
          ))}
          <span className="ml-1 font-mono text-[10px] text-[#5a6070]">back</span>
        </div>
      </div>
    )
  return (
    <div className="flex flex-col items-start">
      <Label>{p.label}</Label>
      <div className="flex min-h-10 w-24 flex-col-reverse gap-1 rounded-b-xl border-x-2 border-b-2 border-line-2 p-1">
        {p.items.length === 0 && <span className="py-1 text-center font-mono text-xs text-[#5a6070]">empty</span>}
        {p.items.map((v, i) => (
          <span key={i} className={`rounded-md border px-2 py-1 text-center font-mono text-xs ${p.marks?.[i] ? MARK[p.marks[i]] : NEUTRAL}`}>
            {v}
          </span>
        ))}
      </div>
      {p.items.length > 0 && <span className="mt-0.5 font-mono text-[10px] text-[#5a6070]">top ↑ is last</span>}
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
                <span className={`flex h-9 min-w-9 items-center justify-center rounded-lg border px-2 font-mono text-[13px] ${m ? MARK[m] : NEUTRAL}`}>
                  {n.val}
                </span>
                {!drawn && (
                  <span className="font-mono text-[10px] leading-tight text-muted">
                    next: {nextId === null ? '∅' : (byId.get(nextId)?.val ?? '?')}
                  </span>
                )}
                <div className="flex min-h-4 flex-col items-center">
                  {ptrs(id).map((name) => (
                    <span key={name} className="font-mono text-[11px] leading-tight font-bold text-accent">
                      ↑{name}
                    </span>
                  ))}
                </div>
              </div>
              {connector && <span className="mt-2 w-5 text-center font-mono text-[13px] text-muted">{connector}</span>}
            </div>
          )
        })}
        {nullPtrs.length > 0 && (
          <span className="mt-2 ml-1 font-mono text-[11px] font-bold text-accent">{nullPtrs.join(', ')} = null</span>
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
        <span className="font-mono text-xs text-[#5a6070]">empty tree</span>
      ) : (
        <svg viewBox={`0 0 ${width} ${height}`} className="mx-auto block h-auto w-full" style={{ maxWidth: width * 1.25, maxHeight: 260 }} role="img" aria-label="Tree">
          {[...pos.keys()].map((id) => {
            const n = byId.get(id)!
            return (n.children ?? [n.left, n.right])
              .filter((c): c is string => !!c && pos.has(c))
              .map((c) => <line key={`${id}-${c}`} x1={cx(id)} y1={cy(id)} x2={cx(c)} y2={cy(c)} stroke="#3A404D" strokeWidth={1.5} />)
          })}
          {[...pos.keys()].map((id) => {
            const [fill, stroke, text] = SVG_FILL[p.marks?.[id] ?? 'none']
            const val = byId.get(id)!.val
            return (
              <g key={id}>
                <circle cx={cx(id)} cy={cy(id)} r={14} fill={fill} stroke={stroke} strokeWidth={1.5} />
                <text x={cx(id)} y={cy(id) + 4} textAnchor="middle" fontSize={val.length > 2 ? 9 : 11} fontFamily="JetBrains Mono Variable, monospace" fill={text}>
                  {val}
                </text>
                {p.notes?.[id] && (
                  <text x={cx(id)} y={cy(id) + 27} textAnchor="middle" fontSize={8.5} fontFamily="JetBrains Mono Variable, monospace" fill="#8FA6FF">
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
              <span key={`${r},${c}`} className={`flex aspect-square min-w-0 items-center justify-center rounded-md border font-mono text-xs ${m ? MARK[m] : NEUTRAL}`}>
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
  none: '#3A404D',
  active: '#8FA6FF',
  compare: '#F0B45A',
  good: '#5CD6A8',
  found: '#5CD6A8',
  bad: '#FF8A8D',
  done: '#5a6070',
  muted: '#242833',
  window: '#4E66C2',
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
                <text x={(a.x + b.x) / 2 + (dy / len) * 8} y={(a.y + b.y) / 2 - (dx / len) * 8 + 3} textAnchor="middle" fontSize={10} fontFamily="JetBrains Mono Variable, monospace" fill="#F0B45A">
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
                <text x={q.x} y={q.y + r + 11} textAnchor="middle" fontSize={9} fontFamily="JetBrains Mono Variable, monospace" fill="#8FA6FF">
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
          <div className="absolute top-0 bottom-5 z-10 w-px bg-medium" style={{ left: `${pct(p.cursor)}%` }}>
            <span className="absolute -top-0.5 left-1 font-mono text-[10px] text-medium">{p.cursor}</span>
          </div>
        )}
        {p.items.length === 0 && <span className="font-mono text-xs text-[#5a6070]">none</span>}
        {p.items.map((it, i) => {
          const m = p.marks?.[i]
          return (
            <div key={i} className="relative h-6">
              <div
                className={`absolute flex h-6 items-center justify-center rounded-md border px-1 font-mono text-[10px] whitespace-nowrap ${m ? MARK[m] : NEUTRAL}`}
                style={{ left: `${pct(it.start)}%`, width: `max(${pct(it.end) - pct(it.start)}%, 1.5rem)` }}
              >
                {it.label ?? `${it.start}–${it.end}`}
              </div>
            </div>
          )
        })}
        <div className="flex justify-between border-t border-line-2 pt-0.5 font-mono text-[10px] text-[#5a6070]">
          <span>{lo}</span>
          <span>{hi}</span>
        </div>
      </div>
    </div>
  )
}

/** Server colours on the hash ring (A, B, C, D, E). */
const PALETTE = ['#8FA6FF', '#5CD6A8', '#F0B45A', '#FF8A8D', '#C792EA']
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
    const near = prev && k.pos - prev.pos < 16
    labelR.set(k.id, near && labelR.get(prev.id) === R - 20 ? R - 36 : R - 20)
  })
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <svg viewBox={`0 0 ${W} ${W}`} className="mx-auto block h-auto w-full" style={{ maxWidth: 340 }} role="img" aria-label="Hash ring">
        <circle cx={cx} cy={cy} r={R} fill="none" stroke="#2A2F3A" strokeWidth={6} />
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
              <circle cx={q.x} cy={q.y} r={3.8} fill="#E8EAF0" stroke="#0F1115" strokeWidth={1.2} />
              <text x={lab.x} y={lab.y + 3} textAnchor="middle" fontSize={9} fontFamily={MONO} fill={m ? '#E8EAF0' : '#9AA1B2'}>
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
              <circle cx={q.x} cy={q.y} r={7} fill={color} stroke="#E8EAF0" strokeWidth={1.6} />
              <text x={lab.x} y={lab.y + 4} textAnchor="middle" fontSize={11} fontWeight={700} fontFamily={MONO} fill={color}>
                {sv.label}
              </text>
              {p.notes?.[sv.id] && (
                <text x={lab.x} y={lab.y + 15} textAnchor="middle" fontSize={8.5} fontFamily={MONO} fill="#9AA1B2">
                  {p.notes[sv.id]}
                </text>
              )}
            </g>
          )
        })}
      </svg>
      <div className="mt-1 flex flex-wrap justify-center gap-x-4 gap-y-1 text-[11px] text-muted">
        <span className="flex items-center gap-1.5"><span className="inline-block h-2.5 w-2.5 rounded-full border border-[#E8EAF0] bg-[#8FA6FF]" />server</span>
        <span className="flex items-center gap-1.5"><span className="inline-block h-1 w-4 rounded-full bg-[#8FA6FF]" />keys it owns</span>
        <span className="flex items-center gap-1.5"><span className="inline-block h-2 w-2 rounded-full bg-[#E8EAF0]" />key</span>
        <span>clockwise →</span>
      </div>
    </div>
  )
}

function BoxesView({ p }: { p: BoxesPanel }) {
  const CW = 118
  const RH = 112
  const BW = 96
  const BH = 38
  const pad = 24
  const xs = p.nodes.map((n) => n.x)
  const ys = p.nodes.map((n) => n.y)
  const minX = Math.min(...xs), minY = Math.min(...ys)
  const width = (Math.max(...xs) - minX) * CW + BW + pad * 2
  const height = (Math.max(...ys) - minY) * RH + BH + pad * 2
  const pos = new Map(p.nodes.map((n) => [n.id, { x: (n.x - minX) * CW + pad + BW / 2, y: (n.y - minY) * RH + pad + BH / 2 }]))
  const has = new Set(p.edges.map((e) => `${e.from}-${e.to}`))
  const edge = (from: string, to: string) => {
    const a = pos.get(from)!, b = pos.get(to)!
    const dx = b.x - a.x, dy = b.y - a.y
    const len = Math.hypot(dx, dy) || 1
    const ux = dx / len, uy = dy / len
    const off = has.has(`${to}-${from}`) ? 9 : 0
    const ox = -uy * off, oy = ux * off
    const clip = (sx: number, sy: number) => {
      const t = Math.min(BW / 2 / Math.max(Math.abs(sx), 1e-6), BH / 2 / Math.max(Math.abs(sy), 1e-6))
      return t
    }
    const t = clip(ux, uy)
    // Badges sit beside the arrow (on its own side when there is a return arrow), never on top of it.
    const side = off + 14
    return { x1: a.x + ux * (t + 2) + ox, y1: a.y + uy * (t + 2) + oy, x2: b.x - ux * (t + 5) + ox, y2: b.y - uy * (t + 5) + oy, nx: -uy * side, ny: ux * side }
  }
  return (
    <div>
      {p.label && <Label>{p.label}</Label>}
      <svg viewBox={`0 0 ${width} ${height}`} className="mx-auto block h-auto w-full" style={{ maxWidth: width * 1.25 }} role="img" aria-label="Architecture diagram">
        <defs>
          {Object.entries(EDGE).map(([k, c]) => (
            <marker key={k} id={`bx-arrow-${k}`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
              <path d="M0,0 L10,5 L0,10 z" fill={c} />
            </marker>
          ))}
        </defs>
        {p.edges.map((e) => {
          const k = `${e.from}-${e.to}`
          const m = p.edgeMarks?.[k]
          const { x1, y1, x2, y2, nx, ny } = edge(e.from, e.to)
          const badge = p.badges?.[k]
          const bx = x1 + (x2 - x1) * 0.5 + nx, by = y1 + (y2 - y1) * 0.5 + ny
          return (
            <g key={k}>
              <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={EDGE[m ?? 'none']} strokeWidth={m === 'active' ? 2.4 : 1.5} strokeDasharray={e.dashed ? '4 3' : undefined} markerEnd={`url(#bx-arrow-${m ?? 'none'})`} />
              {e.label && (
                <text x={(x1 + x2) / 2} y={(y1 + y2) / 2 - 5} textAnchor="middle" fontSize={8.5} fontFamily={MONO} fill="#9AA1B2">{e.label}</text>
              )}
              {badge && (
                <g>
                  <circle cx={bx} cy={by} r={8} fill={m === 'active' ? '#8FA6FF' : '#1F2430'} stroke={m === 'active' ? '#8FA6FF' : '#3A404D'} />
                  <text x={bx} y={by + 3} textAnchor="middle" fontSize={badge.length > 2 ? 6.5 : 8} fontWeight={700} fontFamily={MONO} fill={m === 'active' ? '#0F1115' : '#C9CEDA'}>{badge}</text>
                </g>
              )}
            </g>
          )
        })}
        {p.nodes.map((n) => {
          const q = pos.get(n.id)!
          const [fill, stroke, textColor] = SVG_FILL[p.marks?.[n.id] ?? 'none']
          const x = q.x - BW / 2, y = q.y - BH / 2
          return (
            <g key={n.id}>
              {n.shape === 'db' ? (
                <>
                  <path d={`M ${x} ${y + 6} v ${BH - 12} a ${BW / 2} 6 0 0 0 ${BW} 0 v ${-(BH - 12)}`} fill={fill} stroke={stroke} strokeWidth={1.5} />
                  <ellipse cx={q.x} cy={y + 6} rx={BW / 2} ry={6} fill={fill} stroke={stroke} strokeWidth={1.5} />
                </>
              ) : (
                <rect x={x} y={y} width={BW} height={BH} rx={n.shape === 'client' ? BH / 2 : 8} fill={fill} stroke={stroke} strokeWidth={1.5} strokeDasharray={n.shape === 'cache' ? '5 2' : undefined} />
              )}
              <text x={q.x} y={q.y + (n.shape === 'db' ? 7 : 4)} textAnchor="middle" fontSize={11} fontWeight={600} fontFamily="Inter Variable, sans-serif" fill={textColor}>
                {n.label}
              </text>
            </g>
          )
        })}
      </svg>
    </div>
  )
}

export function PanelView({ panel }: { panel: Panel }) {
  switch (panel.kind) {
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
    case 'boxes':
      return <BoxesView p={panel} />
    case 'text':
      return (
        <div>
          <Label>{panel.label}</Label>
          <div className="font-mono text-[13px] break-words text-ink">{panel.text}</div>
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

  useEffect(() => {
    if (!playing) return
    if (i >= n - 1) {
      setPlaying(false)
      return
    }
    const t = setTimeout(() => setI((x) => Math.min(n - 1, x + 1)), 1400)
    return () => clearTimeout(t)
  }, [playing, i, n])

  const go = (d: number) => {
    setPlaying(false)
    setI((x) => Math.max(0, Math.min(n - 1, x + d)))
  }

  return (
    <div
      className="flex min-w-0 flex-col gap-4 rounded-[22px] border border-line bg-surface p-4 outline-none md:p-5"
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
        <span className="text-xs font-semibold tracking-[0.06em] text-muted uppercase">{title}</span>
        <span className="min-w-0 font-mono text-xs text-muted [overflow-wrap:anywhere]">{visual.input}</span>
      </div>
      {picker}

      <div className="flex min-h-[120px] flex-col gap-4 overflow-x-auto">
        {step.panels.map((p, k) => (
          <PanelView key={k} panel={p} />
        ))}
      </div>

      {step.vars && Object.keys(step.vars).length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {Object.entries(step.vars).map(([k, v]) => (
            <span key={k} className="rounded-md bg-surface-2 px-2 py-1 font-mono text-xs text-ink-2">
              <span className="text-muted">{k} = </span>
              {String(v)}
            </span>
          ))}
        </div>
      )}

      <p className="m-0 min-h-[3.2em] rounded-xl bg-bg px-3.5 py-2.5 text-sm leading-relaxed text-ink" aria-live="polite">
        {step.caption}
      </p>

      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={() => go(-1)}
          disabled={i === 0}
          aria-label="Previous step"
          className="flex h-11 w-12 items-center justify-center rounded-xl border border-line-2 text-ink-2 hover:bg-surface-2 disabled:opacity-30"
        >
          <IconBack size={18} />
        </button>
        <button
          type="button"
          onClick={() => {
            if (i >= n - 1) setI(0)
            setPlaying((x) => !x || i >= n - 1)
          }}
          className="flex h-11 flex-1 items-center justify-center gap-2 rounded-xl bg-accent text-sm font-bold text-bg transition hover:brightness-110"
        >
          {playing ? (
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
          className="flex h-11 w-12 items-center justify-center rounded-xl border border-line-2 text-ink-2 hover:bg-surface-2 disabled:opacity-30"
        >
          <IconChevron size={18} />
        </button>
        <span className="w-14 text-right font-mono text-xs text-muted">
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
        className="w-full accent-[#8FA6FF]"
      />
    </div>
  )
}
