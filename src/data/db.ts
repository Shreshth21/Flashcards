import Dexie, { type EntityTable } from 'dexie'
import type { CardState, DayPlan, ReviewLog, Settings } from './types'

export interface SettingsRow extends Settings {
  id: 'settings'
  /** Time of the last change, for sync (newest wins). */
  updatedAt?: number
}

export interface MetaRow {
  id: string
  value: unknown
}

export class FlashcardsDB extends Dexie {
  cards!: EntityTable<CardState, 'key'>
  reviews!: EntityTable<ReviewLog, 'id'>
  plans!: EntityTable<DayPlan, 'key'>
  settings!: EntityTable<SettingsRow, 'id'>
  meta!: EntityTable<MetaRow, 'id'>

  constructor(name = 'flashcards') {
    super(name)
    this.version(1).stores({
      cards: 'key, deck, slug, solved',
      reviews: 'id, deck, slug, day, reviewedAt',
      plans: 'key',
      settings: 'id',
    })
    this.version(2).stores({ meta: 'id' })
  }
}

export const db = new FlashcardsDB()
