import Dexie, { type EntityTable } from 'dexie'
import type { CardState, DayPlan, ReviewLog, Settings } from './types'

interface SettingsRow extends Settings {
  id: 'settings'
}

export class FlashcardsDB extends Dexie {
  cards!: EntityTable<CardState, 'key'>
  reviews!: EntityTable<ReviewLog, 'id'>
  plans!: EntityTable<DayPlan, 'key'>
  settings!: EntityTable<SettingsRow, 'id'>

  constructor(name = 'flashcards') {
    super(name)
    this.version(1).stores({
      cards: 'key, deck, slug, solved',
      reviews: 'id, deck, slug, day, reviewedAt',
      plans: 'key',
      settings: 'id',
    })
  }
}

export const db = new FlashcardsDB()
