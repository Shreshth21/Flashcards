import { useCards } from './hooks'
import { backlogCount } from './newOrder'

/** Imported/bulk-marked problems still waiting for their first review. */
export function useBacklog(): number {
  const cards = useCards()
  return cards ? backlogCount([...cards.values()]) : 0
}
