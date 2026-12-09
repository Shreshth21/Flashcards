#!/usr/bin/env node
/*
 * Design lint: keeps screens on the design tokens and shared components (docs/DESIGN.md).
 *
 *   npm run lint:design              check src/ against scripts/design-baseline.json
 *   npm run lint:design -- --update  rewrite the baseline with today's counts (after a migration)
 *   npm run lint:design -- --list    print every violation, not only the failing ones
 *
 * Screens written before the design system still break these rules, so the check is a ratchet:
 * the baseline records, per file and per rule, how many violations exist today. The check fails
 * when a count goes UP, or when a file that is not in the baseline (a new file, or one already
 * migrated to zero) has any violation. Counts going down never fail; run --update to lock in
 * the lower number. When every file is migrated the baseline is empty and every rule is absolute.
 *
 * src/components/ui/ (the primitives own the few raw values, e.g. safe-area padding) and CSS files
 * (src/index.css defines the tokens) are checked only by the rules marked `everywhere`: removed
 * colour names and deleted primitives. Not scanned: tests and ALLOWLIST below.
 */
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'
import { join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = join(fileURLToPath(import.meta.url), '..', '..')
const SRC = join(ROOT, 'src')
const BASELINE = join(ROOT, 'scripts', 'design-baseline.json')

/** Only the `everywhere` rules apply here. */
const EXCLUDE_DIRS = ['src/components/ui/']
/** Files skipped entirely, with the reason. Empty: keep it that way. */
const ALLOWLIST = {}

const PALETTE = 'slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose|black|white'
const COLOR_UTIL = 'text|bg|border(?:-[trblxy])?|ring|ring-offset|fill|stroke|from|via|to|divide|outline|decoration|shadow|accent|caret|placeholder'
const VARIANTS = '(?:[a-z0-9@/-]+:)*' // md:, hover:, enabled:, data-x: …
const START = '(?<![\\w-])' // a class starts at a word boundary that is not a dash
/** Colour names from before the design system (removed from the theme). */
const OLD_COLORS = 'line-2|line|ink-2|ink|muted|easy|medium|hard'

/** Each rule: an id, a regex (global), and the fix to suggest. */
const RULES = [
  {
    id: 'hex',
    re: /(?<![&\w])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])/g,
    fix: 'raw hex colour: use a colour token (bg-surface, text-text-muted, bg-success-soft …)',
  },
  {
    id: 'rgb',
    re: /\b(?:rgba?|hsla?|oklch|oklab)\(/g,
    fix: 'raw colour function: use a colour token',
  },
  {
    id: 'arbitrary',
    re: new RegExp(`${START}${VARIANTS}-?[a-z][a-z0-9-]*-\\[[^\\]\\s'"\`]+\\]`, 'g'),
    fix: 'arbitrary value: use a token or a scale step (text-body, rounded-card, h-13, max-w-phone …), or extend the theme',
  },
  {
    id: 'palette',
    re: new RegExp(`${START}${VARIANTS}(?:${COLOR_UTIL})-(?:${PALETTE})(?:-\\d{2,3})?(?:\\/\\d+)?(?![\\w-])`, 'g'),
    fix: 'Tailwind palette colour: use a semantic colour token',
  },
  {
    id: 'caps-label',
    // Checked per string literal: uppercase and letter-spacing together are the old eyebrow label.
    literal: (s) => /(?<![\w-])uppercase(?![\w-])/.test(s) && /(?<![\w-])tracking-/.test(s),
    fix: 'uppercase letter-spaced label: use <SectionLabel> (sentence case)',
  },
  {
    id: 'font-size-px',
    re: /\bfontSize[:=]\s*\{?\s*['"]?\d/g,
    fix: 'raw font size: use a type token (text-display/title/heading/body/small/micro)',
  },
  {
    id: 'off-scale-text',
    re: new RegExp(`${START}${VARIANTS}text-(?:xs|sm|base|lg|xl|[2-9]xl)(?![\\w-])`, 'g'),
    fix: 'Tailwind font size: use the type scale (text-display/title/heading/body/small/micro)',
  },
  {
    id: 'off-scale-weight',
    re: new RegExp(`${START}${VARIANTS}font-(?:thin|extralight|light|medium|extrabold|black)(?![\\w-])`, 'g'),
    fix: 'weight off the scale: 400 (font-normal), 600 (font-semibold) or 700 (font-bold) only',
  },
  {
    id: 'off-scale-radius',
    re: new RegExp(`${START}${VARIANTS}rounded(?:-[trblse]{1,2})?-(?:xs|sm|md|lg|xl|2xl|3xl|4xl)(?![\\w-])`, 'g'),
    fix: 'Tailwind radius: use rounded-inner (8), rounded-control (12), rounded-card (20) or rounded-full',
  },
  {
    id: 'old-token',
    // The pre-design-system colour names. Their tokens are deleted from src/index.css, so a class or
    // var() using one would silently render nothing: banned everywhere, CSS and src/components/ui included.
    everywhere: true,
    re: new RegExp(`(?:${START}${VARIANTS}(?:${COLOR_UTIL})-(?:${OLD_COLORS})(?:\\/\\d+)?|--color-(?:${OLD_COLORS}))(?![\\w-])`, 'g'),
    fix: 'removed colour name: line->border, line-2->border-strong, ink->text, ink-2->text-2, muted->text-muted, easy/medium/hard->success/warning/danger (or diff-*)',
  },
  {
    id: 'legacy-ui',
    everywhere: true,
    re: /\/ui\/legacy['"]|<(?:DifficultyBadge|PatternChip|PillChoice)\b/g,
    fix: 'deprecated primitive: use the canonical component from components/ui (Card, Badge, Chip, ChipGroup, Segmented)',
  },
]

function walk(dir, out = []) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name)
    if (statSync(p).isDirectory()) walk(p, out)
    else if (/\.(tsx?|jsx?|css)$/.test(name) && !/\.test\.|\.d\.ts$/.test(name)) out.push(p)
  }
  return out
}

