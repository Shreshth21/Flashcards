import { useLiveQuery } from 'dexie-react-hooks'
import { useEffect, useState } from 'react'
import { DECK } from '../content'
import { todaysPlan } from './actions'
import { db } from './db'

export interface PlanView {
  day: string
  slugs: string[]
  done: Set<string>
  remaining: string[]
}

/** Today's plan, rebuilt whenever cards, reviews, settings or the plan change. */
export function usePlan(deck = DECK): PlanView | undefined {
  const version = useLiveQuery(async () => {
    const [cards, reviews, plans, settings] = await Promise.all([
      db.cards.where('deck').equals(deck).toArray(),
      db.reviews.count(),
      db.plans.toArray(),
      db.settings.get('settings'),
    ])
    const cardSig = cards.reduce((n, c) => n + c.updatedAt, 0)
    return `${cards.length}:${cardSig}:${reviews}:${plans.map((p) => p.slugs.length).join(',')}:${JSON.stringify(settings ?? {})}`
  }, [deck])
  const [plan, setPlan] = useState<PlanView>()
  useEffect(() => {
    if (version === undefined) return
    let alive = true
    todaysPlan(Date.now(), deck).then((p) => {
      if (alive) setPlan({ ...p, remaining: p.slugs.filter((s) => !p.done.has(s)) })
    })
    return () => {
      alive = false
    }
  }, [version, deck])
  return plan
}
