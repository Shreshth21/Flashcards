import { describe, expect, it } from 'vitest'
import { isUnreachable } from './index'

describe('isUnreachable', () => {
  it('treats network failures and gateway errors as a paused or down server', () => {
    for (const m of ['Failed to fetch', 'Load failed', 'NetworkError when attempting to fetch resource.', 'Project paused', '503 Service Unavailable', 'Request timed out'])
      expect(isUnreachable(m)).toBe(true)
  })
  it('keeps real errors as errors', () => {
    for (const m of ['Invalid login credentials', 'new row violates row-level security policy', 'JWT expired']) expect(isUnreachable(m)).toBe(false)
  })
})
