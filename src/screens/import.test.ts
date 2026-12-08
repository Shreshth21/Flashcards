import { describe, expect, it } from 'vitest'
import { parseImport } from '../data/leetcodeImport'

describe('parseImport', () => {
  it('reads the script output', () => {
    expect(parseImport('{"flashcardsImport":1,"solved":["valid-anagram","contains-duplicate","not-a-problem"]}')).toEqual([
      'contains-duplicate',
      'valid-anagram',
    ])
  })
  it('falls back to finding slugs in plain text', () => {
    expect(parseImport('two-sum, 3sum\nlru-cache')).toEqual(['two-sum', '3sum', 'lru-cache'])
  })
  it('returns nothing for unrelated text', () => {
    expect(parseImport('hello world')).toEqual([])
  })
})
