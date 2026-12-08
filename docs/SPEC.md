# Flashcards — Product & Technical Spec

A mobile-first web app for revising LeetCode problems as flashcards, starting with the **NeetCode 150**. Built for one specific moment: an hour-long office shuttle ride, on a phone, with patchy signal.

> This is the **plan**: what the app will do and how it will be built. Once code exists, `docs/FEATURES.md` will describe what the app *currently* does, and this spec stays as the design reference.

Design mockups (6 phone screens): https://claude.ai/artifact/KyCNfSzjpGZQREkZEEo6kH

---

## 1. Goals and non-goals

**Goals**

- Revise problems you've already solved, quickly, one-handed, without a laptop.
- Train the skill interviews actually test: recognising the **pattern** from the problem statement, then recalling the **algorithm**.
- Show what's solved vs remaining, broken down by category and tag.
- Decide what to revise each day for you (spaced repetition), so a ride is "open app, start review".
- Work fully offline once loaded.
- Work without an account; sync across devices with one.

**Non-goals (for now)**

- Solving or running code in the app. LeetCode is where you solve; this is where you remember.
- Copying LeetCode's problem text. Every problem has its own short summary plus a link to the original.
- Light mode. The app is dark-only.
- Multi-user features (sharing decks, leaderboards).

---

## 2. Content

### 2.1 Decks

All content belongs to a **deck**: `neetcode150` (problems) and `system-design` (HLD chapters with recap, concept cards, an optional staged design card and diagrams; see FEATURES.md). Later decks (e.g. `lld`) reuse the same scheduling; only the card layout differs. Plans, limits and stats are per deck, and Today, Browse and Stats have a deck switcher.

### 2.2 Categories

Each problem belongs to exactly one category, in NeetCode's roadmap order:

| # | Category | Problems |
|---|---|---|
| 1 | Arrays & Hashing | 9 |
| 2 | Two Pointers | 5 |
| 3 | Sliding Window | 6 |
| 4 | Stack | 7 |
| 5 | Binary Search | 7 |
| 6 | Linked List | 11 |
| 7 | Trees | 15 |
| 8 | Tries | 3 |
| 9 | Heap / Priority Queue | 7 |
| 10 | Backtracking | 9 |
| 11 | Graphs | 13 |
| 12 | Advanced Graphs | 6 |
| 13 | 1-D Dynamic Programming | 12 |
| 14 | 2-D Dynamic Programming | 11 |
| 15 | Greedy | 8 |
| 16 | Intervals | 6 |
| 17 | Math & Geometry | 8 |
| 18 | Bit Manipulation | 7 |

### 2.3 Tags

Each problem also has several **technique tags** in kebab-case, e.g. `two-pointers`, `sliding-window`, `monotonic-stack`, `prefix-sum`, `binary-search`, `bfs`, `dfs`, `dijkstra`, `union-find`, `topological-sort`, `backtracking`, `memoization`, `merge-sort`, `heap`, `trie`, `bit-mask`, `greedy`, `intervals`, `matrix`, `design`. Tags come from a fixed vocabulary in `content/tags.json` so filters stay clean (no `two-pointer` vs `two-pointers`).

### 2.4 What a problem contains

Every problem is one file, `content/neetcode150/<slug>.json`:

| Field | Purpose |
|---|---|
| `id`, `slug` | LeetCode number and URL slug (`11`, `container-with-most-water`) |
| `title`, `difficulty` | Easy / Medium / Hard |
| `category`, `tags[]` | See above |
| `order` | Position within NeetCode's roadmap |
| `summary` | The problem in our own words: 2–4 clear sentences |
| `examples[]` | 1–2 input → output pairs, with a one-line explanation |
| `constraints` | The constraints that matter for choosing an approach |
| `pattern` | 1–3 pattern names + a one-sentence **key insight** (for the optimal approach) |
| `approaches[]` | Every reasonable solution, ordered **worst to best** (see below) |
| `pitfalls[]` | Common mistakes (edge cases, off-by-ones) |
| `links` | `leetcode` URL and `neetcode` URL |
| `visual` | Step data for the visual walkthrough (§6), optional |

Each entry in `approaches[]` has:

