import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { ACCURACY_GOOD, ACCURACY_OK, accuracyTone, accuracyToneOf, difficultySoft, difficultyText, ratingSoft, ratingText, toneSoft, toneText } from './tone'

describe('accuracyTone: green >= 80%, amber >= 50%, red below', () => {
  it('uses the documented thresholds', () => {
    expect(ACCURACY_GOOD).toBe(0.8)
    expect(ACCURACY_OK).toBe(0.5)
  })
  it.each([
    [1, 'success'],
    [0.8, 'success'],
    [0.7999, 'warning'],
    [0.65, 'warning'],
    [0.5, 'warning'],
    [0.4999, 'danger'],
    [0, 'danger'],
  ])('%s -> %s', (ratio, tone) => {
    expect(accuracyTone(ratio)).toBe(tone)
  })
  it('is neutral when nothing was answered', () => {
    expect(accuracyTone(Number.NaN)).toBe('neutral')
    expect(accuracyTone(Infinity)).toBe('neutral')
    expect(accuracyToneOf(0, 0)).toBe('neutral')
  })
  it('works on fractions', () => {
    expect(accuracyToneOf(4, 5)).toBe('success')
    expect(accuracyToneOf(3, 5)).toBe('warning')
    expect(accuracyToneOf(2, 5)).toBe('danger')
  })
})

describe('colour mappings', () => {
  it('keeps the Hard rating off the difficulty colours', () => {
    expect(ratingText.hard).not.toMatch(/warning|danger|diff-/)
    expect(ratingSoft.hard).not.toMatch(/warning|danger|diff-/)
  })
  it('keeps difficulty on its own tokens', () => {
    for (const cls of [...Object.values(difficultyText), ...Object.values(difficultySoft)]) expect(cls).toMatch(/diff-(easy|medium|hard)/)
  })
  it('only names colours that exist as tokens in index.css', () => {
    const css = readFileSync(new URL('../index.css', import.meta.url), 'utf8')
    const tokens = new Set([...css.matchAll(/--color-([a-z0-9-]+):/g)].map((m) => m[1]))
    const classes = [toneText, toneSoft, difficultyText, difficultySoft, ratingText, ratingSoft].flatMap((m) => Object.values(m).join(' ').split(' '))
    for (const cls of classes) {
      const name = cls.replace(/^(text|bg)-/, '')
      expect(tokens, `${cls} has no --color-${name} token`).toContain(name)
    }
  })
})