const STRING_LITERAL = /'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`/g

/**
 * All violations in one file: [{ rule, line, col, text }]. `everywhereOnly` runs just the rules
 * marked `everywhere` (for CSS and src/components/ui/, which own the raw values but must never use
 * a removed colour name or a deleted primitive).
 */
export function scan(source, { everywhereOnly = false } = {}) {
  const found = []
  const lineStarts = [0]
  for (let i = 0; i < source.length; i++) if (source[i] === '\n') lineStarts.push(i + 1)
  const pos = (idx) => {
    let lo = 0
    let hi = lineStarts.length - 1
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1
      if (lineStarts[mid] <= idx) lo = mid
      else hi = mid - 1
    }
    return { line: lo + 1, col: idx - lineStarts[lo] + 1 }
  }
  for (const rule of RULES) {
    if (everywhereOnly && !rule.everywhere) continue
    if (rule.literal) {
      for (const m of source.matchAll(STRING_LITERAL)) if (rule.literal(m[0])) found.push({ rule: rule.id, ...pos(m.index), text: m[0].slice(0, 60) })
      continue
    }
    for (const m of source.matchAll(rule.re)) found.push({ rule: rule.id, ...pos(m.index), text: m[0] })
  }
  return found
}

function countByRule(list) {
  const c = {}
  for (const v of list) c[v.rule] = (c[v.rule] ?? 0) + 1
  return Object.fromEntries(Object.entries(c).sort(([a], [b]) => a.localeCompare(b)))
}

function main() {
  const args = new Set(process.argv.slice(2))
  const files = walk(SRC)
    .map((p) => relative(ROOT, p).split('\\').join('/'))
    .filter((f) => !(f in ALLOWLIST))
    .sort()

  const current = {}
  const details = {}
  for (const f of files) {
    const everywhereOnly = f.endsWith('.css') || EXCLUDE_DIRS.some((d) => f.startsWith(d))
    const v = scan(readFileSync(join(ROOT, f), 'utf8'), { everywhereOnly })
    if (v.length) {
      current[f] = countByRule(v)
      details[f] = v
    }
  }
  const total = (m) => Object.values(m).reduce((n, r) => n + Object.values(r).reduce((a, b) => a + b, 0), 0)

  if (args.has('--update')) {
    const out = {
      _readme:
        'Design-lint ratchet (scripts/check-design.mjs). Violations per file and rule that existed before the design system. ' +
        'Counts may only go down. After migrating a screen run `npm run lint:design -- --update`; a file at zero drops out and then must stay clean.',
      total: total(current),
      files: current,
    }
    writeFileSync(BASELINE, JSON.stringify(out, null, 2) + '\n')
    console.log(`design baseline written: ${out.total} violations in ${Object.keys(current).length} files`)
    return
  }

  let baseline = {}
  try {
    baseline = JSON.parse(readFileSync(BASELINE, 'utf8')).files ?? {}
  } catch {
    console.error('No scripts/design-baseline.json: every violation fails. Run with --update to create one.')
  }

  const failures = []
  let shrinkable = 0
  for (const [f, counts] of Object.entries(current)) {
    const base = baseline[f] ?? {}
    for (const [rule, n] of Object.entries(counts)) {
      const allowed = base[rule] ?? 0
      if (n > allowed) failures.push({ f, rule, n, allowed })
    }
  }
  for (const [f, base] of Object.entries(baseline)) {
    for (const [rule, allowed] of Object.entries(base)) if ((current[f]?.[rule] ?? 0) < allowed) shrinkable += allowed - (current[f]?.[rule] ?? 0)
  }

  const fixOf = Object.fromEntries(RULES.map((r) => [r.id, r.fix]))
  if (args.has('--list')) {
    for (const [f, list] of Object.entries(details)) for (const v of list) console.log(`${f}:${v.line}:${v.col}  ${v.rule}  ${v.text}`)
  }
  if (failures.length) {
    console.error(`\nDesign lint failed: ${failures.length} new violation group(s). See docs/DESIGN.md.\n`)
    for (const { f, rule, n, allowed } of failures) {
      console.error(`${f}  ${rule}: ${n} (baseline ${allowed})  -> ${fixOf[rule]}`)
      for (const v of details[f].filter((d) => d.rule === rule)) console.error(`    ${f}:${v.line}:${v.col}  ${v.text}`)
    }
    console.error('\nUse a token or a component from src/components/ui. If one is missing, extend the theme or the component; do not raise the baseline.')
    process.exit(1)
  }
  const now = total(current)
  console.log(`design lint ok: ${now} known violations in ${Object.keys(current).length} files (baseline ${total(baseline)}), 0 new.`)
  if (shrinkable > 0) console.log(`${shrinkable} fixed since the baseline: run \`npm run lint:design -- --update\` to lock that in.`)
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) main()
