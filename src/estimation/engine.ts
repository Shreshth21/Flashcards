/**
 * Estimation drill: back-of-the-envelope questions with fixed, randomised assumptions,
 * graded on how far off you are (in multiples), with a worked solution.
 *
 * Every question type is a small generator. General types are always available; chapter
 * types unlock once that System Design chapter is marked read.
 */

export type Kind = 'rate' | 'bytes' | 'bandwidth' | 'count' | 'exact'

export const UNITS: Record<Kind, { label: string; factor: number }[]> = {
  rate: [
    { label: '/s', factor: 1 },
    { label: 'K/s', factor: 1e3 },
    { label: 'M/s', factor: 1e6 },
    { label: 'B/s', factor: 1e9 },
  ],
  bytes: [
    { label: 'KB', factor: 1e3 },
    { label: 'MB', factor: 1e6 },
    { label: 'GB', factor: 1e9 },
    { label: 'TB', factor: 1e12 },
    { label: 'PB', factor: 1e15 },
  ],
  bandwidth: [
    { label: 'KB/s', factor: 1e3 },
    { label: 'MB/s', factor: 1e6 },
    { label: 'GB/s', factor: 1e9 },
    { label: 'TB/s', factor: 1e12 },
  ],
  count: [
    { label: '', factor: 1 },
    { label: 'K', factor: 1e3 },
    { label: 'M', factor: 1e6 },
    { label: 'B', factor: 1e9 },
  ],
  exact: [{ label: '', factor: 1 }],
}

export interface Ask {
  key: string
  label: string
  kind: Kind
  /** In base units: per second, bytes, bytes per second, or a plain count. */
  answer: number
  /** Factors a common slip would be off by, with what to check. */
  factors?: { value: number; hint: string }[]
}

export interface Fact {
  label: string
  value: string
}

export interface Question {
  type: string
  title: string
  /** Chapter that unlocks it (chapter types only). */
  chapter?: string
  facts: Fact[]
  asks: Ask[]
  steps: string[]
}

export interface QuestionType {
  id: string
  title: string
  chapter?: string
  make: (rand: () => number) => Question
}

const SEC_PER_DAY = 86_400

// ---------------------------------------------------------------- formatting

function sig(x: number): string {
  if (x === 0) return '0'
  const n = Number(x.toPrecision(3))
  if (Math.abs(n) >= 100) return Math.round(n).toLocaleString('en-US')
  return String(n)
}

function scaled(n: number, units: { label: string; factor: number }[], sep = ' '): string {
  let pick = units[0]
  for (const u of units) if (Math.abs(n) >= u.factor) pick = u
  const v = n / pick.factor
  return pick.label ? `${sig(v)}${sep}${pick.label}`.trim() : sig(v)
}

const COUNT_WORDS = [
  { label: '', factor: 1 },
  { label: 'thousand', factor: 1e3 },
  { label: 'million', factor: 1e6 },
  { label: 'billion', factor: 1e9 },
  { label: 'trillion', factor: 1e12 },
]

export const fmtCount = (n: number) => scaled(n, COUNT_WORDS)
export const fmtRate = (n: number) => `${scaled(n, [{ label: '', factor: 1 }, ...UNITS.rate.slice(1).map((u) => ({ label: u.label.replace('/s', ''), factor: u.factor })), { label: 'T', factor: 1e12 }], '')}/s`
export const fmtBytes = (n: number) => scaled(n, [{ label: 'bytes', factor: 1 }, ...UNITS.bytes, { label: 'EB', factor: 1e18 }])
export const fmtBandwidth = (n: number) => scaled(n, [{ label: 'bytes/s', factor: 1 }, ...UNITS.bandwidth])

export function fmtValue(n: number, kind: Kind): string {
  switch (kind) {
    case 'rate':
      return fmtRate(n)
    case 'bytes':
      return fmtBytes(n)
    case 'bandwidth':
      return fmtBandwidth(n)
    case 'exact':
      return String(n)
    default:
      return fmtCount(n)
  }
}

const pct = (x: number) => `${Math.round(x * 100)}%`

// ---------------------------------------------------------------- grading

export type Grade = 'green' | 'amber' | 'red'

export interface Result {
  grade: Grade
  /** answer ÷ correct (1 = exact). */
  ratio: number
  hint?: string
}

const GENERIC_SLIPS: { value: number; hint: string; kinds?: Kind[] }[] = [
  { value: 1e3, hint: 'Off by about 1000×: check the unit (K vs M, KB vs MB).' },
  { value: 1e6, hint: 'Off by about a million×: two unit steps out (KB vs GB, K vs B).' },
  { value: SEC_PER_DAY, hint: 'Off by about 86,400×: per day vs per second.', kinds: ['rate', 'bandwidth'] },
  { value: 8, hint: 'Off by about 8×: bits vs bytes.', kinds: ['bytes', 'bandwidth'] },
  { value: 365, hint: 'Off by about 365×: per day vs per year.' },
  { value: 24, hint: 'Off by about 24×: per hour vs per day.' },
  { value: 3_600, hint: 'Off by about 3,600×: per hour vs per second.', kinds: ['rate', 'bandwidth'] },
]

/** How close an answer is: green within 2×, amber within 10×, red beyond. Code lengths must be exact (±1 is amber). */
export function grade(ask: Ask, value: number): Result {
  if (ask.kind === 'exact') {
    const d = Math.abs(value - ask.answer)
    return { grade: d === 0 ? 'green' : d === 1 ? 'amber' : 'red', ratio: ask.answer ? value / ask.answer : 1 }
  }
  if (!(value > 0) || !(ask.answer > 0)) return { grade: 'red', ratio: 0 }
  const ratio = value / ask.answer
  const off = Math.max(ratio, 1 / ratio)
  const g: Grade = off <= 2 ? 'green' : off <= 10 ? 'amber' : 'red'
  if (g === 'green') return { grade: g, ratio }
  // Explain the most likely slip: the candidate factor closest to how far off we are.
  const lg = Math.abs(Math.log10(off))
  const candidates = [...(ask.factors ?? []), ...GENERIC_SLIPS.filter((s) => !s.kinds || s.kinds.includes(ask.kind))]
  let best: { hint: string; d: number } | undefined
  for (const c of candidates) {
    if (c.value <= 1) continue
    const d = Math.abs(lg - Math.log10(c.value))
    if (d < Math.log10(1.6) && (!best || d < best.d)) best = { hint: c.hint, d }
  }
  return { grade: g, ratio, hint: best?.hint }
}

