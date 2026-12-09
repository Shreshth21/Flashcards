import drillJson from '../../content/lld/drill.json'
import { rng } from '../srs/modes'

/**
 * LLD drill: recognise a pattern from a requirement, or the principle a snippet breaks. Each
 * question has one best answer; options that would also be fair are never offered, and the
 * explanation names any close second.
 */
export interface LldQuestion {
  id: string
  type: 'pattern' | 'principle'
  prompt: string
  /** Java snippet for "which principle does this break?". */
  code?: string
  /** Pattern or principle slugs (LLD catalog); the first is the answer before shuffling. */
  options: string[]
  answer: string
  why: string
}

const ALL = drillJson.questions as LldQuestion[]
export const LLD_DRILL_LENGTH = 10
/** Ten questions in random order, each with its options shuffled. */
export function buildLldDrill(seed: number, pool: LldQuestion[] = ALL): LldQuestion[] {
  const rand = rng(seed)
  const shuffle = <T,>(xs: T[]) => {
    const a = [...xs]
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1))
      ;[a[i], a[j]] = [a[j], a[i]]
    }
    return a
  }
  return shuffle(pool)
    .slice(0, LLD_DRILL_LENGTH)
    .map((q) => ({ ...q, options: shuffle(q.options) }))
}

