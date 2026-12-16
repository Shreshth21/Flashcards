import { expect, it } from 'vitest'
import { splitComplexity } from './complexity'

it('splits between parts but never inside brackets', () => {
  expect(splitComplexity('insert O(L²), lookups O(L)')).toEqual(['insert', 'O(L²),', 'lookups', 'O(L)'])
  expect(splitComplexity('O(total chars · 26)')).toEqual(['O(total chars · 26)'])
  expect(splitComplexity('O(min(m, n)) queue')).toEqual(['O(min(m, n))', 'queue'])
})