| Field | Purpose |
|---|---|
| `name` | e.g. "Brute force", "Sorting", "HashSet" |
| `idea` | One line: what the approach does |
| `time`, `space` | e.g. `O(n²)` / `O(1)` |
| `pseudocode` | 3–8 short lines |
| `java` | A clean Java solution |
| `optimal` | `true` on exactly one approach, the one shown on the flashcard |
| `source` | `notes` (from the owner's handwritten notes) or `added` (filled in by Claude) |

Example: Contains Duplicate has Brute force (nested loops, O(n²) / O(1)) → Sorting (compare neighbours, O(n log n) / O(1)) → HashSet (O(n) / O(n), optimal).

**Content source for solved problems:** the owner's handwritten NeetCode notes (a 100-page PDF of notes plus Java screenshots) are transcribed into `approaches[]`. Gaps the notes leave (a missing complexity, pseudocode, or a better approach that isn't written down) are filled and marked `source: "added"`, so the app can show which approaches are the owner's own. Problems not yet solved are written from scratch. The original handwritten pages are not shown in the app; the typed version is the reference.

The user's own notes ("my gotchas") are **not** content. They're user data (§8) so they sync and never get overwritten by a content update.

**Writing rules for content:** summaries are original, unambiguous, and keep every detail needed to solve (input format, what to return, edge-case rules). Pseudocode is language-neutral, no more than ~40 characters per line so it fits a phone without scrolling. Java matches the pseudocode step for step. All 150 problems are drafted by Claude and reviewed in batches.

---

## 3. Screens

All screens are designed for a 390 px wide phone first, with 44 px minimum tap targets and a bottom tab bar: **Today · Browse · Stats · Settings**. On wider screens the layout centres at phone width with more padding; there is no separate desktop layout.

### 3.1 Today (home)

- Date and title, plus an account button.
- **Sync status strip:** "Saved on this device only · Sign in to sync" when logged out; "Synced · 2 min ago" or "Offline · 3 changes waiting" when logged in.
- **Due card:** number of reviews due today, estimated minutes, number of new cards, chips showing which categories they come from, and a big **Start review** button.
- **Progress:** overall solved / 150 with a bar, then per-category solved / total bars (complete categories turn green). "See all 18 categories" opens Browse.
- When nothing is due: "All done for today" with optional extra actions (category drill, review ahead).

### 3.2 Review session — problem side

- Top bar: close button, progress bar, `4/14` counter.
- The card: difficulty badge, LeetCode number, title, summary, examples (monospace box), key constraints.
- **Open in LeetCode** and **NeetCode video** links on every card.
- A prompt: "Name the pattern in your head first".
- **Reveal** button.

### 3.3 Review session — revealed side

Revealing happens in steps, so you can stop as soon as you know you remember:

1. **Pattern:** pattern chips + key insight sentence.
2. **Algorithm:** the **optimal approach only**, with a **Pseudocode | Java** toggle (pseudocode by default; the choice is remembered). Below it, a "See all 3 approaches" link opens the problem page's Algorithm tab.
3. **Complexity:** time and space tiles for the optimal approach.
4. **My gotcha:** your note for this problem, if any (editable inline).
5. **Visual:** a "Watch it run" link opening the walkthrough (§6), when the problem has one.

Then the rating row: **Again · Hard · Good · Easy**, each showing when the card would come back (`<10 min`, `1 day`, `4 days`, `9 days`). Tapping a rating saves it and moves to the next card. Swipe left/right also moves between already-rated cards.

The session ends on a summary: cards reviewed, how many recalled (Good/Easy) vs missed (Again/Hard), time taken, and the list of missed cards.

### 3.4 Problem page

Opened by tapping any problem in Browse, Stats or Today. Three tabs: **Problem · Algorithm · Visual**, with the LeetCode link in the header.

The **Algorithm** tab opens with a comparison table of every approach (name, time, space; the optimal row highlighted), e.g. `Brute force O(n²)/O(1) → Sorting O(n log n)/O(1) → HashSet O(n)/O(n)`. Below it, each approach is an expandable section, worst to best, with its idea, complexity, and a Pseudocode | Java toggle. Approaches filled in by Claude rather than taken from the owner's notes carry a small "added" marker. Pattern, pitfalls and the user's gotcha note sit at the bottom.

- **Solved problems:** all tabs available, plus the review history for this card (dates and ratings) and its next due date.
- **Unsolved problems:** all tabs are readable too (so you can study a problem before or after attempting it), but the card **never enters review** until it's marked solved. The page has a prominent **Mark as solved** button.

