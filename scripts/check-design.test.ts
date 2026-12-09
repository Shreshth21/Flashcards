import { describe, expect, it } from 'vitest'
// @ts-expect-error plain .mjs script without types
import { scan } from './check-design.mjs'

const rules = (src: string) => (scan(src) as { rule: string }[]).map((v) => v.rule).sort()

describe('design lint', () => {
  it('accepts token classes', () => {
    expect(rules(`<div className="rounded-card bg-surface p-4 text-body text-text-muted border-border md:p-5 hover:bg-surface-2 rounded-full" />`)).toEqual([])
  })
  it('flags raw colours', () => {
    expect(rules(`const c = '#3A1A1C'; const d = "rgb(0 0 0)"`)).toEqual(['hex', 'rgb'])
  })
  it('flags arbitrary values', () => {
    expect(rules(`"p-[13px] md:text-[15px] rounded-[18px]"`)).toEqual(['arbitrary', 'arbitrary', 'arbitrary'])
    expect(rules(`"bg-[#143326]"`)).toEqual(['arbitrary', 'hex'])
  })
  it('flags Tailwind palette colours', () => {
    expect(rules(`"text-red-500 bg-slate-800 hover:border-white/20"`)).toEqual(['palette', 'palette', 'palette'])
  })
  it('flags uppercase letter-spaced labels, but not either alone', () => {
    expect(rules(`<h3 className="text-small uppercase tracking-wide">`)).toEqual(['caps-label'])
    expect(rules(`"uppercase" ; "tracking-tight"`)).toEqual([])
  })
  it('flags off-scale type, weight and radius, and deprecated aliases', () => {
    expect(rules(`"text-xs font-medium rounded-xl text-ink border-line-2"`)).toEqual(['off-scale-radius', 'off-scale-text', 'off-scale-weight', 'old-token', 'old-token'])
  })
  it('flags the removed colour names as var() and in CSS, and keeps them banned in ui/ and CSS', () => {
    expect(rules(`stroke="var(--color-ink)" style={{ color: 'var(--color-muted)' }}`)).toEqual(['old-token', 'old-token'])
    const css = `@theme {\n  --color-line: var(--color-border);\n  --color-hard: #ff8a8d;\n}\n.x { color: var(--color-text-muted); }`
    expect((scan(css, { everywhereOnly: true }) as { rule: string }[]).map((v) => v.rule)).toEqual(['old-token', 'old-token'])
    expect((scan(`"text-ink p-[3px] #123456"`, { everywhereOnly: true }) as { rule: string }[]).map((v) => v.rule)).toEqual(['old-token'])
  })
  it('does not confuse new tokens with old aliases', () => {
    expect(rules(`"text-text-muted bg-diff-hard text-on-success-soft border-border-strong"`)).toEqual([])
  })
  it('flags deprecated primitives and raw px font sizes', () => {
    expect(rules(`import { Card } from '../components/ui/legacy'\n<PillChoice />\n<text fontSize={11} />`)).toEqual(['font-size-px', 'legacy-ui', 'legacy-ui'])
  })
})
