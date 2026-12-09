# Flashcards

Vite + React + TypeScript + Tailwind v4 PWA. Feature reference: `docs/FEATURES.md`.
Checks before committing: `npm test`, `npx tsc -b`, `npm run lint` (oxlint + design lint), `npm run build`.

## Design system
- Read docs/DESIGN.md before any UI work.
- Use components from src/components/ui. If one doesn't fit, extend it — don't write a one-off.
- No hardcoded colours, no arbitrary Tailwind values, no raw px font sizes; only tokens.
- Tokens live in the `@theme` block of `src/index.css`; colour rules (accuracy thresholds, difficulty and rating colours) in `src/lib/tone.ts`.
- `npm run lint:design` must pass. After migrating a screen, run `npm run lint:design -- --update` so the baseline (`scripts/design-baseline.json`) only shrinks. Never raise it by hand.

## Visual verification
- After UI changes, screenshot affected screens at 390x844 and 1280x800 (Playwright, Chrome /usr/bin/google-chrome) and compare against a 390px baseline; mobile must not change unintentionally.