### 3.5 Browse & tracker

- Header: "72 solved · 78 to go".
- Search by title or LeetCode number.
- Status segmented control: **All · Solved · To do**.
- Filter chips: category (multi-select), tags (multi-select, with an **Any / All** switch), difficulty.
- Sort: NeetCode order (default), difficulty, next due, weakest first, recently reviewed.
- Each row: solved circle (tap to toggle), title, difficulty + tags, and an external-link icon to LeetCode.
- Grouped by category when sorted by NeetCode order, with a per-group solved count and a **Mark all solved** action in each group header.
- Filters are remembered between visits.

### 3.6 Stats

- Tiles: current streak, recall rate (last 30 days), total reviews.
- **Days you showed up:** a GitHub-style calendar for the last 16 weeks, coloured by number of reviews.
- **Reviews per day:** a stacked bar chart of the last 14 days, split into recalled vs missed.
- **Weakest categories:** recall rate per category, lowest first.
- **Couldn't recall this week:** problems rated Again or Hard, with miss counts and a **Drill these** button that starts a session with exactly those cards.
- **Solved per day:** when LeetCode sync is on (§9), new solves per day overlaid on the calendar.

### 3.7 Settings

- **Cards per day** (default **5**, any number from 1 to 50). This is the total, new cards included.
- New cards per day (default **1**, counted within the cards-per-day total).
- Session order: **Warm-up mix** (default), **Weakest first**, **Shuffle**.
- Default code view: Pseudocode / Java.
- Day starts at (default 4:00 am), so a late-night session counts for the previous day.
- LeetCode username for auto-marking solves (§9).
- Account: sign in with Google / sign out / last synced.
- Data: export progress as JSON, import JSON, reset progress (with confirmation).
- About: app version, content version.

---

## 4. Marking problems solved

There are three ways:

1. **Tick** the circle on a Browse row or tap **Mark as solved** on the problem page.
2. **Mark all solved** on a category group, for setting up the categories you've already finished.
3. **Automatically** from LeetCode (§9).

After a manual mark, one optional question sets how soon the first review comes: **Solved alone** (first review in ~3 days), **Needed a hint** (~1 day), **Watched the solution** (tomorrow, and the card starts as "hard"). Bulk marks and auto marks use "Solved alone" and spread first reviews across the next week so they don't all land on one day.

Unmarking a problem removes it from review but keeps its history, so re-marking it resumes where it left off.

---

## 5. Spaced repetition and the daily queue

### 5.1 Scheduler

Scheduling uses **FSRS** (Free Spaced Repetition Scheduler) through the `ts-fsrs` library. After each rating, FSRS updates the card's memory state (stability, difficulty) and returns its next due date. The app doesn't implement interval maths itself. Target retention defaults to 90%.

### 5.2 Picking today's cards

Built once at the start of each day (per the "day starts at" setting) and refreshed if new cards become due:

