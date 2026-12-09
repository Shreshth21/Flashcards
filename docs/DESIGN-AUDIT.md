# Design audit: visual consistency

Snapshot of `main` at `ff59597` (9 Dec 2026). Observations and a proposal only: no app code was changed.
Counts come from a scan of every string literal in `src/**/*.ts(x)` (tests excluded), so a class built
conditionally is counted once per literal it appears in. Screenshots are in [`design-audit/`](design-audit/),
taken with Playwright and Chrome at 390×844 (phone, 2× then downscaled) and 1280×800 (laptop) with seeded
progress: 28 DSA problems solved, 2 of 5 cards done today, 2 System Design chapters read and 6 pattern drills.

Contents

1. [Top 10 inconsistencies](#1-top-10-inconsistencies)
2. [Token inventory](#2-token-inventory)
3. [Component pattern inventory](#3-component-pattern-inventory)
4. [Laptop (1280×800), screen by screen](#4-laptop-1280800-screen-by-screen)
5. [Proposal: one canonical set](#5-proposal-one-canonical-set)
6. [Shared components for `src/components/ui/`](#6-shared-components-for-srccomponentsui)
7. [Migration order](#7-migration-order)
8. [Risks: what must keep working](#8-risks-what-must-keep-working)
9. [Screenshot index](#9-screenshot-index)

---

## 1. Top 10 inconsistencies

| # | Inconsistency | Evidence |
|---|---|---|
| 1 | **Six page-header treatments.** The page title moves between tabs: Revise's date overline pushes its title 22 px lower than Browse, Stats, Practice and Settings. At 1280 px the title also jumps 108 px sideways, because Revise and SD Browse use the medium page width and the other tabs use the wide one. Detail-page titles are 15 px (Chapter, a `<span>` with no `<h1>`), 19 px (Problem), 20 px (drills) and 24/30 px (Pattern). | `DeckSwitcher.tsx:31`, `Practice.tsx:37`, `Settings.tsx:112`, `ProblemPage.tsx:56`, `ChapterPage.tsx:71`, `PatternPage.tsx:76`, `PatternDrill.tsx:132`. See [variants-headers.jpg](design-audit/variants-headers.jpg). |
| 2 | **Card shells.** The `<Card>` component (radius 18, p-4) is used 19 times, but about 30 inline copies use other values: radius 22 (17×), 20 (8×), 18 inline (7×), 16 (`2xl`, 11×) and 14 (15×). Padding is p-4, p-5, p-6 or px-5 py-7. ReviseHero overrides `<Card>` itself to radius 22. | [variants-cards.jpg](design-audit/variants-cards.jpg). |
| 3 | **Eleven primary-button recipes.** Heights are 40, 44, 48, 52 and 56 px, radii 8, 12, 14 and 16, weights semibold and bold, and sizes 14, 15 and 16 px. Three different-looking buttons sit within one thumb's reach: Revise's CTA (52/14), the filter sheet's "Show 150" (48/12) and the review's Reveal (56/16). | [variants-buttons.jpg](design-audit/variants-buttons.jpg). |
| 4 | **23 font sizes, 17 of them arbitrary.** 188 of 466 size classes are arbitrary px values. Some are duplicates: `text-sm` and `text-[14px]`, `text-base` and `text-[16px]`, `text-2xl` and `text-[24px]`. Card titles alone come in 15, 16, 17 and 18 px. | §2.2 |
| 5 | **Colours bypass the theme.** There are 82 distinct colour classes and 37 raw hex values in TSX. Status tints are hard-coded in 4–7 files each (`#143326`, `#3A2E14`, `#3A1A1C`, `#B7C5FF`). The destructive red `#E5484D` lives only in `ui.tsx`, the nav background `#13161C` only in `App.tsx`, and the row divider `#1C2029` only in `Browse.tsx`. `Player.tsx` re-types the theme's own hexes 24 times. | §2.1 |
| 6 | **Colour names that mean two things.** The token `hard` (red) is the Hard difficulty, but the Hard rating is amber. Review history paints the rating "hard" red and "easy" green, using difficulty colours. `text-hard` is also used for errors (Account) and the destructive row (Settings). Good/bad thresholds differ too: Stats' weakest-category bars switch at 65 / 80%, drills at 50 / 80%. | `ratings.ts`, `ProblemPage.tsx:144–150`, `Account.tsx:46,119`, `Stats.tsx:155` vs `Practice.tsx:109`. |
| 7 | **Section labels.** `SectionLabel` is used twice; 22 inline copies repeat its classes, and 5 more use 11 px instead of 12. The uppercase tracked label also competes with sentence-case headings that do the same job (PatternList groups at 17 px bold, Stats card titles at 15 px semibold). | `ui.tsx:65`, `grep tracking-[0.06em]` = 26. |
| 8 | **List rows.** There are 10 row treatments. Minimum heights are 32, 40, 44, 48, 52, 56 and 64 px, and three divider colours are in use (`line`, `line-2`, `#1C2029`). Some rows are flat lines, some are bordered tiles on `bg`, and the SD chapter list uses a whole card per row. | [variants-rows.jpg](design-audit/variants-rows.jpg). |
| 9 | **Five "done" markers and three "mark" buttons.** Solved/read shows as an 18 px tinted ring (Browse), a 24 px solid tick (Pattern page, Chapter banner), a 36 px solid circle (Chapters list) or a "Solved ✓" pill (Problem). The action is a 36 px outline pill ("Mark solved", "Mark read") or a full-width 48 px primary ("Mark as read · adds 11 cards"). | [variants-status.jpg](design-audit/variants-status.jpg). |
| 10 | **Two stat-line components and three difficulty styles.** Stats' `StatLine` uses 15 px values, ink by default, no separators, left-aligned. Practice's `DrillStats` uses 13 px values, accent by default, dot separators, centred. Difficulty appears as a dot (Browse), a 12 px tinted pill (Review, Pattern page, DrillPeek) and an 11 px grey `rounded-md` chip (Problem). | `Stats.tsx:320`, `Practice.tsx:112`, `ui.tsx:11`, `ProblemPage.tsx:196`. |

Smaller issues found on the way:

- About 24% of spacing utilities are off the 4 px grid (181 of 745).
- `m-0` appears 145 times. It is redundant, because Tailwind v4's preflight already removes margins.
- Icons come in 10 sizes (11–28 px) with 5 stroke widths.
- Disabled controls use 3 opacities (30/40/50).
- `UpdateBar` and `Sheet` share `z-50`.
- `font-mono` is used for counts and labels 55 times outside code ("0/11 learned", "Ch. 1 · Concept").
- Laptop Revise leaves about 64% of the viewport empty.

---

## 2. Token inventory

### 2.0 Where the theme lives

Tailwind v4: the theme is the `@theme` block in `src/index.css` (lines 22–38). There is no `tailwind.config`. It defines 13 colours and 2 font families, and nothing for type, radius, spacing or shadow, so the Tailwind defaults apply and arbitrary values fill the gaps.

| Token | Value | Uses (class occurrences) |
|---|---|---|
| `bg` | `#0f1115` | bg-bg 24, text-bg 37 (text on accent), bg-bg/20 6, bg-bg/95 3 |
| `surface` | `#171a21` | bg-surface 60, /60 2, /95 1 |
| `surface-2` | `#1f2430` | 38, /60 4 |
| `line` | `#242833` | border-line 74, bg-line 4, divide-line 2 |
| `line-2` | `#2a2f3a` | border-line-2 55, bg-line-2 11 |
| `ink` | `#e8eaf0` | text-ink 69 |
| `ink-2` | `#c9ceda` | text-ink-2 86 |
| `muted` | `#9aa1b2` | text-muted 211, /50 1, border-muted 4 |
| `accent` | `#8fa6ff` | text 56, bg 41, border 7, ring/50 1 |
| `accent-soft` | `#1e2540` | 13, /60 1 |
| `easy` | `#5cd6a8` | text 19, bg 13, /15 2, /20 1, border 4 (+/60 1) |
| `medium` | `#f0b45a` | text 19, bg 7, /10 2, border 2 (+/30, /60) |
| `hard` | `#ff8a8d` | text 19, bg 7, border 4 (+/60 1) |

CSS outside the theme (`index.css`): the code editor uses `#0b0d11` for its background, `#3e4451` for line numbers and `#abb2bf` for text, plus 11 One Dark syntax colours. These are fine as a separate code palette.

### 2.1 Colours outside the theme

Arbitrary colour classes (73 occurrences, 31 values):

| Value | Count | Files | Should be |
|---|---|---|---|
| `text-[#5a6070]` | 10 | Player | faint text (new token or `muted/60`) |
| `text-[#B7C5FF]` | 8 | Practice 2, ModeChooser, ui (PatternChip), Review, EstimationDrill, PatternDrill, ReviewSD | `accent-ink` (text on `accent-soft`) |
| `bg-[#3A1A1C]` (+ lowercase) | 6 | ModeChooser, ui, ratings, EstimationDrill, PatternDrill, Player | `danger-soft` |
| `bg-[#143326]` | 5 | ui, ratings, Player, EstimationDrill, PatternDrill | `success-soft` |
| `bg-[#3A2E14]` (+ lowercase) | 4 | ui, ratings, ReviewSD, Player | `warning-soft` |
| `text-[#FFB3B5]`, `text-[#9FE6C6]`, `text-[#F6CF8A]`, `text-[#C3CEFF]` | 3, 3, 2, 1 | ratings, Player, PatternDrill | `danger-ink`, `success-ink`, `warning-ink`, `accent-ink` |
| `bg-[#2A2113]`, `text-[#F3D9A8]`, `border-[#4A3A1A]`, `bg-[#33290F]` | 3, 2, 1, 1 | problem ("Fixed from your notes"), Import, EstimationDrill | `warning-soft` / `warning-ink` |
| `bg-[#E5484D]`, `hover:bg-[#D93D42]` | 1, 1 | ui (ConfirmSheet) | `danger-solid` |
| `bg-[#13161C]` (/95) | 2 | App (tab bar, sidebar) | `surface` (chrome) |
| `border-[#1C2029]` | 1 | Browse rows | `line` |
| `border-[#3A404D]`, `bg-[#3A404D]` | 2 | Browse checkbox, Player | `line-2` or a `control` token |
| `bg-[#2B3A6B]`, `bg-[#4E66C2]`, `bg-[#24305a]`, `ring-[#4E66C2]`, `border-[#4E66C2]` | 5 | Stats heatmap, Player | accent ramp (heatmap shades) |
| `[#8FA6FF]`, `[#9AA1B2]`, `[#E8EAF0]` | 5 | Player | already `accent`, `muted`, `ink` |

Raw hex in TSX (not in classes): 37 distinct values, mostly SVG `fill`/`stroke` in `visual/Player.tsx`. Of these, `#8fa6ff` appears 13×, `#e8eaf0` 7×, `#0f1115` 6×, `#5cd6a8` 6× and `#9aa1b2` 5×, all theme values typed again. ReviseHero's ring already shows the right way: `var(--color-accent)`.

Alpha and brightness tricks (38): `hover:brightness-110` on primary buttons (17), `brightness-125` (2), `backdrop-blur` (4), and `opacity-30/40/50` for disabled controls (3 different values). Tints of the same colour also differ: `easy/15` vs `easy/20`, `bg/95` vs `surface/95` vs `#13161C/95`.

### 2.2 Typography

Font sizes: 23 distinct values, 466 uses.

| Size | Class(es) | Uses | Main files |
|---|---|---|---|
| 10 | `text-[10px]` | 10 | Player 8, ReviseHero (week letters), PatternDrill |
| 11 | `text-[11px]` | 28 | Stats 9, Player 7, problem 4 |
| 11.5 | `text-[11.5px]` | 1 | Settings (licence text) |
| 12 | `text-xs` | 136 | everywhere |
| 12.5 | `text-[12.5px]` | 2 | sd, Chapters ("Mark read") |
| 13 | `text-[13px]` | 58 | problem, Stats, sd, ui … 23 files |
| 14 | `text-sm` / `text-[14px]` | 116 / 5 | body copy / sd, ChapterPage |
| 15 | `text-[15px]` | 56 | Stats 9, settingsRows 6, sd, problem … |
| 16 | `text-base` / `text-[16px]` | 10 / 1 | CTAs / Chapters row title |
| 17 | `text-[17px]` | 12 | card titles in Practice, sd, Import, PatternList |
| 18 | `text-lg` | 6 | Sheet title, ReviseHero line, empty states |
| 19 | `text-[19px]` | 2 | Problem title, estimation question |
| 20 | `text-xl` | 4 | drill setup titles |
| 22 | `text-[22px]` | 1 | ReviewSD question |
| 24 | `text-2xl` / `text-[24px]` | 6 / 1 | Review title, end screens / Pattern title |
| 26 / 32 | `text-[26px] md:text-[32px]` | 4 | top-level titles (DeckHeader, Practice, Settings, Import) |
| 30 | `md:text-[30px]` | 1 | Pattern title on laptop |
| 34, 40 | arbitrary | 1, 1 | ring numerals |

- **Weights:** `semibold` 166, `bold` 53, `medium` 5 (sidebar links, Browse unsolved titles, problem table), `normal` 1.
- **Line heights:** `leading-relaxed` 49, `leading-snug` 29, `leading-tight` 9, `leading-none` 2.
- **Letter spacing:** `tracking-[0.06em]` 26 (always with uppercase labels), `tracking-tight` 11 (titles, inconsistently: Review's h1 has it, PatternDrill's doesn't), `tracking-wider` 1 (RESET input).
- **Mono for non-code:** `font-mono` 86 uses, 55 of them outside code and Player. Examples: counts ("5/9", "0/11 learned"), chapter tags ("Ch. 1 · Concept") and LC numbers.

### 2.3 Spacing

745 non-zero spacing utilities across 23 distinct steps.

| Step | px | Uses | Mostly | Grid |
|---|---|---|---|---|
| 0.5 | 2 | 40 | py, gap | off |
| 1 | 4 | 100 | gap, mt | ✓ |
| 1.5 | 6 | 63 | gap (45) | off |
| 2 | 8 | 138 | gap (82), px | ✓ |
| 2.5 | 10 | 45 | gap, py | off |
| 3 | 12 | 130 | gap (68), px (36) | ✓ |
| 3.5 | 14 | 24 | gap, px | off |
| 4 | 16 | 93 | gap, px, p | ✓ |
| 5 | 20 | 47 | p (20) | ✓ |
| 6 | 24 | 23 | p | ✓ |
| 7 | 28 | 4 | gap | ✓ (unused step) |
| 8 | 32 | 10 | gap, pt | ✓ |
| 10 | 40 | 2 | | ✓ |
| arbitrary | 2, 3, 5, 9 | 9 | `p-[3px]` (segmented), `gap-[3px]`, `mt-[9px]` | off |

Off-grid: 181 / 745 (24%). Page-level `gap` overrides on `<Page>`: default 4, plus 3, 3.5 and 5 on different screens. Redundant resets: `m-0` 145.

### 2.4 Radius, borders, shadows, z, motion, sizes

- **Radius:** 18 distinct. Surfaces use 10, 12 (`xl` ×70), 14 (×15), 16 (`2xl` ×11), 18 (×10), 20 (×8), 22 (×17) and 24 (`3xl`, sheet). Plus `full` ×49, `lg` 8 ×17, `md` 6 ×15, `sm`, `[3px]` and `[4px]` for charts.
- **Borders and dividers:**
  - Surfaces use `border-line`; controls use `border-line-2`.
  - Row dividers come in three colours: `line` (PatternList, settings `divide-line`), `line-2` (PatternList group top rule) and `#1C2029` (Browse).
  - The dashed `border-line-2` is used for locked chips and the "Solution hidden" card.
- **Shadows:** 2 in total, `shadow-lg` (UpdateBar) and `shadow` (Switch knob). Elevation is otherwise border plus surface, which is consistent and worth keeping.
- **z-index:** `z-10` sticky headers and rating bar (4), `z-40` tab bar and sidebar (2), `z-50` Sheet and UpdateBar (collide).
- **Transitions:**
  - `transition-colors` 26, `transition` 18 (`all`), `transition-transform` 6.
  - Durations are the default 150 ms except Browse's 200 ms fold and the ring's 500 ms inline.
  - Only Browse honours `motion-reduce`.
- **Control heights:** h-8, 9, 10, 11 (×36), 12 (×20), `[52px]` (×13), 14 and `[60px]`: 8 heights for tappable things.
- **Icon sizes:** 11, 14, 15, 16, 17, 18 (×16), 19, 20 (×14 + default), 22 and 28. Stroke widths are 1.9 (default), 2.4, 2.6, 3 and 3.4.
- **Page widths at md+:** `max-w-6xl` (wide, default), `3xl` (medium), `xl`, `lg`, `5xl`, `[640px]` (Settings column) and `[480px]` (phone and sheets).

---

## 3. Component pattern inventory

| Pattern | Variants | Where (file:line) | What differs |
|---|---|---|---|
| **Page header, top level** | 3 | `DeckHeader` (`DeckSwitcher.tsx:24`) for Revise, Browse and Stats; `Practice.tsx:36`; `Settings.tsx:112` | Overline only on Revise (title 22 px lower); subtitle only on Practice; deck pill missing on Practice and Settings; Settings adds `pt-1` on the h1, others on the header. |
| **Page header, detail** | 4 | `ProblemPage.tsx:51`, `ChapterPage.tsx:66`, `PatternPage.tsx:70`, `Import.tsx:55` | Title 19 bold h1 / 15 semibold span / 24→30 bold h1 / 26→32 bold h1; meta under (Problem, Chapter) vs overline above (Pattern); action pill only on Problem. |
| **Session header** (review, drill) | 2 | `Review.tsx:175`, `ReviewSD.tsx:197`, `PatternDrill.tsx:266`, `EstimationDrill.tsx:303`; setup screens `PatternDrill.tsx:128`, `EstimationDrill.tsx:88` | Close button plus progress bar plus `n/N` in mono (same in all four, good); setup screens use a 20 px title instead. |
| **Section label** | 3 | `SectionLabel` `ui.tsx:65` (2 uses); 22 inline 12 px copies; 5 inline 11 px copies (`sd.tsx:59`, `ExampleDiagram.tsx:8`, `Player.tsx:31`, `Stats.tsx:240,253,293`) | Size 12 vs 11; some are `h3`, most are `span`. |
| **Card title** | 4 | 15 px semibold (Stats ×9, PatternPage ×4, ProblemPage, ChapterPage, PaceCard); 17 px semibold (Practice ×2, sd ×2, ModeChooser, Import ×2, ChapterPage); 17 px bold (PatternList groups); 18 px semibold (Today, TodaySD empty cards) | Size and weight. |
| **Card / panel** | 7 | `Card` 18/p-4 (19 uses); inline 22/p-5 (10); 20/p-5 (8: Practice, ModeChooser, Browse filter aside, PatternPage); 22/p-6 end screens (4); 18/p-4 inline (8); 2xl RowGroup (settingsRows, problem table); ReviseHero 22/px-5 py-7 | Radius 16–22, padding 16–28, titles as above. |
| **Inset block** (inside a card) | 5 | `rounded-xl px-3.5 py-3 bg-bg border-line` (examples ×4); `rounded-xl p-3 bg-bg` (Review, Import); `rounded-lg p-2.5 bg-bg border-line-2` (problem:274); `rounded-xl p-4 bg-bg` (EstimationDrill:328); PaceCard `rounded-xl bg-surface-2` | Padding, border colour, bg vs surface-2. |
| **List row** | 10 | Browse problem row `Browse.tsx:356`; PatternList `PatternList.tsx:34`; Pattern page problems `PatternPage.tsx:45`; Settings `settingsRows.tsx:11`; Stats missed `Stats.tsx:172`; Stats progress `Stats.tsx:362`; Stats drill lists `Stats.tsx:242`; ModeChooser tile `ModeChooser.tsx:69`; Weak-spots sheet `ModeChooser.tsx:114`; SolveSheet option `problem.tsx:341`; Chapters card-row `Chapters.tsx:95` | Min-height 32–64; flat vs bordered tile vs card; title 13/14/15/16 px; trailing meta mono vs sans. |
| **Group header in a list** | 3 | Browse sticky category bar (13 px semibold, ink-2, bordered band); PatternList (17 px bold heading); Settings group (12 px uppercase label) | Three ways to head a group of rows. |
| **Button, primary** | 11 recipes | §1 #3; 52/14 bold base ×8 (ReviseHero, Practice ×2, drills); 44/12 bold sm ×5 (sidebar, sd, CatchUp, DrillPeek, Player); 48/12 semibold ×3 (Import, Browse sheet, ChapterPage); 56/16 ×2 (Review, ReviewSD); 40/8 (UpdateBar); 40/12 (Import copy) … | Height, radius, weight, text size, `brightness` hover present or not. |
| **Button, secondary** | 6 | outline `border-line-2` accent text: 44 ×7, 48 ×6; filled `surface-2` (ConfirmSheet Cancel); 40/10 13 px link buttons (`problem.tsx:20,28`); 36 pill (`Chapters.tsx:115`, `ProblemPage.tsx:75`); 36/12 (PaceCard:132) | Fill vs outline; text ink vs accent; pill vs rounded. |
| **Button, ghost / text link** | 5 | `text-[13px] font-semibold text-accent` (Practice, Stats "Show all"); `text-xs font-semibold text-accent` (Stats "Drill now", PatternDrill); `text-xs text-muted` (Browse Clear); `text-[13px] text-muted` (Unmark, Later); underline links (Settings, Reset sheet) | Size 12 vs 13; accent vs muted; underline or not. |
| **Button, destructive** | 2 | ConfirmSheet `tone="danger"` uses `#E5484D` solid; Settings "Reset all progress" row uses `text-hard` (`#ff8a8d`) | Two reds. |
| **Icon button** | 3 | 44 round `bg-surface` (back/close ×9, consistent); 44 square `rounded-xl border` (Browse filter); 44×48 `rounded-xl border-line-2` (Player controls) | Shape. |
| **Chip / pill / badge** | 9 | `Chip` (filters, 36 h, full); `PillChoice` (36 h, full, `line-2` fill); `PatternChip` (accent-soft, 13 px); `DifficultyBadge` (tinted, 12 px, full); MetaChips (`rounded-md`, 11 px, surface-2); "optimal"/"added" (`rounded-md` 11 px); Practice badge (`Review.tsx:296`); weak count (`ModeChooser.tsx:77`, mono, danger tint); estimation type chips incl. dashed "locked" | Radius full vs md; 11/12/13 px; tint recipes repeated by hand. |
| **Tabs / segmented** | 5 | `TextTabs` (Browse, Chapters); `Segmented` (8 uses: Problem/Chapter tabs, code toggle, drill setup, Settings, ModeChooser); `PillChoice` (4); `DeckSwitcher` (full-radius segmented); approach picker `sd.tsx:132`, `Walkthroughs.tsx:19` (bg-bg, radius 10) | Five ways to pick one of N. Segmented and DeckSwitcher differ only in radius and height (36 vs 32). |
| **Inputs** | 4 | Search `Browse.tsx:239` (44, `surface`, `border-line`); date `Settings.tsx:39` (44, `bg`, `line-2`); RESET `Settings.tsx:377` (48, mono); estimation `EstimationDrill.tsx:193,200` (48, mono 17/15 px) + native `<select>` | Height, bg, border token, font. |
| **Stepper / Switch** | 1 each | `settingsRows.tsx` stepper (44 round buttons); `Switch` `ui.tsx:162` | Consistent. |
| **Sheet / modal** | 1 (+ in-sheet variance) | `Sheet` `ui.tsx:76`; `ConfirmSheet` `ui.tsx:114` used 6× (+GoalCard); `DrillPeek` stacks a Sheet over the drill | Shell is consistent. Inside: action rows are bg-bg bordered tiles (SolveSheet), bordered rows plus one accent row (Weak spots), or a full-width primary (Filters). |
| **Stat line / tile** | 3 | `StatLine` `Stats.tsx:320` (15/12, ink default, boxed strip at top); `DrillStats` `Practice.tsx:112` (13 px, accent default, dot separators, centred); PaceCard rows (`~7 days` in mono-ish semibold, `Stats` header right meta) | Value size, default colour, separators, alignment. |
| **Progress** | 4 bar heights + ring + mini bars | `ProgressBar` h-1 (PatternList, Stats progress), h-1.5 (Chapters, Stats weakest, sessions), h-2 (default), h-2.5 (EstimationDrill); `Ring` 132/9 (ReviseHero); Stats drill mini-bars `h-7`, heatmap, 14-day bars | Track colour `line` throughout (good); 4 heights. |
| **Empty states** | 5 | Today/TodaySD `Card` + 18 px title + primary 52; Review/drills end `22/p-6` centred card + 24 px title; ProblemPage "Solution hidden" dashed card + 17 px; Stats `p text-sm muted` alone; Browse "No problems match" `p` | No shared pattern. |
| **Toast / update bar** | 1 | `UpdateBar` `App.tsx:120` (2xl radius, `shadow-lg`, top) | Only shadowed surface in the app; shares z-50 with sheets. |
| **Bottom tab bar** | 1 | `App.tsx:47` (`#13161C/95` + blur, 11 px labels, 22 px icons); sidebar `App.tsx:70` (`#13161C`, 14 px medium, 20 px icons) | Nav colour is not a token; tab label size is used nowhere else. |
| **Done / solved marker** | 5 | §1 #9 | Size 18/24/36, tinted vs solid, ring vs pill. |
| **Difficulty** | 3 | dot (`Browse.tsx:40`), `DifficultyBadge`, MetaChips | §1 #10. |
| **Rating colours** | 2 systems | `ratings.ts` buttons (Again red, Hard amber, Good green, Easy blue); Review history (`ProblemPage.tsx`) colours ratings with the `easy`/`medium`/`hard` difficulty tokens | "hard" is amber in one place and red in another. |

---

## 4. Laptop (1280×800), screen by screen

These are observations only. At 768 px and up, the sidebar is 224 px wide and the content uses `md:max-w-6xl` (wide) or `3xl` (medium).

| Screen | Current behaviour | Main problems |
|---|---|---|
| **Revise** (DSA and SD) | Medium column (768) centred in the content area; hero is ring left and text right; week strip under it. | Content ends at about y = 290 of 800, leaving 64% of the viewport empty. Title sits 108 px further right than on Browse, Stats and Settings, so it jumps when switching tabs. The "2 of 5" count appears in the ring and again in the text. The CTA stretches to 355 px. [laptop-revise-dsa](design-audit/laptop-revise-dsa.jpg) |
| **Browse, DSA problems** | Wide: sticky 260 px filter panel plus list. | Works. The pattern name is right-aligned about 500 px from the title (long eye travel). The filter chip cloud is taller than the viewport and scrolls inside the panel. |
| **Browse, Patterns** | Wide: two-column row grid under full-width group headings. | Good use of width. |
| **Browse, SD Chapters** | **Medium** column of card-rows. | Switching the deck pill on the same tab changes page width and title position (x 192 → 300). Each row is a full card, which is heavy next to DSA's flat rows. |
| **Browse, SD Building blocks** | Medium width, two columns. | Cards are about 370 px wide, so blurbs wrap to 3 lines and "Mark read" squeezes the text while the sides stay empty. |
| **Problem page** | Two columns: statement and walkthrough left, approaches right. | Good. The 19 px title looks small on a 1000 px canvas; the "Solved" pill sits far right. |
| **Chapter page** | Two columns: recap and notes left, cards right. | The 15 px title reads like a list row, not a page title. |
| **Pattern page** | Two columns (1.15 : 1). | Good. Its 30 px title is twice the Chapter page's, for the same kind of page. |
| **Practice** | Wide two-column grid. | Uneven heights: Estimation drill sits alone on the right and ends at y ≈ 255 with a void below, while Pattern drill and Revise differently stack on the left. |
| **Stats** | Wide; stat strip full width; Pace card full width; card pairs side by side. | The Pace card's `min-h-[236px]` with two short columns leaves an empty band. Paired cards (heatmap and bars) have unequal heights. |
| **Settings** | Two columns of groups (left: load, reviews, goals; right: account, data, about). | Fine; left column is longer. |
| **Review session** | No sidebar; two panes inside `max-w-6xl`: problem left, answer right. | After Reveal, the right pane holds pattern and ratings in the top 330 px; below is empty while the left pane scrolls. |
| **Pattern drill** | Two panes (`max-w-6xl`): statement left, options right. | Fine; right pane empty below the options. |
| **Estimation drill** | Two panes (`max-w-5xl`). | The question card is short; about 60% of the viewport is empty. |
| **Sheets** | Centred 480 px dialog, radius 24, no handle. | Consistent; good. |

---

## 5. Proposal: one canonical set

**Design direction.** The frontend-design skill was used here. The app is a private study tool for one developer, revising interview patterns on a phone during a shuttle ride and occasionally on a laptop. The dark, low-glare palette fits that use and is kept. Two changes follow from the skill's warnings about generic patterns:

- **No uppercase tracked eyebrows, no mono for non-code numbers.** Labels become quiet sentence case. Numbers use Inter's tabular figures, and mono is kept for code, so code stands out more.
- **One place for boldness: the Revise hero.** Everything else gets quieter and more regular: one card, one row, one button height per job.

### 5.1 Colour tokens (semantic)

Keep the hexes; rename by role. Old names stay as aliases during migration (see §7, step 0).

| Token | Value | Replaces |
|---|---|---|
| `bg` | `#0f1115` | `bg` |
| `surface` | `#171a21` | `surface`, `#13161C` (nav chrome, use `surface/95` + blur) |
| `surface-2` | `#1f2430` | `surface-2` (raised: chips, hover, segmented thumb) |
| `inset` | `#0f1115` (alias of bg) | `bg-bg` inside cards (examples, tiles, inputs) |
| `border` | `#242833` | `line`, `#1C2029` |
| `border-strong` | `#2a2f3a` | `line-2`, `#3A404D` |
| `text` | `#e8eaf0` | `ink`, `#E8EAF0` |
| `text-2` | `#c9ceda` | `ink-2` (body copy in cards; 86 uses, worth keeping as a third level) |
| `text-muted` | `#9aa1b2` | `muted`, `#9AA1B2`; `#5a6070` → `text-muted/60` |
| `accent` | `#8fa6ff` | `accent`, `#8FA6FF` |
| `accent-soft` / `accent-ink` | `#1e2540` / `#b7c5ff` | `accent-soft`; `#B7C5FF`, `#C3CEFF` |
| `success` / `-soft` / `-ink` | `#5cd6a8` / `#143326` / `#9fe6c6` | `easy`, `#143326`, `#9FE6C6`, `easy/15`, `easy/20` |
| `warning` / `-soft` / `-ink` | `#f0b45a` / `#3a2e14` / `#f6cf8a` | `medium`, `#3A2E14`, `#2A2113`, `#33290F`, `#F6CF8A`, `#F3D9A8`, `medium/10` |
| `danger` / `-soft` / `-ink` | `#ff8a8d` / `#3a1a1c` / `#ffb3b5` | `hard` (as error/negative), `#3A1A1C`, `#FFB3B5` |
| `danger-solid` | `#e5484d` | `#E5484D`, `#D93D42` (hover = `brightness-95`) |
| `diff-easy` / `diff-medium` / `diff-hard` | → `success` / `warning` / `danger` | Difficulty dots and badges only. |
| `rate-again` / `rate-hard` / `rate-good` / `rate-easy` | → danger / warning / success / accent | `ratings.ts`, Review history (which today wrongly uses difficulty colours). |
| `heat-1…4` | `#24305a`, `#2b3a6b`, `#4e66c2`, `#8fa6ff` | Stats heatmap and Player highlights |

Also: one good/ok/bad threshold rule (≥ 80% success, ≥ 50% warning, else danger) shared by Stats and Practice. `Player.tsx` SVG reads `var(--color-*)` instead of 24 typed hexes.

### 5.2 Type scale (Inter, 5 steps + micro)

| Step | Size / line height | Weight | Use | Replaces |
|---|---|---|---|---|
| `display` | 28/34 (md: 32/38), tracking-tight | 700 | Top-level page titles; ring numeral uses `display` scaled ×1.4 as the one exception | 26/32, 24/30, `text-2xl`, 34, 40 |
| `title` | 20/26 | 700 | Detail-page titles, review card title, drill question, sheet titles, end-screen headings | 15 (Chapter), 19, `text-xl`, 22, 24, `text-lg` (Sheet) |
| `heading` | 16/22 | 600 | Card titles, group headings, primary buttons | 15 (Stats), 16, 17 (×12), 17 bold, `text-lg`, `text-base` |
| `body` | 15/22 | 400 (600 for emphasis) | Paragraphs, row titles, inputs | `text-sm` (×116), `text-[14px]`, `text-[15px]` |
| `small` | 13/18 | 400 / 600 | Secondary lines, meta, section labels, chips, link buttons, stat labels | `text-xs` (×136), `text-[13px]`, 12.5, 11.5 |
| `micro` | 12/16 | 600 | Badges, chart axes, tab-bar labels only | `text-[11px]`, `text-[10px]` |

Weights: 400, 600 and 700 only; drop `font-medium` (5 uses). `tracking-tight` on `display` and `title` only.

### 5.3 Spacing (4 px grid)

Use steps 1, 2, 3, 4, 5, 6, 8 and 10 (4–40 px). Map 0.5 → 1 (or a fixed control height instead of py), 1.5 → 1 or 2, 2.5 → 2 or 3, 3.5 → 3 or 4. The only allowed sub-grid values are 2 px gaps inside charts.

- **Page:** px-4 (md: px-8). Vertical gap 6 between blocks, 4 inside a block. No per-screen `gap-3`/`3.5`/`5` overrides.
- **Card:** p-4 (md: p-5); gap 3 between items.
- **Row:** px-4, min height 48 (12), compact 40 (10) for read-only stats.

### 5.4 Radii (3 + full)

| Token | px | Use | Replaces |
|---|---|---|---|
| `radius-sm` | 8 | Badges, inset code chips, segmented thumb, chart bars | `md` 6, `lg` 8, 10, 3, 4 |
| `radius-md` | 12 | Buttons, inputs, inset blocks, tiles | `xl` 12, 14, `2xl` 16 |
| `radius-lg` | 20 | Cards, row groups, sheets (top corners), update bar | 18, 20, 22, `3xl` 24 |
| `full` | — | Pills (Chip, deck switcher), icon buttons, dots | `full` |

### 5.5 Shadows (1)

`shadow-overlay: 0 12px 32px rgb(0 0 0 / .45)` for anything floating: laptop sheets and the update bar. Everything else keeps elevation by surface plus border (the current, good practice). The Switch knob keeps its hairline shadow.

Z scale: `z-sticky 10`, `z-nav 40`, `z-sheet 50`, `z-toast 60`.

### 5.6 Components

| Canonical | Spec | Replaces |
|---|---|---|
| **Button** `variant` × `size` | Variants: `primary` (accent fill, bg text), `secondary` (surface-2 fill, border-strong, text colour), `ghost` (no box, accent text; `tone="muted"` for Later/Unmark/Clear), `danger` (danger-solid). Sizes: `lg` 52 (one screen CTA), `md` 44 (default, sheets, sidebar), `sm` 36 (inline row actions). All radius-md, `heading` 16 for lg, `small`/600 for sm. One disabled style (opacity 40). | 11 primary recipes, 6 secondary, 5 text-link styles, 2 destructive reds |
| **IconButton** | 44 round, surface, text-2 | Back/close ×9, filter square, Player controls |
| **Card** | surface, border, radius-lg, p-4/md:p-5; optional `Card.Header` (heading + right slot for meta or ghost action) | `Card` 18/p-4, inline 22/20/18 shells, ReviseHero override, end-screen 22/p-6 |
| **Inset** | inset bg, border, radius-md, p-3 | 5 inset recipes (examples, signals, worked solution, licence, PaceCard boxes) |
| **RowGroup** | Card with `divide-y divide-border`, no padding, optional `SectionLabel` above and footnote below | settingsRows `Group`, problem approach table wrapper; also the container for Weak spots, SolveSheet options, ModeChooser tiles, Pattern page problems, Stats lists |
| **ListRow** | min-h 48 (compact 40), px-4; leading slot (CheckMark, dot, icon), title `body`, subtitle `small` muted, trailing `small` tabular-nums muted (+ chevron or action) | 10 row recipes; Browse and PatternList rows become `ListRow` in a flat list (border-bottom), the rest sit in `RowGroup` |
| **PageHeader** | `top` mode: `display` title + deck switcher on one row, optional subtitle **below** (date on Revise, description on Practice), so the title is at the same y on every tab. `detail` mode: IconButton back + `title` (an h1) + meta line `small` muted + optional `sm` button. | DeckHeader, Practice/Settings/Import headers, Problem/Chapter/Pattern/drill-setup headers |
| **SectionLabel** | `small` 600 text-muted, sentence case, no tracking | `SectionLabel` + 27 inline uppercase labels (12 and 11 px) |
| **Chip** (+ `ChipGroup` single/multi) | h-8, full, border-strong; selected = surface-2 fill + text (not accent fill) | `Chip`, `PillChoice`, estimation type chips |
| **Badge** `tone` | h-6, px-2, radius-sm, `micro`; tones neutral / accent / success / warning / danger / dashed | DifficultyBadge, MetaChips, PatternChip, optimal / added, Practice badge, weak count, chapter kind |
| **Difficulty** | `dot` in lists, `Badge` with `diff-*` tone elsewhere | 3 styles |
| **CheckMark** | 20 px circle: done = success-soft fill + success tick; not done = 1.5 px border-strong ring | 5 done-markers; the Problem "Solved" pill becomes `Button sm secondary` with a success tick |
| **StatLine** | values `heading` 600 tabular-nums, labels `small` muted, optional dot separators, `align` start/center, `tone` per value | Stats `StatLine`, Practice `DrillStats`, PaceCard figures |
| **ProgressBar / ProgressRing** | bar heights 4 (in rows) and 6 (session headers), track `border`; ring for Revise only | 4 bar heights |
| **TextTabs** | Page-level view switch (Problems / Patterns, Chapters / Building blocks) | unchanged |
| **Segmented** | In-page sections and option choices; h-10, radius-md, thumb surface-2; `size="sm"` (h-8, full radius) is the DeckSwitcher | Segmented, DeckSwitcher, approach picker ×2 |
| **TextField / Select** | h-11, inset bg, border-strong, radius-md, `body`; `mono` only for numeric answers | 4 input recipes |
| **Sheet / ConfirmSheet** | Unchanged API; title `title`; buttons `Button md`; lists inside use `RowGroup` | in-sheet variance |
| **EmptyState** | Card with `heading`, `body` text-2, one Button | 5 empty-state recipes |
| **Toast** (UpdateBar) | surface-2, border-strong, radius-lg, `shadow-overlay`, `z-toast` | UpdateBar |
| **TabBar / SideNav** | `surface/95` + blur; labels `micro` | `#13161C` |

---

## 6. Shared components for `src/components/ui/`

Split today's `ui.tsx` (263 lines) into a folder: one file per primitive plus `index.ts`.

| Component | Used by |
|---|---|
| `Page` (widths: `reading` 720 and `wide` 1120 only) | every screen |
| `PageHeader` (top / detail) | Revise, Browse, Stats, Practice, Settings, Import, Problem, Chapter, Pattern, drill setup screens |
| `Button`, `IconButton` | all |
| `Card`, `Inset`, `RowGroup`, `ListRow` | Revise, Practice, Stats, Browse (rows), Chapters, PatternList, Pattern page, Problem, Chapter, Settings, sheets |
| `SectionLabel` | Problem, Chapter recap, Review, drills, Settings, Stats, sheets |
| `Chip`, `ChipGroup`, `Badge`, `DifficultyDot`, `CheckMark` | Browse, Problem, Pattern page, Review, drills, Chapters, Chapter page, ModeChooser |
| `StatLine`, `ProgressBar`, `ProgressRing` | Revise (ring, StatLine for streak), Practice, Stats, Chapters, PatternList, sessions |
| `TextTabs`, `Segmented` (+ DeckSwitcher as a preset) | Browse, Chapters, Problem, Chapter, code toggles, Settings, drill setup, ModeChooser |
| `TextField`, `Select`, `Switch`, `Stepper` | Browse search, Settings, Account, EstimationDrill, Reset sheet |
| `Sheet`, `ConfirmSheet` | Browse, Problem, Chapter, Settings, GoalCard, ModeChooser, DrillPeek, SolveSheet |
| `EmptyState`, `Toast` | Revise, Review / drill end screens, Stats, Browse; App |

Tokens go in `index.css` `@theme` (colours, `--radius-*`, `--text-*` with line heights, `--shadow-overlay`), so the components use plain utilities (`rounded-lg`, `text-title`) and no arbitrary values.

---

## 7. Migration order

0. **Tokens, no visual change.**
   - Add the semantic tokens to `@theme`, keeping the old names as aliases (`--color-ink: var(--color-text)` etc.).
   - Add `--text-*`, `--radius-*` and `--shadow-overlay`.
   - Add a CI grep that fails on new `[#` colour classes and `text-[Npx]` outside `visual/`.
1. **Revise (first, as planned for the redesign).** `Today`, `TodaySD`, `ReviseHero`, `WeekStrip`, `CatchUp`, `GoalLine` and the new `PageHeader` (date moves under the title). Feedback to carry into the redesign (recorded here only, not acted on in this audit):
   - Content is stacked at the top with the bottom third empty; on laptop, 64% is empty.
   - The "x of y" count appears inside the ring and again in the text.
   - The 7-day strip doesn't say when the week starts. The owner's week runs Wednesday to Tuesday, so it should read as a rolling last 7 days with clear weekday labels. Today's one-letter labels (W T F S S M T) repeat S and T.
   - Overall it looks bland. This is the one place to spend boldness (§5).
2. **Top-level headers everywhere.** Put `PageHeader` on Browse, Stats, Practice and Settings, and give every tab the same Page width. This fixes the title jump in one small change.
3. **Practice.** `Card`, `StatLine` (replaces `DrillStats`), `RowGroup` for ModeChooser tiles and the Weak spots sheet, `Button lg`.
4. **Stats.** `Card.Header`, `StatLine`, `ListRow compact`, rating and threshold tokens, heatmap tokens. PaceCard keeps its reserved height.
5. **Browse + PatternList + Chapters.** `ListRow`, one group-header style, `CheckMark`, `DifficultyDot`, `ChipGroup`, flat rows for SD chapters.
6. **Detail pages.** Problem, Chapter and Pattern get `PageHeader detail`, `Inset`, `Badge`, the CheckMark/solved button and `SectionLabel`.
7. **Settings and Account.** Already closest to the target; move `Group` to `RowGroup`, labels to sentence case, the danger row to the `danger` token.
8. **Review, ReviewSD, PatternDrill, EstimationDrill.** `Button lg` for Reveal and Check, `rate-*` tokens, option buttons on `ListRow` tile styling, inputs.
9. **Sheets, DrillPeek, UpdateBar, nav chrome, then `Player.tsx` SVG colours.** Last, because Player is 807 lines of drawing with the most raw hex.

After each step: update FEATURES.md where it describes visuals (e.g. "small uppercase section labels", "difficulty as small muted chips"), and re-run the screenshot script at both sizes.

---

## 8. Risks: what must keep working

| Piece | Why it matters during migration | Rule |
|---|---|---|
| **`DeckPanes`** (`components/DeckPanes.tsx`) | Revise (and the other deck-aware screens) mount both decks and hide one, so a deck switch has no remount. Any header or card is rendered twice. | `PageHeader` stays inside each pane, and both panes must put the title at the same y (FEATURES promises this). No `id` attributes in shared components without `useId`. Keep the 400 ms warm-up. |
| **`data/cache.ts`** (`useCachedLiveQuery`) | Screens start from the last result instead of an empty frame; keys are strings like `practice:drill`. | Shared components take data as props; they never run their own queries. Keep every existing cache key when moving code. |
| **Scroll restoration** (`lib/scroll.ts`) | Back restores the offset per history entry; it relies on the page reaching the same height on remount. | Keep reserved heights (`PaceCard min-h-[236px]`, background-computed Stats) and don't add enter animations that change height. |
| **Sheet scroll lock** (`lockScroll`/`unlockScroll`, ref-counted, layout effect) | Freezes the page on iOS; stacked sheets (DrillPeek over a drill, ConfirmSheet over Settings) depend on the count. | Every modal goes through `Sheet`. No second modal primitive. Keep the `useLayoutEffect` timing. |
| **`ConfirmSheet`** | 7 call sites depend on `tone`, `disabled` (Reset waits for "RESET") and the busy state. | Restyle only; keep the props. Its danger button moves to `danger-solid` with no behaviour change. |
| **`DrillPeek`** | Opens a sheet over a running drill with "Open full page"; the drill must resume on Back. | Don't move drill state out of `tabSession`; keep the sheet's two buttons and their navigation. |
| **`data/tabSession.ts`** | Review, pattern drill and estimation drill resume from `sessionStorage` keys (`drill:patterns:session`, `drill:estimation:session`, review step and open sections). | Don't rename keys or the shape of the saved state when splitting Review into components. Practice's `clearFinishedDrills` reads the same keys. |
| Browse sticky headers and fold | `sticky top-0 z-10` plus the `grid-rows` transition; laptop filter panel `lg:sticky lg:top-8`. | Keep `z-sticky` below `z-nav`; `ListRow` must not add margins that break the fold. |
| Review rating bar | Pinned to the bottom on phones (`pb-[max(0.75rem,env(safe-area-inset-bottom))]`, `z-10`). | Keep safe-area padding; check with the tab bar hidden. |
| `iosViewportFix.ts`, `.pt-safe` / `.pb-safe` | Standalone PWA layout on iOS. | `Page` and `TabBar` keep these classes. |

---

## 9. Screenshot index

All in `docs/design-audit/` (JPEG, about 2.4 MB in total).

**Variant boards (start here):**
[variants-headers.jpg](design-audit/variants-headers.jpg),
[variants-cards.jpg](design-audit/variants-cards.jpg),
[variants-buttons.jpg](design-audit/variants-buttons.jpg),
[variants-rows.jpg](design-audit/variants-rows.jpg),
[variants-status.jpg](design-audit/variants-status.jpg).

| Screen | Phone (390×844) | Laptop (1280×800) |
|---|---|---|
| Revise DSA (2 of 5 done) | [phone-revise-dsa](design-audit/phone-revise-dsa.jpg) | [laptop-revise-dsa](design-audit/laptop-revise-dsa.jpg) |
| Revise SD | [phone-revise-sd](design-audit/phone-revise-sd.jpg) | [laptop-revise-sd](design-audit/laptop-revise-sd.jpg) |
| Browse DSA problems | [phone-browse-dsa](design-audit/phone-browse-dsa.jpg) | [laptop-browse-dsa](design-audit/laptop-browse-dsa.jpg) |
| Browse patterns | [phone-browse-patterns](design-audit/phone-browse-patterns.jpg) | [laptop-browse-patterns](design-audit/laptop-browse-patterns.jpg) |
| Browse SD chapters | [phone-browse-sd-chapters](design-audit/phone-browse-sd-chapters.jpg) | [laptop-browse-sd-chapters](design-audit/laptop-browse-sd-chapters.jpg) |
| Browse SD building blocks | — | [laptop-browse-sd-blocks](design-audit/laptop-browse-sd-blocks.jpg) |
| Problem page | [phone-problem](design-audit/phone-problem.jpg), [algorithm tab](design-audit/phone-problem-algo.jpg) | [laptop-problem](design-audit/laptop-problem.jpg) |
| Chapter page | [phone-chapter](design-audit/phone-chapter.jpg), [cards tab](design-audit/phone-chapter-cards.jpg) | [laptop-chapter](design-audit/laptop-chapter.jpg) |
| Pattern page | [phone-pattern](design-audit/phone-pattern.jpg) | [laptop-pattern](design-audit/laptop-pattern.jpg) |
| Practice | [phone-practice](design-audit/phone-practice.jpg) (full page) | [laptop-practice](design-audit/laptop-practice.jpg) |
| Stats | [phone-stats-dsa-top](design-audit/phone-stats-dsa-top.jpg) | [laptop-stats-dsa-top](design-audit/laptop-stats-dsa-top.jpg) |
| Settings | [phone-settings](design-audit/phone-settings.jpg) | [laptop-settings](design-audit/laptop-settings.jpg) |
| Flashcard mid-review (pattern revealed) | [phone-review-revealed](design-audit/phone-review-revealed.jpg) | [laptop-review-revealed](design-audit/laptop-review-revealed.jpg) |
| Pattern drill question / feedback | [phone-drill-q](design-audit/phone-drill-q.jpg), [feedback](design-audit/phone-drill-feedback.jpg) | [laptop-drill-q](design-audit/laptop-drill-q.jpg) |
| Estimation drill | [phone-estimation-q](design-audit/phone-estimation-q.jpg) | [laptop-estimation-q](design-audit/laptop-estimation-q.jpg) |
| Sheets | [confirm](design-audit/phone-sheet-confirm.jpg), [solve](design-audit/phone-sheet-solve.jpg), [filters](design-audit/phone-sheet-filters.jpg), [weak spots](design-audit/phone-sheet-weak.jpg), [reset](design-audit/phone-sheet-reset.jpg) | [laptop-sheet-confirm](design-audit/laptop-sheet-confirm.jpg) |

Not captured: tablet widths (768–1023 px), signed-in states and the update bar.