/** "1.5", "1,500", "2e5" → number; NaN when unreadable. */
export function parseNumber(text: string): number {
  const t = text.trim().replace(/,/g, '').replace(/\s+/g, '')
  if (!t) return NaN
  return Number(t)
}

// ---------------------------------------------------------------- generators

const pick = <T,>(xs: readonly T[], rand: () => number): T => xs[Math.floor(rand() * xs.length) % xs.length]

const M = 1e6
const B = 1e9
const KB = 1e3
const MB = 1e6
const GB = 1e9

function perSecond(perDay: number) {
  return perDay / SEC_PER_DAY
}

const dayStep = (perDay: number, what: string) =>
  `${what} per second = ${fmtCount(perDay)} ÷ 86,400 s ≈ ${fmtRate(perSecond(perDay))} (quick version: ÷ 10⁵ ≈ ${fmtRate(perDay / 1e5)})`

export const TYPES: QuestionType[] = [
  {
    id: 'qps',
    title: 'Peak QPS',
    make: (rand) => {
      const dau = pick([10 * M, 20 * M, 50 * M, 100 * M, 200 * M, 500 * M], rand)
      const w = pick([0.1, 0.5, 1, 2, 5], rand)
      const ratio = pick([5, 10, 20, 100], rand)
      const peak = pick([2, 3, 5], rand)
      const writesDay = dau * w
      const peakW = perSecond(writesDay) * peak
      return {
        type: 'qps',
        title: 'Peak read and write QPS',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Writes per user per day', value: String(w) },
          { label: 'Reads per write', value: String(ratio) },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
        ],
        asks: [
          { key: 'write', label: 'Peak write QPS', kind: 'rate', answer: peakW, factors: [{ value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] },
          { key: 'read', label: 'Peak read QPS', kind: 'rate', answer: peakW * ratio, factors: [{ value: ratio, hint: `Off by about ${ratio}×: reads are ${ratio}× writes.` }, { value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] },
        ],
        steps: [
          `Writes per day = ${fmtCount(dau)} users × ${w} = ${fmtCount(writesDay)}`,
          dayStep(writesDay, 'Average writes'),
          `Peak writes = × ${peak} ≈ ${fmtRate(peakW)}`,
          `Peak reads = × ${ratio} reads per write ≈ ${fmtRate(peakW * ratio)}`,
        ],
      }
    },
  },
  {
    id: 'storage',
    title: 'Storage over years',
    make: (rand) => {
      const dau = pick([10 * M, 50 * M, 100 * M, 200 * M], rand)
      const w = pick([0.5, 1, 2, 5], rand)
      const size = pick([200, 500, 1 * KB, 2 * KB, 10 * KB], rand)
      const years = pick([1, 3, 5, 10], rand)
      const copies = pick([1, 3], rand)
      const perDay = dau * w * size
      const total = perDay * 365 * years * copies
      return {
        type: 'storage',
        title: 'Storage over the retention period',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'New records per user per day', value: String(w) },
          { label: 'Size of one record', value: fmtBytes(size) },
          { label: 'Keep for', value: `${years} year${years > 1 ? 's' : ''}` },
          ...(copies > 1 ? [{ label: 'Copies kept', value: `${copies} (replication)` }] : []),
        ],
        asks: [
          {
            key: 'total',
            label: `Total storage after ${years} year${years > 1 ? 's' : ''}`,
            kind: 'bytes',
            answer: total,
            factors: copies > 1 ? [{ value: copies, hint: `Off by about ${copies}×: remember the ${copies} copies.` }] : [],
          },
        ],
        steps: [
          `New data per day = ${fmtCount(dau)} × ${w} × ${fmtBytes(size)} = ${fmtBytes(perDay)}`,
          `Per year = × 365 ≈ ${fmtBytes(perDay * 365)}`,
          `Over ${years} year${years > 1 ? 's' : ''} ≈ ${fmtBytes(perDay * 365 * years)}`,
          ...(copies > 1 ? [`With ${copies} copies ≈ ${fmtBytes(total)}`] : []),
        ],
      }
    },
  },
  {
    id: 'bandwidth',
    title: 'Peak bandwidth',
    make: (rand) => {
      const dau = pick([10 * M, 50 * M, 100 * M, 300 * M], rand)
      const views = pick([5, 10, 20, 50], rand)
      const size = pick([50 * KB, 200 * KB, 500 * KB, 1 * MB, 2 * MB], rand)
      const peak = pick([2, 3], rand)
      const perDay = dau * views * size
      const avg = perDay / SEC_PER_DAY
      return {
        type: 'bandwidth',
        title: 'Peak outgoing bandwidth',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Items viewed per user per day', value: String(views) },
          { label: 'Average item size', value: fmtBytes(size) },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
        ],
        asks: [{ key: 'egress', label: 'Peak outgoing bandwidth', kind: 'bandwidth', answer: avg * peak, factors: [{ value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] }],
        steps: [
          `Bytes served per day = ${fmtCount(dau)} × ${views} × ${fmtBytes(size)} = ${fmtBytes(perDay)}`,
          `Average per second = ÷ 86,400 ≈ ${fmtBandwidth(avg)}`,
          `Peak = × ${peak} ≈ ${fmtBandwidth(avg * peak)}`,
        ],
      }
    },
  },
  {
    id: 'servers',
    title: 'Servers needed',
    make: (rand) => {
      const dau = pick([10 * M, 50 * M, 100 * M, 200 * M], rand)
      const req = pick([20, 50, 100], rand)
      const peak = pick([2, 3, 5], rand)
      const cap = pick([1_000, 2_000, 5_000, 10_000], rand)
      const util = pick([0.5, 0.7], rand)
      const peakQps = perSecond(dau * req) * peak
      const servers = Math.ceil(peakQps / (cap * util))
      return {
        type: 'servers',
        title: 'Web servers for peak traffic',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Requests per user per day', value: String(req) },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
          { label: 'One server handles', value: `${cap.toLocaleString('en-US')} requests/s` },
          { label: 'Keep each server at most', value: `${pct(util)} busy` },
        ],
        asks: [
          {
            key: 'servers',
            label: 'Servers needed',
            kind: 'count',
            answer: servers,
            factors: [
              { value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` },
              { value: 1 / util, hint: `Off by about ${(1 / util).toFixed(1)}×: leave the ${pct(1 - util)} headroom.` },
            ],
          },
        ],
        steps: [
          `Requests per day = ${fmtCount(dau)} × ${req} = ${fmtCount(dau * req)}`,
          dayStep(dau * req, 'Average requests'),
          `Peak = × ${peak} ≈ ${fmtRate(peakQps)}`,
          `Usable per server = ${cap.toLocaleString('en-US')} × ${pct(util)} = ${(cap * util).toLocaleString('en-US')}/s`,
          `Servers = ${fmtRate(peakQps)} ÷ ${(cap * util).toLocaleString('en-US')} ≈ ${servers}`,
        ],
      }
    },
  },
  {
    id: 'cache',
    title: 'Cache size',
    make: (rand) => {
      const dau = pick([10 * M, 50 * M, 100 * M], rand)
      const reads = pick([10, 20, 50], rand)
      const size = pick([500, 1 * KB, 5 * KB], rand)
      const hot = pick([0.1, 0.2], rand)
      const daily = dau * reads
      const mem = daily * hot * size
      return {
        type: 'cache',
        title: 'Memory for the cache',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Reads per user per day', value: String(reads) },
          { label: 'Size of one cached item', value: fmtBytes(size) },
          { label: 'Cache', value: `the hottest ${pct(hot)} of a day's reads` },
        ],
        asks: [{ key: 'memory', label: 'Cache memory needed', kind: 'bytes', answer: mem, factors: [{ value: 1 / hot, hint: `Off by about ${Math.round(1 / hot)}×: only ${pct(hot)} of reads are cached.` }] }],
        steps: [
          `Reads per day = ${fmtCount(dau)} × ${reads} = ${fmtCount(daily)}`,
          `Hot share = × ${pct(hot)} = ${fmtCount(daily * hot)} items`,
          `Memory = × ${fmtBytes(size)} ≈ ${fmtBytes(mem)}`,
        ],
      }
    },
  },

  // ------------------------------------------------------------ chapter types
  {
    id: 'url-code',
    title: 'Short code length',
    chapter: 'url-shortener',
    make: (rand) => {
      const perDay = pick([10 * M, 50 * M, 100 * M, 200 * M, 500 * M], rand)
      const years = pick([5, 10, 20], rand)
      const total = perDay * 365 * years
      let len = 1
      while (62 ** len < total) len++
      return {
        type: 'url-code',
        title: 'How long must the short code be?',
        chapter: 'url-shortener',
        facts: [
          { label: 'New short links per day', value: fmtCount(perDay) },
          { label: 'Keep links for', value: `${years} years` },
          { label: 'Code alphabet', value: '62 characters (0–9, a–z, A–Z)' },
        ],
        asks: [
          { key: 'links', label: 'Links created in total', kind: 'count', answer: total, factors: [{ value: 365, hint: 'Off by about 365×: per day vs per year.' }] },
          { key: 'length', label: 'Shortest code length (characters)', kind: 'exact', answer: len },
        ],
        steps: [
          `Links = ${fmtCount(perDay)} × 365 × ${years} ≈ ${fmtCount(total)}`,
          `62⁶ ≈ 57 billion, 62⁷ ≈ 3.5 trillion, 62⁸ ≈ 218 trillion`,
          `Smallest length whose capacity covers ${fmtCount(total)}: ${len} characters`,
        ],
      }
    },
  },
  {
    id: 'chat',
    title: 'Chat connections and messages',
    chapter: 'chat-system',
    make: (rand) => {
      const dau = pick([50 * M, 100 * M, 300 * M, 500 * M], rand)
      const online = pick([0.1, 0.2, 0.3], rand)
      const msgs = pick([20, 40, 100], rand)
      const peak = pick([2, 3], rand)
      const perServer = pick([50_000, 100_000, 200_000], rand)
      const conns = dau * online
      const peakMsgs = perSecond(dau * msgs) * peak
      const servers = Math.ceil(conns / perServer)
      return {
        type: 'chat',
        title: 'Open connections and message rate',
        chapter: 'chat-system',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Online at the busiest moment', value: pct(online) },
          { label: 'Messages sent per user per day', value: String(msgs) },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
          { label: 'Connections one chat server holds', value: fmtCount(perServer) },
        ],
        asks: [
          { key: 'conns', label: 'Concurrent WebSocket connections', kind: 'count', answer: conns },
          { key: 'msgs', label: 'Peak messages per second', kind: 'rate', answer: peakMsgs, factors: [{ value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] },
          { key: 'servers', label: 'Chat servers for the connections', kind: 'count', answer: servers },
        ],
        steps: [
          `Connections = ${fmtCount(dau)} × ${pct(online)} = ${fmtCount(conns)}`,
          `Messages per day = ${fmtCount(dau)} × ${msgs} = ${fmtCount(dau * msgs)}`,
          dayStep(dau * msgs, 'Average messages'),
          `Peak = × ${peak} ≈ ${fmtRate(peakMsgs)}`,
          `Chat servers = ${fmtCount(conns)} ÷ ${fmtCount(perServer)} ≈ ${servers}`,
        ],
      }
    },
  },
  {
    id: 'video',
    title: 'Video uploads and CDN egress',
    chapter: 'youtube',
    make: (rand) => {
      const uploads = pick([500_000, 1 * M, 2 * M], rand)
      const upSize = pick([100 * MB, 300 * MB, 500 * MB], rand)
      const dau = pick([50 * M, 100 * M, 200 * M], rand)
      const watched = pick([3, 5, 10], rand)
      const stream = pick([20 * MB, 50 * MB, 100 * MB], rand)
      const upDay = uploads * upSize
      const egress = (dau * watched * stream) / SEC_PER_DAY
      return {
        type: 'video',
        title: 'Upload storage and CDN egress',
        chapter: 'youtube',
        facts: [
          { label: 'Videos uploaded per day', value: fmtCount(uploads) },
          { label: 'Average upload size', value: fmtBytes(upSize) },
          { label: 'Daily active viewers', value: fmtCount(dau) },
          { label: 'Videos watched per viewer per day', value: String(watched) },
          { label: 'Data streamed per view', value: fmtBytes(stream) },
        ],
        asks: [
          { key: 'upload', label: 'New raw video per day', kind: 'bytes', answer: upDay },
          { key: 'egress', label: 'Average CDN egress', kind: 'bandwidth', answer: egress },
        ],
        steps: [
          `Uploads per day = ${fmtCount(uploads)} × ${fmtBytes(upSize)} ≈ ${fmtBytes(upDay)}`,
          `Bytes streamed per day = ${fmtCount(dau)} × ${watched} × ${fmtBytes(stream)} ≈ ${fmtBytes(dau * watched * stream)}`,
          `Average egress = ÷ 86,400 ≈ ${fmtBandwidth(egress)}`,
        ],
      }
    },
  },
  {
    id: 'limiter',
    title: 'Rate limiter memory',
    chapter: 'rate-limiter',
    make: (rand) => {
      const clients = pick([10 * M, 50 * M, 100 * M], rand)
      const rules = pick([1, 2, 5], rand)
      const bytes = pick([32, 64, 100], rand)
      const node = pick([16 * GB, 32 * GB, 64 * GB], rand)
      const mem = clients * rules * bytes
      const nodes = Math.max(1, Math.ceil(mem / node))
      return {
        type: 'limiter',
        title: 'Counter memory for the rate limiter',
        chapter: 'rate-limiter',
        facts: [
          { label: 'Active clients (users or IPs)', value: fmtCount(clients) },
          { label: 'Limits tracked per client', value: String(rules) },
          { label: 'Bytes per counter (key, count, window)', value: String(bytes) },
          { label: 'Usable memory per cache node', value: fmtBytes(node) },
        ],
        asks: [
          { key: 'memory', label: 'Counter memory', kind: 'bytes', answer: mem },
          { key: 'nodes', label: 'Cache nodes needed', kind: 'count', answer: nodes },
        ],
        steps: [
          `Counters = ${fmtCount(clients)} × ${rules} = ${fmtCount(clients * rules)}`,
          `Memory = × ${bytes} bytes ≈ ${fmtBytes(mem)}`,
          `Nodes = ${fmtBytes(mem)} ÷ ${fmtBytes(node)} → ${nodes}`,
        ],
      }
    },
  },
  {
    id: 'fanout',
    title: 'News feed fan-out',
    chapter: 'news-feed',
    make: (rand) => {
      const dau = pick([100 * M, 300 * M, 500 * M], rand)
      const posts = pick([0.2, 0.5, 1], rand)
      const followers = pick([100, 200, 500], rand)
      const peak = pick([2, 3], rand)
      const peakPosts = perSecond(dau * posts) * peak
      return {
        type: 'fanout',
        title: 'Posts and fan-out writes at peak',
        chapter: 'news-feed',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Posts per user per day', value: String(posts) },
          { label: 'Average followers per poster', value: String(followers) },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
          { label: 'Strategy', value: 'fan-out on write (push to every follower’s feed)' },
        ],
        asks: [
          { key: 'posts', label: 'Peak new posts per second', kind: 'rate', answer: peakPosts },
          { key: 'fanout', label: 'Peak feed writes per second', kind: 'rate', answer: peakPosts * followers, factors: [{ value: followers, hint: `Off by about ${followers}×: each post is written to every follower’s feed.` }] },
        ],
        steps: [
          `Posts per day = ${fmtCount(dau)} × ${posts} = ${fmtCount(dau * posts)}`,
          dayStep(dau * posts, 'Average posts'),
          `Peak posts = × ${peak} ≈ ${fmtRate(peakPosts)}`,
          `Feed writes = × ${followers} followers ≈ ${fmtRate(peakPosts * followers)}`,
        ],
      }
    },
  },
  {
    id: 'drive',
    title: 'File storage after dedupe',
    chapter: 'google-drive',
    make: (rand) => {
      const users = pick([10 * M, 50 * M, 100 * M], rand)
      const each = pick([1 * GB, 5 * GB, 10 * GB], rand)
      const dup = pick([0.2, 0.3, 0.4], rand)
      const copies = 3
      const logical = users * each
      const physical = logical * (1 - dup) * copies
      return {
        type: 'drive',
        title: 'Physical storage for synced files',
        chapter: 'google-drive',
        facts: [
          { label: 'Users', value: fmtCount(users) },
          { label: 'Average data per user', value: fmtBytes(each) },
          { label: 'Share of blocks that are duplicates', value: pct(dup) },
          { label: 'Copies kept', value: `${copies} (replication)` },
        ],
        asks: [
          { key: 'logical', label: 'Data users see (before dedupe)', kind: 'bytes', answer: logical },
          { key: 'physical', label: 'Disk actually used', kind: 'bytes', answer: physical, factors: [{ value: copies, hint: `Off by about ${copies}×: remember the ${copies} copies.` }] },
        ],
        steps: [
          `Logical data = ${fmtCount(users)} × ${fmtBytes(each)} = ${fmtBytes(logical)}`,
          `After dedupe = × ${pct(1 - dup)} = ${fmtBytes(logical * (1 - dup))}`,
          `With ${copies} copies ≈ ${fmtBytes(physical)}`,
        ],
      }
    },
  },
  {
    id: 'notify',
    title: 'Notification throughput',
    chapter: 'notification-system',
    make: (rand) => {
      const perDay = pick([100 * M, 500 * M, 1 * B, 5 * B], rand)
      const peak = pick([3, 5, 10], rand)
      const worker = pick([500, 1_000, 2_000], rand)
      const peakRate = perSecond(perDay) * peak
      const workers = Math.ceil(peakRate / worker)
      return {
        type: 'notify',
        title: 'Peak send rate and workers',
        chapter: 'notification-system',
        facts: [
          { label: 'Notifications per day', value: fmtCount(perDay) },
          { label: 'Peak traffic (campaigns, breaking news)', value: `${peak}× the daily average` },
          { label: 'Sends one worker can make', value: `${worker.toLocaleString('en-US')}/s` },
        ],
        asks: [
          { key: 'rate', label: 'Peak sends per second', kind: 'rate', answer: peakRate, factors: [{ value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] },
          { key: 'workers', label: 'Workers needed at peak', kind: 'count', answer: workers },
        ],
        steps: [dayStep(perDay, 'Average sends'), `Peak = × ${peak} ≈ ${fmtRate(peakRate)}`, `Workers = ${fmtRate(peakRate)} ÷ ${worker.toLocaleString('en-US')} ≈ ${workers}`],
      }
    },
  },
  {
    id: 'crawler',
    title: 'Crawl rate and storage',
    chapter: 'web-crawler',
    make: (rand) => {
      const perMonth = pick([1 * B, 5 * B, 10 * B], rand)
      const page = pick([100 * KB, 300 * KB, 500 * KB], rand)
      const years = pick([1, 5], rand)
      const rate = perMonth / (30 * SEC_PER_DAY)
      const storage = perMonth * page * 12 * years
      return {
        type: 'crawler',
        title: 'Pages per second and page storage',
        chapter: 'web-crawler',
        facts: [
          { label: 'Pages to download per month', value: fmtCount(perMonth) },
          { label: 'Average page size', value: fmtBytes(page) },
          { label: 'Keep pages for', value: `${years} year${years > 1 ? 's' : ''}` },
        ],
        asks: [
          { key: 'rate', label: 'Average pages per second', kind: 'rate', answer: rate, factors: [{ value: 30, hint: 'Off by about 30×: per month vs per day.' }] },
          { key: 'storage', label: `Storage for ${years} year${years > 1 ? 's' : ''} of pages`, kind: 'bytes', answer: storage },
        ],
        steps: [
          `Seconds in a month ≈ 30 × 86,400 ≈ 2.6 million`,
          `Pages per second = ${fmtCount(perMonth)} ÷ 2.6 million ≈ ${fmtRate(rate)}`,
          `Per month = ${fmtCount(perMonth)} × ${fmtBytes(page)} = ${fmtBytes(perMonth * page)}`,
          `For ${years} year${years > 1 ? 's' : ''} = × ${12 * years} months ≈ ${fmtBytes(storage)}`,
        ],
      }
    },
  },
  {
    id: 'autocomplete',
    title: 'Autocomplete request rate',
    chapter: 'search-autocomplete',
    make: (rand) => {
      const dau = pick([10 * M, 100 * M, 300 * M], rand)
      const searches = pick([5, 10], rand)
      const chars = pick([10, 20], rand)
      const peak = pick([2, 3], rand)
      const perDay = dau * searches * chars
      const q = perSecond(perDay) * peak
      return {
        type: 'autocomplete',
        title: 'Suggestion requests at peak',
        chapter: 'search-autocomplete',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Searches per user per day', value: String(searches) },
          { label: 'Characters typed per search', value: `${chars} (one request per keystroke)` },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
        ],
        asks: [{ key: 'qps', label: 'Peak suggestion QPS', kind: 'rate', answer: q, factors: [{ value: chars, hint: `Off by about ${chars}×: every keystroke sends a request.` }, { value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] }],
        steps: [
          `Requests per day = ${fmtCount(dau)} × ${searches} × ${chars} = ${fmtCount(perDay)}`,
          dayStep(perDay, 'Average requests'),
          `Peak = × ${peak} ≈ ${fmtRate(q)}`,
        ],
      }
    },
  },
  {
    id: 'snowflake',
    title: 'IDs per machine',
    chapter: 'unique-id-generator',
    make: (rand) => {
      const bits = pick([10, 12, 14], rand)
      const need = pick([10 * M, 50 * M, 100 * M], rand)
      const perMachine = 2 ** bits * 1000
      const machines = Math.ceil(need / perMachine)
      return {
        type: 'snowflake',
        title: 'Throughput of a time-ordered ID',
        chapter: 'unique-id-generator',
        facts: [
          { label: 'Timestamp resolution', value: '1 millisecond' },
          { label: 'Sequence bits per machine', value: String(bits) },
          { label: 'IDs the whole system must issue', value: `${fmtCount(need)} per second` },
        ],
        asks: [
          { key: 'per', label: 'Most IDs one machine can issue', kind: 'rate', answer: perMachine },
          { key: 'machines', label: 'Machines needed', kind: 'count', answer: machines },
        ],
        steps: [
          `IDs per millisecond = 2^${bits} = ${(2 ** bits).toLocaleString('en-US')}`,
          `Per second = × 1,000 = ${fmtRate(perMachine)}`,
          `Machines = ${fmtCount(need)} ÷ ${fmtRate(perMachine).replace('/s', '')} ≈ ${machines}`,
        ],
      }
    },
  },
  // ---------------------------------------------------------------- Volume 2
  {
    id: 'proximity',
    title: 'Nearby search load and index size',
    chapter: 'proximity-service',
    make: (rand) => {
      const dau = pick([50 * M, 100 * M, 200 * M], rand)
      const searches = pick([3, 5, 10], rand)
      const peak = pick([2, 3, 5], rand)
      const biz = pick([100 * M, 200 * M, 500 * M], rand)
      const entry = pick([24, 30, 40], rand)
      const perDay = dau * searches
      const q = perSecond(perDay) * peak
      const idx = biz * entry
      return {
        type: 'proximity',
        title: 'Searches per second, and does the geo index fit in memory?',
        chapter: 'proximity-service',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Nearby searches per user per day', value: String(searches) },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
          { label: 'Businesses', value: fmtCount(biz) },
          { label: 'Geo index entry (geohash + business ID)', value: `${entry} bytes` },
        ],
        asks: [
          { key: 'qps', label: 'Peak search QPS', kind: 'rate', answer: q, factors: [{ value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] },
          { key: 'index', label: 'Geo index size', kind: 'bytes', answer: idx },
        ],
        steps: [`Searches per day = ${fmtCount(dau)} × ${searches} = ${fmtCount(perDay)}`, dayStep(perDay, 'Average searches'), `Peak = × ${peak} ≈ ${fmtRate(q)}`,
          `Index = ${fmtCount(biz)} × ${entry} bytes ≈ ${fmtBytes(idx)}: fits in memory, so cache it and use read replicas instead of sharding`],
      }
    },
  },
  {
    id: 'nearby',
    title: 'Location updates and fan-out',
    chapter: 'nearby-friends',
    make: (rand) => {
      const dau = pick([50 * M, 100 * M, 300 * M], rand)
      const online = pick([0.05, 0.1, 0.2], rand)
      const every = pick([15, 30, 60], rand)
      const friends = pick([200, 400, 800], rand)
      const friendsOnline = pick([0.05, 0.1], rand)
      const conns = dau * online
      const updates = conns / every
      const fan = updates * friends * friendsOnline
      return {
        type: 'nearby',
        title: 'How many updates, and how many deliveries?',
        chapter: 'nearby-friends',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Online at once', value: pct(online) },
          { label: 'Each online user sends a location every', value: `${every} s` },
          { label: 'Friends per user', value: String(friends) },
          { label: 'Share of those friends online', value: pct(friendsOnline) },
        ],
        asks: [
          { key: 'updates', label: 'Location updates per second', kind: 'rate', answer: updates, factors: [{ value: every, hint: `Off by about ${every}×: each user sends once every ${every} s.` }] },
          { key: 'fanout', label: 'Updates delivered to friends per second', kind: 'rate', answer: fan, factors: [{ value: 1 / friendsOnline, hint: 'Only friends who are online are subscribed.' }] },
        ],
        steps: [`Online = ${fmtCount(dau)} × ${pct(online)} = ${fmtCount(conns)}`, `Updates = ${fmtCount(conns)} ÷ ${every} s ≈ ${fmtRate(updates)}`,
          `Deliveries = ${fmtRate(updates)} × ${friends} friends × ${pct(friendsOnline)} online ≈ ${fmtRate(fan)}: fan-out dominates`],
      }
    },
  },
  {
    id: 'maps',
    title: 'Navigation location writes',
    chapter: 'google-maps',
    make: (rand) => {
      const dau = pick([500 * M, 1 * B], rand)
      const minWeek = pick([20, 35, 60], rand)
      const batch = pick([1, 15, 30], rand)
      const navigating = (dau * minWeek * 60) / 7 / SEC_PER_DAY
      const writes = navigating / batch
      return {
        type: 'maps',
        title: 'How many people navigate at once, and how many writes?',
        chapter: 'google-maps',
        facts: [
          { label: 'Daily active users', value: fmtCount(dau) },
          { label: 'Navigation time per user per week', value: `${minWeek} minutes` },
          { label: 'Phones send a batch of GPS points every', value: `${batch} s` },
        ],
        asks: [
          { key: 'nav', label: 'Users navigating at any moment', kind: 'count', answer: navigating, factors: [{ value: 7, hint: 'Off by about 7×: the minutes are per week.' }, { value: 60, hint: 'Off by about 60×: minutes vs seconds.' }] },
          { key: 'writes', label: 'Location writes per second', kind: 'rate', answer: writes, factors: [{ value: batch, hint: `Off by about ${batch}×: points are batched every ${batch} s.` }] },
        ],
        steps: [`Navigation seconds per day = ${fmtCount(dau)} × ${minWeek} × 60 ÷ 7 ≈ ${fmtCount((dau * minWeek * 60) / 7)}`,
          `Navigating at once = ÷ 86,400 ≈ ${fmtCount(navigating)}`, `Writes = ${fmtCount(navigating)} ÷ ${batch} s ≈ ${fmtRate(writes)}`],
      }
    },
  },
  {
    id: 'mq',
    title: 'Message queue throughput and disk',
    chapter: 'message-queue',
    make: (rand) => {
      const inMB = pick([50, 100, 500], rand)
      const msgKB = pick([0.5, 1, 10], rand)
      const days = pick([7, 14, 30], rand)
      const repl = pick([2, 3], rand)
      const msgs = (inMB * MB) / (msgKB * KB)
      const disk = inMB * MB * SEC_PER_DAY * days * repl
      return {
        type: 'mq',
        title: 'Messages per second and disk needed',
        chapter: 'message-queue',
        facts: [
          { label: 'Data produced', value: `${inMB} MB/s` },
          { label: 'Average message', value: fmtBytes(msgKB * KB) },
          { label: 'Retention', value: `${days} days` },
          { label: 'Replicas per partition', value: String(repl) },
        ],
        asks: [
          { key: 'msgs', label: 'Messages per second', kind: 'rate', answer: msgs },
          { key: 'disk', label: 'Disk for the retention period', kind: 'bytes', answer: disk, factors: [{ value: repl, hint: `Off by about ${repl}×: every partition is stored ${repl} times.` }] },
        ],
        steps: [`Messages = ${inMB} MB/s ÷ ${fmtBytes(msgKB * KB)} ≈ ${fmtRate(msgs)}`, `Per day = ${inMB} MB/s × 86,400 ≈ ${fmtBytes(inMB * MB * SEC_PER_DAY)}`,
          `× ${days} days × ${repl} replicas ≈ ${fmtBytes(disk)}`],
      }
    },
  },
  {
    id: 'metrics',
    title: 'Metric series and write rate',
    chapter: 'metrics-monitoring',
    make: (rand) => {
      const machines = pick([10_000, 100_000, 500_000], rand)
      const perHost = pick([50, 100, 200], rand)
      const every = pick([10, 15, 60], rand)
      const bytes = pick([2, 16], rand)
      const series = machines * perHost
      const points = series / every
      const day = points * bytes * SEC_PER_DAY
      return {
        type: 'metrics',
        title: 'Series, points per second, storage per day',
        chapter: 'metrics-monitoring',
        facts: [
          { label: 'Machines', value: fmtCount(machines) },
          { label: 'Metrics per machine', value: String(perHost) },
          { label: 'Collected every', value: `${every} s` },
          { label: 'Stored size per point', value: `${bytes} bytes${bytes === 2 ? ' (compressed)' : ''}` },
        ],
        asks: [
          { key: 'series', label: 'Time series', kind: 'count', answer: series },
          { key: 'points', label: 'Points written per second', kind: 'rate', answer: points, factors: [{ value: every, hint: `Off by about ${every}×: one point every ${every} s.` }] },
          { key: 'day', label: 'Storage per day', kind: 'bytes', answer: day },
        ],
        steps: [`Series = ${fmtCount(machines)} × ${perHost} = ${fmtCount(series)}`, `Points = ${fmtCount(series)} ÷ ${every} s ≈ ${fmtRate(points)}`,
          `Per day = ${fmtRate(points)} × ${bytes} bytes × 86,400 ≈ ${fmtBytes(day)}`],
      }
    },
  },
  {
    id: 'adclick',
    title: 'Click events per second and raw data',
    chapter: 'ad-click-aggregation',
    make: (rand) => {
      const perDay = pick([500 * M, 1 * B, 5 * B], rand)
      const peak = pick([3, 5], rand)
      const bytes = pick([100, 200, 500], rand)
      const q = perSecond(perDay) * peak
      const raw = perDay * bytes
      return {
        type: 'adclick',
        title: 'Peak click rate and raw storage per day',
        chapter: 'ad-click-aggregation',
        facts: [
          { label: 'Ad clicks per day', value: fmtCount(perDay) },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
          { label: 'Size of one click event', value: `${bytes} bytes` },
        ],
        asks: [
          { key: 'qps', label: 'Peak events per second', kind: 'rate', answer: q, factors: [{ value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] },
          { key: 'raw', label: 'Raw events stored per day', kind: 'bytes', answer: raw },
        ],
        steps: [dayStep(perDay, 'Average clicks'), `Peak = × ${peak} ≈ ${fmtRate(q)}`, `Raw per day = ${fmtCount(perDay)} × ${bytes} bytes ≈ ${fmtBytes(raw)}`],
      }
    },
  },
  {
    id: 'hotel',
    title: 'Bookings vs page views',
    chapter: 'hotel-reservation',
    make: (rand) => {
      const rooms = pick([500_000, 1 * M, 5 * M], rand)
      const occ = pick([0.6, 0.7, 0.8], rand)
      const stay = pick([2, 3, 4], rand)
      const views = pick([10, 100], rand)
      const perDay = (rooms * occ) / stay
      const b = perSecond(perDay)
      return {
        type: 'hotel',
        title: 'Reservations per second, and the read load in front of them',
        chapter: 'hotel-reservation',
        facts: [
          { label: 'Rooms across all hotels', value: fmtCount(rooms) },
          { label: 'Occupancy', value: pct(occ) },
          { label: 'Average stay', value: `${stay} nights` },
          { label: 'Detail-page views per booking', value: String(views) },
        ],
        asks: [
          { key: 'book', label: 'Reservations per second', kind: 'rate', answer: b, factors: [{ value: stay, hint: `Off by about ${stay}×: one booking covers ${stay} nights.` }] },
          { key: 'views', label: 'Detail-page views per second', kind: 'rate', answer: b * views },
        ],
        steps: [`Bookings per day = ${fmtCount(rooms)} × ${pct(occ)} ÷ ${stay} nights ≈ ${fmtCount(perDay)}`, dayStep(perDay, 'Bookings'),
          `Views = × ${views} ≈ ${fmtRate(b * views)}: tiny write load, so one database is fine`],
      }
    },
  },
  {
    id: 'email',
    title: 'Email storage per year',
    chapter: 'email-service',
    make: (rand) => {
      const users = pick([100 * M, 500 * M, 1 * B], rand)
      const recv = pick([20, 40, 100], rand)
      const metaKB = pick([20, 50], rand)
      const share = pick([0.1, 0.2], rand)
      const attKB = pick([200, 500, 1000], rand)
      const meta = users * recv * 365 * metaKB * KB
      const att = users * recv * 365 * share * attKB * KB
      return {
        type: 'email',
        title: 'Metadata and attachments stored per year',
        chapter: 'email-service',
        facts: [
          { label: 'Users', value: fmtCount(users) },
          { label: 'Emails received per user per day', value: String(recv) },
          { label: 'Metadata per email', value: `${metaKB} KB` },
          { label: 'Emails with an attachment', value: pct(share) },
          { label: 'Average attachment', value: fmtBytes(attKB * KB) },
        ],
        asks: [
          { key: 'meta', label: 'Metadata per year', kind: 'bytes', answer: meta },
          { key: 'att', label: 'Attachments per year', kind: 'bytes', answer: att, factors: [{ value: 1 / share, hint: `Only ${pct(share)} of emails carry an attachment.` }] },
        ],
        steps: [`Emails per year = ${fmtCount(users)} × ${recv} × 365 ≈ ${fmtCount(users * recv * 365)}`, `Metadata = × ${metaKB} KB ≈ ${fmtBytes(meta)}`,
          `Attachments = × ${pct(share)} × ${fmtBytes(attKB * KB)} ≈ ${fmtBytes(att)}`],
      }
    },
  },
  {
    id: 's3',
    title: 'Replication vs erasure coding',
    chapter: 'object-storage',
    make: (rand) => {
      const pb = pick([10, 100, 500], rand)
      const copies = 3
      const k = pick([4, 6, 8], rand)
      const m = pick([2, 3, 4], rand)
      const data = pb * 1e15
      return {
        type: 's3',
        title: 'Raw disk for each durability scheme',
        chapter: 'object-storage',
        facts: [
          { label: 'Data stored', value: `${pb} PB` },
          { label: 'Replication', value: `${copies} full copies` },
          { label: 'Erasure coding', value: `${k} data + ${m} parity chunks` },
        ],
        asks: [
          { key: 'repl', label: 'Raw disk with replication', kind: 'bytes', answer: data * copies },
          { key: 'ec', label: 'Raw disk with erasure coding', kind: 'bytes', answer: (data * (k + m)) / k },
        ],
        steps: [`Replication: ${pb} PB × ${copies} = ${fmtBytes(data * copies)}`, `Erasure coding: ${pb} PB × (${k} + ${m}) ÷ ${k} = ${fmtBytes((data * (k + m)) / k)}`,
          `It survives losing any ${m} chunks while storing ${((k + m) / k).toFixed(2)}× instead of ${copies}×`],
      }
    },
  },
  {
    id: 'leaderboard',
    title: 'Leaderboard memory and update rate',
    chapter: 'leaderboard',
    make: (rand) => {
      const mau = pick([10 * M, 25 * M, 100 * M], rand)
      const entry = pick([26, 50, 100], rand)
      const dau = pick([2 * M, 5 * M, 20 * M], rand)
      const games = pick([5, 10], rand)
      const peak = pick([3, 5], rand)
      const mem = mau * entry
      const perDay = dau * games
      const q = perSecond(perDay) * peak
      return {
        type: 'leaderboard',
        title: 'Does it fit in one Redis?',
        chapter: 'leaderboard',
        facts: [
          { label: 'Monthly active players', value: fmtCount(mau) },
          { label: 'Bytes per sorted-set entry', value: String(entry) },
          { label: 'Daily active players', value: fmtCount(dau) },
          { label: 'Games per player per day', value: String(games) },
          { label: 'Peak traffic', value: `${peak}× the daily average` },
        ],
        asks: [
          { key: 'mem', label: 'Memory for the monthly board', kind: 'bytes', answer: mem },
          { key: 'qps', label: 'Peak score updates per second', kind: 'rate', answer: q, factors: [{ value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] },
        ],
        steps: [`Memory = ${fmtCount(mau)} × ${entry} bytes ≈ ${fmtBytes(mem)}: one Redis holds it`, `Updates per day = ${fmtCount(dau)} × ${games} = ${fmtCount(perDay)}`,
          dayStep(perDay, 'Average updates'), `Peak = × ${peak} ≈ ${fmtRate(q)}`],
      }
    },
  },
  {
    id: 'payments',
    title: 'Payment rate and ledger size',
    chapter: 'payment-system',
    make: (rand) => {
      const perDay = pick([1 * M, 10 * M, 100 * M], rand)
      const entries = 2
      const bytes = pick([200, 500], rand)
      const years = pick([5, 7, 10], rand)
      const tps = perSecond(perDay)
      const ledger = perDay * entries * bytes * 365 * years
      return {
        type: 'payments',
        title: 'Transactions per second and ledger storage',
        chapter: 'payment-system',
        facts: [
          { label: 'Payments per day', value: fmtCount(perDay) },
          { label: 'Ledger entries per payment', value: `${entries} (double-entry)` },
          { label: 'Size of one ledger entry', value: `${bytes} bytes` },
          { label: 'Kept for (regulation)', value: `${years} years` },
        ],
        asks: [
          { key: 'tps', label: 'Average transactions per second', kind: 'rate', answer: tps },
          { key: 'ledger', label: 'Ledger storage', kind: 'bytes', answer: ledger, factors: [{ value: entries, hint: 'Off by about 2×: every payment writes two entries.' }] },
        ],
        steps: [dayStep(perDay, 'Payments'), `Ledger = ${fmtCount(perDay)} × ${entries} × ${bytes} bytes × 365 × ${years} ≈ ${fmtBytes(ledger)}`,
          'Throughput is modest; the design is about correctness'],
      }
    },
  },
  {
    id: 'wallet',
    title: 'Shards for a wallet',
    chapter: 'digital-wallet',
    make: (rand) => {
      const tps = pick([100_000, 500_000, 1 * M], rand)
      const perNode = pick([1_000, 5_000, 10_000], rand)
      const ops = 2
      const shards = Math.ceil((tps * ops) / perNode)
      return {
        type: 'wallet',
        title: 'How many database shards?',
        chapter: 'digital-wallet',
        facts: [
          { label: 'Transfers per second', value: fmtCount(tps) },
          { label: 'Account updates per transfer', value: `${ops} (debit and credit)` },
          { label: 'Transactions one database node handles', value: `${fmtCount(perNode)} per second` },
        ],
        asks: [
          { key: 'ops', label: 'Account updates per second', kind: 'rate', answer: tps * ops },
          { key: 'shards', label: 'Database shards needed', kind: 'count', answer: shards, factors: [{ value: ops, hint: 'Off by about 2×: each transfer touches two accounts.' }] },
        ],
        steps: [`Updates = ${fmtCount(tps)} × ${ops} = ${fmtRate(tps * ops)}`, `Shards = ${fmtRate(tps * ops).replace('/s', '')} ÷ ${fmtCount(perNode)} ≈ ${shards}`,
          'So most transfers cross shards and need a distributed transaction'],
      }
    },
  },
  {
    id: 'exchange',
    title: 'Orders per second on an exchange',
    chapter: 'stock-exchange',
    make: (rand) => {
      const perDay = pick([100 * M, 1 * B, 5 * B], rand)
      const hours = pick([6.5, 8], rand)
      const peak = pick([5, 10], rand)
      const avg = perDay / (hours * 3_600)
      return {
        type: 'exchange',
        title: 'Peak order rate during trading hours',
        chapter: 'stock-exchange',
        facts: [
          { label: 'Orders per day', value: fmtCount(perDay) },
          { label: 'Trading hours', value: `${hours} hours` },
          { label: 'Peak (open and close)', value: `${peak}× the average` },
        ],
        asks: [
          { key: 'avg', label: 'Average orders per second', kind: 'rate', answer: avg, factors: [{ value: 24 / hours, hint: `Off by about ${(24 / hours).toFixed(1)}×: orders arrive only during ${hours} trading hours, not 24.` }] },
          { key: 'peak', label: 'Peak orders per second', kind: 'rate', answer: avg * peak, factors: [{ value: peak, hint: `Off by about ${peak}×: did you apply the peak factor?` }] },
        ],
        steps: [`Trading seconds = ${hours} × 3,600 = ${(hours * 3_600).toLocaleString('en-US')}`, `Average = ${fmtCount(perDay)} ÷ ${(hours * 3_600).toLocaleString('en-US')} ≈ ${fmtRate(avg)}`,
          `Peak = × ${peak} ≈ ${fmtRate(avg * peak)}`],
      }
    },
  },
]

export const typeById = new Map(TYPES.map((t) => [t.id, t]))

/** Types you can be asked: general ones always, chapter ones once the chapter is read. */
export function availableTypes(readChapters: Set<string>): QuestionType[] {
  return TYPES.filter((t) => !t.chapter || readChapters.has(t.chapter))
}

export const SESSION_LENGTH = 5

/** Five questions, a different type each time where possible. */
export function buildSession(readChapters: Set<string>, seed: number, n = SESSION_LENGTH): Question[] {
  let s = seed >>> 0 || 1
  const rand = () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0
    return s / 2 ** 32
  }
  const types = availableTypes(readChapters)
  const order = types.slice()
  for (let i = order.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1))
    ;[order[i], order[j]] = [order[j], order[i]]
  }
  const out: Question[] = []
  for (let i = 0; i < n; i++) out.push(order[i % order.length].make(rand))
  return out
}