1. **Collect** every solved card whose due date is today or earlier.
2. **Prioritise:**
   1. cards rated **Again** last time
   2. most overdue (in days, relative to their interval)
   3. lowest FSRS retrievability (the ones you're likeliest to have forgotten)
3. **Reserve room for new cards:** take up to the new-cards limit (default 1) of solved-but-never-reviewed cards, oldest-solved first. If none exist, the slot goes to due reviews instead.
4. **Fill the rest** with the prioritised due cards, up to the cards-per-day total (default **5**). Anything that doesn't fit carries to tomorrow, so a missed day never turns into a 60-card pile. After finishing, **Keep going** offers 5 more of the next-most-due cards.
5. **Again** cards from today's session come back later in the same session (~10 min later, or at the end).

### 5.3 Ordering within a session

Priority decides **which** cards; the order is separate, to keep motivation up.

- **Warm-up mix (default):** open with 2 cards you rated Good/Easy last time, then alternate a weak card with a stronger one (never two weak cards in a row), and end on a strong card.
- **Weakest first:** strictly by priority, for interview week.
- **Shuffle:** random.

### 5.4 Other modes

- **Category drill:** pick categories or tags; review all solved cards in them, ignoring due dates. Ratings still count.
- **Drill missed:** from Stats, review exactly the cards missed this week.
- **Interview tomorrow:** every solved card once, weakest first, no cap.
- **Review ahead:** when nothing is due, pull the cards due soonest.

---

## 6. Visual walkthroughs

Each problem can have a step-by-step animation of its optimal solution, shown on the problem page's **Visual** tab and linked from the revealed card.

There aren't 150 hand-built animations. The app ships about **six reusable players**, and each problem's visual is data:

| Player | Used for |
|---|---|
| `array` | arrays/strings with pointers, windows, highlights, bar heights (two pointers, sliding window, binary search, prefix sums, intervals) |
| `stack` | stacks, queues, monotonic stacks, heaps (drawn as a sorted list) |
| `linked-list` | nodes, `next` arrows, pointer labels, rewiring |
| `tree` | binary trees and tries, with node highlights and traversal order |
| `grid` | matrices and DP tables, with cell values and highlights |
| `graph` | nodes and edges, visited sets, distances (BFS, DFS, Dijkstra, topological sort, union-find) |

A visual is a list of steps. Each step is a full snapshot (not a diff), so stepping backwards is trivial:

```json
"visual": {
  "player": "array",
  "input": [1, 8, 6, 2, 5, 4, 8, 3, 7],
  "display": "bars",
  "steps": [
    {
      "pointers": { "L": 0, "R": 8 },
      "range": [0, 8],
      "fill": 1,
      "vars": { "area": 8, "best": 8 },
      "caption": "min(1, 7) × 8 = 8, new best. Left is shorter, so move L right."
    }
  ]
}
```

Controls: previous / next step, **Play** (auto-advance every ~1.2 s), restart, and a step counter. Captions are one or two sentences. Visuals are optional per problem and are added after the core content.

---

## 7. Offline and install

- The app is a **PWA** (installable web app): "Add to Home Screen" opens it full-screen like a native app.
- The app shell and **all content files** are cached on first load, so every screen works with no signal.
- Progress writes go to on-device storage first, always. Network is only needed for sign-in, sync and LeetCode auto-marking.
- When a new version is deployed, the app shows a small "Update available · Reload" bar instead of reloading mid-session.

---

## 8. Accounts, storage and sync

### 8.1 What gets stored

Content (§2) is static and bundled with the app. Only **user data** is stored and synced:

- **Card state**, one per problem: solved flag, solved date, first-solve quality, FSRS state (due, stability, difficulty, reps, lapses, last review), user note ("my gotcha"), updated-at.
- **Review log**, append-only: problem, rating, timestamp, time spent on the card, session id.
- **Settings**.

### 8.2 Logged out (guest)

All user data lives in the browser's **IndexedDB** (via the Dexie library). It persists across visits on that browser on that device. The Settings screen warns that clearing browser data deletes progress and offers JSON export.

### 8.3 Logged in

Sign-in is **Google only**, through **Supabase Auth**. User data is stored in Supabase Postgres, with row-level security so each user can only read and write their own rows.

**First sign-in on a device:** local guest data is uploaded and merged with whatever the account already has:

- review logs are unioned (deduplicated by id)
- card states: for each problem, the one with the latest `updated_at` wins; `solved` is true if either side says true

**After that:** every change is written to IndexedDB immediately and added to an outbox. When online, the outbox is pushed to Supabase and fresh changes are pulled (on app open, on regaining signal, and every few minutes while open). Conflicts follow the same rules as the first merge. Because review logs are append-only, no rating is ever lost; card state can always be rebuilt from the log if needed.

Signing out keeps a local copy unless the user chooses "Sign out and clear this device".

### 8.4 Tables

```
profiles      (user_id PK, leetcode_username, settings jsonb, created_at)
card_states   (user_id, deck, problem_slug, solved, solved_at, solve_quality,
               fsrs jsonb, note, updated_at, PK(user_id, deck, problem_slug))
review_logs   (id uuid PK, user_id, deck, problem_slug, rating, reviewed_at,
               duration_ms, session_id)
```

---

## 9. LeetCode auto-mark (optional)

LeetCode has no official API. Its website uses an unofficial GraphQL endpoint whose `recentAcSubmissionList` query returns a user's recent accepted submissions (title, slug, timestamp) without logging in, capped at about the last 20.

- The user enters their LeetCode username in Settings (the profile must be public).
- A **Supabase scheduled function** runs a few times a day, fetches the recent accepted list for each user with a username, matches slugs against the deck, and marks new ones solved ("Solved alone", solved at the submission time). The browser can't call LeetCode directly (cross-site restrictions), so this has to run on the server.
- Because the cap is ~20, solves older than that are never imported. Setup relies on **Mark all solved** per category (§4) instead.
- The app never asks for a LeetCode password or session cookie.
- If LeetCode changes or blocks the endpoint, auto-mark stops and shows a notice in Settings; everything else keeps working.

This feature requires being signed in.

---

## 10. Tech stack

| Layer | Choice |
|---|---|
| Build | Vite |
| UI | React + TypeScript + Tailwind CSS |
| Routing | React Router |
| PWA | `vite-plugin-pwa` (Workbox) |
| Local storage | IndexedDB via Dexie |
| Scheduling | `ts-fsrs` |
| Charts | Hand-built SVG (the charts are simple; no chart library) |
| Auth + DB + cron | Supabase (Google OAuth, Postgres, Edge Functions with scheduled triggers) |
| Hosting | Vercel, auto-deploy on push to `main` |
| Domain | `dsa.shreshthverma.com` (CNAME to Vercel) |
| Tests | Vitest for queue/scheduling/merge logic; content validated against a JSON schema in CI |

All storage goes through one `Repository` interface (`LocalRepository`, `SyncedRepository`), so the backend could later be swapped for a self-hosted Spring Boot + Postgres service without touching the UI.

**Look:** dark only. Background `#0F1115`, surfaces `#171A21`, accent `#8FA6FF`. Difficulty colours Easy `#5CD6A8`, Medium `#F0B45A`, Hard `#FF8A8D`. Inter for text, JetBrains Mono for code and numbers. Icons are inline stroke SVG.

---

## 11. Repository layout

```
content/
  decks.json                 deck list and metadata
  tags.json                  allowed tag vocabulary
  neetcode150/
    categories.json          category names, order, counts
    <slug>.json              one file per problem
  schema/problem.schema.json
src/
  app/                       routes, layout, tab bar
  screens/                   Today, Review, Problem, Browse, Stats, Settings
  components/                cards, chips, charts, rating row
  visual/                    the six players + step controls
  srs/                       queue building, ordering, FSRS wrapper
  data/                      Repository interface, Dexie + Supabase impls, sync
  content/                   content loading and search index
supabase/
  migrations/                tables + row-level security
  functions/leetcode-sync/   scheduled auto-mark function
docs/
  SPEC.md                    this file
  FEATURES.md                what the app currently does (created with the code)
```

---

## 12. Adding and customising content

- **Add a problem:** add `content/<deck>/<slug>.json`, run `npm run validate`, push. Vercel redeploys and the app picks it up on next load.
- **Add a deck:** add a folder under `content/`, register it in `decks.json`. Non-problem decks (HLD, LLD) can define a different card template; that design is a separate discussion.
- **Customise as a fork (if open-sourced):** everything personal lives in user data, not content, so a fork only needs to edit `content/` and set its own Supabase keys in environment variables. Without Supabase keys the app runs in guest-only mode.

---

## 13. Release plan

Each release is usable on its own.

| Release | Scope |
|---|---|
| **0.1 — Revise on the shuttle** | PWA shell, Today, Review (problem + reveal + rating), Problem page (Problem + Algorithm tabs), Browse with filters and solved toggles, Settings basics, FSRS queue, guest storage. Content for the categories already finished: Arrays & Hashing → Tries (63 problems), all approaches, transcribed from the owner's handwritten notes. |
| **0.2 — All content + stats** | Remaining 87 problems. Stats screen. Session summary. JSON export/import. |
| **0.3 — Visuals** | The six players; visuals for every problem, category by category. |
| **0.4 — Accounts** | Google sign-in, Supabase sync, first-login merge, sync status strip. Custom domain. |
| **0.5 — LeetCode** | Username setting, scheduled auto-mark function. |
| **Later** | HLD / LLD decks. |

**Setup needed from the owner:**

1. Import this repo on Vercel (0.1)
2. Add the CNAME record for the domain (0.4)
3. Create a Supabase project and add its URL and anon key to Vercel (0.4)
4. Create a Google OAuth client and add it to Supabase (0.4)

---

## 14. Open questions

- HLD / LLD deck format: what a "card" is for system design, and how recall is rated.
- Whether to show a daily reminder (requires push notifications, which are limited on iOS for installed web apps).
