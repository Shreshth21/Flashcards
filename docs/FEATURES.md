# Features

What the app does today. For the plan and upcoming work, see [SPEC.md](SPEC.md).

## Overview

A mobile-first, dark-only web app for revising the NeetCode 150 as flashcards with spaced repetition. It is local-first: progress is stored on the device (IndexedDB) and the app works offline and without an account. Signing in with email and password backs progress up and syncs it across devices.

## Content

The deck catalog (`content/neetcode150/catalog.json`) lists all 150 problems with LeetCode number, title, difficulty, category and roadmap order, across NeetCode's 18 categories.

All 150 problems have a write-up. Each write-up (`content/neetcode150/problems/<slug>.json`) has an original problem summary, examples, key constraints, technique tags, the pattern with a one-line key insight, pitfalls, and a list of approaches ordered worst to best. Each approach has a name, a one-line idea, time and space complexity, pseudocode, a Java solution, a source: `notes` (the approach is in the owner's notes) or `added` (written to fill a gap), and `codeBy`: `you` when the Java is the owner's own code from his notes, kept verbatim with his names and style, or `claude` when the notes only describe the approach or it was added. Where the owner's code needed a change to compile or be correct, the approach lists each change in plain English under `fixes`. The owner's code lives in `scripts/content/your_code.py`, which the content scripts apply on top of each write-up. Exactly one approach per problem is marked optimal.

A problem added to the catalog without a write-up still appears for tracking with a "write-up coming" label and can be marked solved, but never enters review.

Every problem links to its LeetCode page and to a YouTube search for the NeetCode video.

Every write-up also includes a visual walkthrough (see below), and every approach's Java is checked against test cases (see Development).

## Layout and navigation

The layout adapts to the screen:

- **Phone (under 768 px):** a single column with a bottom tab bar (Today, Browse, Stats, Settings). Dialogs slide up from the bottom.
- **Tablet and laptop (768 px and up):** a left sidebar with the app name, the four sections, a Start review button and a reminder of the keyboard shortcuts. Pages use a wider canvas, and dialogs open centred. Escape closes any dialog.
- **Laptop (1024 px and up):** Today shows the due card and progress side by side; Browse keeps its filters in a permanent side panel; the problem page shows the statement and the approaches side by side (no tabs); the review session shows the problem on the left and the answer on the right; Stats and Settings use two columns.

The review session and problem pages hide the bottom tab bar on phones; the review session also hides the sidebar on larger screens to keep the focus on the card.

## Today

Shows the date, a note that progress is saved on this device, and the day's review card: the number of cards still due today, an estimated time (about 3 minutes per card), how many are already done, the categories they come from, and a Start review button.

When nothing is left it shows "All done for today" (or "Nothing due today") with a **Keep going: 5 more** button that adds the next five most-due cards (or the soonest-due ones if nothing else is due) and starts a session.

When no problem is marked solved yet, it shows a prompt pointing to Browse instead.

Below that is overall progress (solved / 150) and a solved/total bar for each category; complete categories turn green. Tapping a category opens Browse filtered to it.

## Review session

Cards come from today's plan in the order chosen in Settings. Each card shows the difficulty, LeetCode number, title, summary, examples, constraints and the LeetCode / NeetCode links.

Revealing happens in two taps:

1. **Reveal pattern** shows the pattern chips and key insight, and the rating row appears.
2. **Show algorithm** shows the optimal approach with a Pseudocode | Java toggle (the choice is remembered), time and space tiles, the user's gotcha note (editable inline), a **Watch it run** button that opens the visual walkthrough inline (with the approach picker where there are two), and a "See all N approaches" link to the problem page.

Ratings are **Again · Hard · Good · Easy**, each labelled with when the card would next be due. Again sends the card to the end of the current session. Pseudocode wraps to fit the screen; Java scrolls sideways.

Keyboard shortcuts (shown on larger screens): **Space** or **Enter** reveals the next step, **1–4** rate Again/Hard/Good/Easy once the pattern is shown, and **Esc** ends the review. Shortcuts are ignored while typing a gotcha note.

The session ends on a summary: cards reviewed, recalled (Good/Easy on first try) and missed, a list of missed problems, a Keep going button, and Done.

## Problem page

Opened from Browse, Stats or the review session (`/p/<slug>`). The header shows the title, LeetCode number, category and a LeetCode link.

A status bar shows **Solved · next review in N days** with an Unmark option, or a **Mark as solved** button. On phones, Problem, Algorithm and Visual tabs switch between (on laptops the statement and walkthrough sit on the left and the approaches on the right):

- **Problem:** difficulty, tags, title, summary, examples, constraints and links.
- **Visual:** the walkthrough player, with the approach picker when more than one approach is animated.
- **Algorithm:** a comparison table of all approaches (optimal row highlighted), then each approach as an expandable section (optimal open by default) with its idea and Pseudocode | Java toggle. In the Java view a small label above the code says **Your code** or **Claude's code**, and an amber **Fixed from your notes** box under the code lists any changes made to the owner's code. Approaches not from the owner's notes carry an "added" badge. Pattern, pitfalls and the gotcha note follow.

While **Hide solutions until solved** is on (the default) and the problem is not marked solved, the Algorithm and Visual tabs show a short note with a **Show solution anyway** button instead of the content, so an unsolved problem is not spoiled. The Problem tab is always visible.

When the problem has been reviewed, a review history (date and rating) appears at the bottom.

## Visual walkthroughs

Each walkthrough belongs to one approach. Every problem has one, and 55 problems also animate a second approach that works differently (e.g. Trapping Rain Water: prefix/suffix max arrays and two pointers; Number of Islands: BFS and DFS; DP problems: memoised recursion and the table; Course Schedule: DFS cycle check and Kahn's algorithm). When there are two, a picker above the animation switches between them and starts on the optimal approach. Each animation runs on a small example (e.g. Trapping Rain Water on `[0,1,0,2,1,0,1,3,2,1,2,1]`). Every step is a full snapshot with a caption and the key variables at that moment (`lmax = 2 · rmax = 2 · water = 1`).

Steps can show arrays (as boxes or bar charts, with named pointers, a highlighted window and water fill), maps and sets, stacks, queues and deques, linked lists (with forward and backward arrows and labels for pointers like `prev`/`curr`), binary trees and tries (with per-node notes like heights or bounds), grids (including DP tables), graphs (positioned nodes, directed or undirected edges with optional weights, per-node notes like distances or in-degrees), intervals on a timeline (with a cursor for the current time), heaps drawn as trees, and plain values. Cells and nodes are coloured by role: active, comparing, good, bad, done or muted.

Controls: Back, Play/Pause (auto-advances every 1.4 s), Next, a step counter and a slider. With the player focused, the left and right arrow keys step through it.

The walkthroughs are generated by the Python scripts in `scripts/content/visuals/`, which run each algorithm on its example and record a snapshot per step, so the animation always matches the logic. `save(slug, input, steps, approach=…)` attaches a walkthrough to the named approach (the optimal one by default).

## Code display

Code blocks look like an editor: line numbers and One Dark-style syntax colours (keywords purple, function names blue, types yellow, strings green, numbers orange, comments grey italic). Java is highlighted with highlight.js and scrolls sideways when long; pseudocode uses a small built-in highlighter and wraps to fit the screen.

## Marking problems solved

- **Tick** the circle on a Browse row, or use **Mark as solved** on the problem page. A sheet asks how it went: *Solved it alone*, *Needed a hint*, or *Watched the solution*. That answer sets the first review date (it counts as a first rating of Good, Hard or Again).
- **Mark all solved** in a Browse category header marks every unsolved problem in that category after a confirmation. Their first reviews are spread over the coming days at the cards-per-day pace.
- **Unmark** (with confirmation) removes a problem from review but keeps its history and notes; marking it again resumes where it left off.

## Import from LeetCode

An Import page (`/import`, linked from Settings and from the Today screen before anything is marked) marks every NeetCode 150 problem already solved on LeetCode.

- **Laptop and tablet (768 px and up):** five numbered steps, a **Copy script** button with a preview of the script, and a paste box. The script runs in the browser console on leetcode.com while logged in; it asks LeetCode, from LeetCode's own page, whether each of the 150 problems is accepted, then copies `{"flashcardsImport":1,"solved":[…]}` to the clipboard (or prints it if copying fails). Pasting it shows how many problems were found, how many are already marked, a per-category breakdown, and how many days the first reviews will be spread over at the current cards-per-day. **Mark N as solved** marks the new ones the same way as Mark all solved. The paste box also accepts a plain list of problem slugs.
- **Phone:** the same explanation and steps, read-only, with a note that a laptop is needed and a pointer to Mark all solved in Browse.

Problems solved outside the NeetCode 150 are ignored. The app never receives the LeetCode login.

## Browse

Header with solved and to-do counts, a search box (title or LeetCode number), and an All / Solved / To do switch with counts.

On phones a **Filters** sheet offers sort (NeetCode order, difficulty, next due, weakest first), difficulty, category, and tags with a Match any / Match all switch. On laptops the same filters sit in a permanent side panel. Active filters show as removable chips with a Clear button. Filters persist between visits (except the search text).

In NeetCode order the list is grouped by category under sticky headers showing the solved count and a Mark all solved action. Each row has the solved circle, title, difficulty and up to three tags, and a LeetCode link.

## Stats

- Tiles: current streak (consecutive days with a review, counting today or yesterday), recall rate over the last 30 days (share of Good/Easy ratings), and total reviews.
- **Days you showed up:** a 16-week calendar shaded by reviews per day.
- **Reviews per day:** a 14-day stacked bar chart of recalled vs missed.
- **Weakest categories:** the four categories with the lowest recall rate (only categories with at least 3 reviews).
- **Couldn't recall this week:** problems rated Again or Hard in the last 7 days with miss counts, and a **Drill these N now** button that starts a session with exactly those cards, weakest first.

## Settings

- **Cards per day** (1–50, default 5), the total including new cards.
- **New cards per day** (0 to cards per day, default 1).
- **Day starts at** (12–6 am, default 4 am); reviews before then count for the previous day.
- **Session order:** Warm-up mix (default), Weakest first, or Shuffle.
- **Default code view:** Pseudocode or Java.
- **Hide solutions until solved** (on by default): hides the Algorithm and Visual tabs on problems not yet marked solved.
- **Account:** sign in, create an account or reset a password; once signed in, the sync status, **Sync now** and **Sign out** (see Account and sync).
- **Export** downloads all progress as JSON; **Import** merges a JSON export (newest card state wins, review logs are unioned); **Reset all progress** deletes everything after confirmation.
- App version and write-up count.

Changing cards per day, new cards per day or the day start rebuilds today's plan.

## Account and sync

Signing in is optional. Signed out, everything works on this device alone. The Account card in Settings signs in or creates an account with email and password; **Forgot password?** emails a link to `/reset-password`, where a new password is set.

Signing in merges what is already on the device into the account, so nothing is lost. After that, the device syncs on sign-in, at start-up, when the app comes back to the foreground or online, about two seconds after any change (marking solved, rating a card, notes, settings), and on **Sync now**. The account card and the laptop sidebar show "Synced just now", "Syncing…", "Offline. Changes sync when you are back online." or the error. Signing out keeps the progress on the device.

Cards (solved state, scheduling, notes) and settings keep whichever version was changed last; reviews are merged and never duplicated. Day plans stay per device; a settings change from another device rebuilds today's plan. Importing a backup re-sends everything on the next sync. While signed in, **Reset all progress** also deletes the synced copy.

The app talks to two backend-neutral interfaces (`src/sync/types.ts`): `AuthProvider` and `SyncBackend`. The Supabase adapter (`src/sync/supabase.ts`) is the only file that uses the Supabase library, and `src/sync/index.ts` picks it; another backend is a new adapter. Supabase stores each record's JSON in a `data` column in three tables (`cards`, `reviews`, `settings`) with row-level security so each user reaches only their own rows; `supabase/schema.sql` creates them. The project URL and publishable key are built in and can be overridden with `VITE_SUPABASE_URL` and `VITE_SUPABASE_KEY`.

## Scheduling

Scheduling uses FSRS (`ts-fsrs`) with 90% target retention, interval fuzz, no same-day learning steps, and a 180-day maximum interval.

Today's plan is built once per day and stored. It takes up to the new-cards limit of solved-but-never-reviewed cards (oldest solved first), then fills the rest with due cards in priority order: cards last rated Again, then most overdue relative to their interval, then lowest retrievability. Spare slots go to more new cards. Cards that don't fit carry over. If the plan has fewer cards than the daily size and more cards become due (for example after marking problems solved), it tops itself up.

Session order:

- **Warm-up mix:** opens with up to two strong cards (last rated Good/Easy, or never reviewed), follows each weak card (Again/Hard) with a strong one when possible, and puts leftover strong cards at the end.
- **Weakest first:** priority order.
- **Shuffle:** random.

## Offline and install

The app is a PWA: it can be added to the home screen and opens full-screen. The app shell, fonts and all content are precached, so it works without signal. When a new version is deployed, a bar offers **Reload** or **Later** instead of reloading mid-session.

## Development

- `npm run dev` / `npm run build` / `npm run preview`.
- `npm test` runs the scheduling, queue and sync tests (two simulated devices against an in-memory backend) and validates every content file against the catalog and required fields.
- `npm run check:java` compiles every Java approach and runs it against the test cases in `content/neetcode150/tests/<slug>.json` (a slug list limits the run). Tests compare printed results exactly, ignoring order at every level (`~`) or only at the top level (`≈`); design problems are driven by small scripts (helper top-level classes such as a `Node` beside `LRUCache` are renamed so they never clash). Approaches with exponential complexity may time out on the large inputs; those are reported as expected rather than as failures.
- Content is generated by the Python scripts in `scripts/content/` (one per category batch); `vercel.json` rewrites all routes to the app for client-side routing.
