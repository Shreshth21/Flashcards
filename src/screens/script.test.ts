import { describe, expect, it } from 'vitest'
import { buildScript, parseImport } from '../data/leetcodeImport'

describe('console script', () => {
  it('collects accepted problems and copies them in the import format', async () => {
    const solvedOnLc = new Set(['two-sum', 'lru-cache', 'word-search-ii'])
    let copied = ''
    const fetch = async (_url: string, init: { body: string }) => {
      const s = JSON.parse(init.body).variables.s as string
      return { json: async () => ({ data: { question: { status: solvedOnLc.has(s) ? 'ac' : null } } }) }
    }
    const copy = (t: string) => {
      copied = t
    }
    const log = () => {}
    const run = new Function('fetch', 'copy', 'console', `return ${buildScript().replace(/;\s*$/, '')}`)
    await run(fetch, copy, { log })
    expect(parseImport(copied).sort()).toEqual([...solvedOnLc].sort())
  })
})
