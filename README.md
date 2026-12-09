# Flashcards

Mobile-first flashcards for interview revision with spaced repetition: DSA (NeetCode 150), HLD (system design) and LLD (machine coding). Works offline, no account needed.

- What it does today: [docs/FEATURES.md](docs/FEATURES.md)
- How cards are scheduled and ordered (steady solvers vs big imports): [docs/SCHEDULING.md](docs/SCHEDULING.md)
- Design system rules: [docs/DESIGN.md](docs/DESIGN.md)

## Credits

Nine System Design building blocks (circuit breaker, Bloom filter, distributed lock, leader election, write-ahead log, Raft, full-text search, distributed tracing, authorization) are adapted from [system-design-mastery](https://github.com/mannietech15/system-design-mastery), Copyright (c) 2026 Mannie, used under the MIT License. The full license text is in `src/content/licenses/system-design-mastery.txt` and in the app under Settings → Credits.

## Run locally

```bash
npm install
npm run dev        # http://localhost:5173
npm test           # scheduling tests + content validation
npm run check:java # compile every Java solution (needs a JDK)
```

## Deploy

Import the repo on Vercel (framework preset: Vite). `vercel.json` handles client-side routes.

## Adding a problem write-up

Write-ups live in `content/neetcode150/problems/<slug>.json` (the slug must exist in `catalog.json`). The scripts in `scripts/content/` generate them; add to a script or write the JSON directly, then run `npm test`.
