import { useEffect, useRef } from 'react'
import type { RatingName } from '../data/types'
import { isLaptop } from './media'

const RATING_KEYS: RatingName[] = ['again', 'hard', 'good', 'easy']

/**
 * Keyboard shortcuts shared by both reviews: Space, Enter or → reveal the next step, ← steps back,
 * 1–4 rate (once rating is allowed), Esc ends the review. Ignored while typing (a note) and when
 * something focused already used the key (the walkthrough player steps with ←/→).
 */
export function useReviewKeys({
  enabled,
  stage,
  steps,
  canRate,
  setStage,
  onRate,
  onExit,
}: {
  enabled: boolean
  stage: number
  /** Reveal steps on this card: stage runs 0…steps. */
  steps: number
  canRate: boolean
  setStage: (s: number) => void
  onRate: (r: RatingName) => void
  onExit: () => void
}) {
  // The latest callbacks, so the listener never rates with a stale card.
  const latest = useRef({ setStage, onRate, onExit })
  useEffect(() => {
    latest.current = { setStage, onRate, onExit }
  })
  useEffect(() => {
    if (!enabled) return
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement | null
      if (t && (t.tagName === 'TEXTAREA' || t.tagName === 'INPUT' || t.isContentEditable)) return
      if (e.metaKey || e.ctrlKey || e.altKey || e.defaultPrevented) return
      const { setStage, onRate, onExit } = latest.current
      if (e.key === ' ' || e.key === 'Enter' || e.key === 'ArrowRight') {
        if (stage < steps) {
          e.preventDefault()
          setStage(stage + 1)
        }
      } else if (e.key === 'ArrowLeft') {
        if (stage > 0) {
          e.preventDefault()
          setStage(stage - 1)
        }
      } else if (canRate && e.key >= '1' && e.key <= '4' && e.key.length === 1) {
        e.preventDefault()
        onRate(RATING_KEYS[Number(e.key) - 1])
      } else if (e.key === 'Escape') onExit()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [enabled, stage, steps, canRate])
}

/**
 * On laptops, bring a step into view when it is revealed (the column is long, and the new step
 * lands below the fold). Phones keep their own scroll: their rating row is pinned instead.
 */
export function useRevealScroll(stage: number, id: (stage: number) => string) {
  const prev = useRef(stage)
  useEffect(() => {
    const grew = stage > prev.current
    prev.current = stage
    if (!grew || !isLaptop()) return
    const el = document.getElementById(id(stage))
    if (!el) return
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [stage])
}
