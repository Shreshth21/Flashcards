# Design system

The rules for how the app looks. Read this before any UI work. The tokens live in the `@theme` block of
[`src/index.css`](../src/index.css), the components in [`src/components/ui/`](../src/components/ui/), and the
colour rules in [`src/lib/tone.ts`](../src/lib/tone.ts). `npm run lint:design` enforces the rules below
(see [Enforcement](#enforcement)).

**The short version**

1. Use a component from `src/components/ui`. If none fits, extend one there; never write a one-off in a screen.
2. Only tokens: no hex or `rgb()`, no Tailwind palette colours (`text-red-500`), no arbitrary values (`p-[13px]`,
   `text-[15px]`), no `text-sm`/`text-xl`, no raw `fontSize`.
3. Labels are sentence case. Never uppercase with letter-spacing.
4. Inter for everything. JetBrains Mono for code only, never for counts or labels.
5. Colour carries meaning: accent = action/progress/selection; success/warning/danger = status; difficulty and
   rating colours only for difficulty and ratings.
6. One bold thing per screen. Everything else quiet and regular.

Contents: [Direction](#direction) · [Colour](#colour) · [Colour rules](#colour-rules) · [Type](#type) ·
[Spacing and layout](#spacing-and-layout) · [Radius, elevation, stacking](#radius-elevation-stacking) ·
[Components](#components) · [Enforcement](#enforcement) · [Migration](#migration)

---

## Direction

A private study tool for one developer, used mostly on a phone on the office shuttle and sometimes on a laptop.
Dark and low-glare, calm, dense where it has to be (lists) and generous where it matters (the Revise stack).
Elevation comes from surface plus hairline border, not shadows. The single place to spend boldness is the Revise
stack; every other screen should feel like it was built from the same five parts.

## Colour

All colours are Tailwind v4 theme variables (`--color-*`), so each works with any colour utility
(`bg-`, `text-`, `border-`, `divide-`, `ring-`, `outline-`, `fill-`, `stroke-`) and with opacity (`bg-accent/50`).
In SVG and inline styles use `var(--color-name)`.

### Surfaces and text

| Token | Value | Use |
|---|---|---|
| `bg` | `#0f1115` | Page background. |
| `surface` | `#171a21` | Cards, row groups, sheets, nav chrome. |
| `surface-2` | `#1f2430` | Raised: chips, hover fill, segmented thumb, secondary button. |
| `inset` | = `bg` | A block sunk inside a card (examples, inputs, tiles). |
| `border` | `#242833` | Card and row hairlines, progress-bar tracks. |
| `border-strong` | `#2a2f3a` | Controls: buttons, inputs, chips, ring tracks. |
| `scrim` | black 60% | Behind sheets. |
| `text` | `#e8eaf0` | Titles and primary text. Class: `text-text`. |
| `text-2` | `#c9ceda` | Body copy inside cards. Class: `text-text-2`. |
| `text-muted` | `#9aa1b2` | Meta, labels, inactive tabs, units. Class: `text-text-muted`. |

### Accent

| Token | Value | Use |
|---|---|---|
| `accent` | `#8fa6ff` | Primary buttons, links, progress, focus ring, selected state in data (today in a chart). |
| `on-accent` | = `bg` | Text and icons on an accent fill. |
| `accent-soft` / `on-accent-soft` | `#1e2540` / `#b7c5ff` | Accent badges, icon tiles, pattern chips. |

### Status

Each status has a base (text, icons, dots, bar fills), a `-soft` tinted fill, and `on-*-soft` text for that fill.

| Tone | Base | Soft | On soft | Means |
|---|---|---|---|---|
| `success` | `#5cd6a8` | `#143326` | `#9fe6c6` | Done, correct, good accuracy. |
| `warning` | `#f0b45a` | `#3a2e14` | `#f6cf8a` | Close, middling, needs attention. Also notices ("Fixed from your notes"). |
| `danger` | `#ff8a8d` | `#3a1a1c` | `#ffb3b5` | Wrong, missed, errors, bad accuracy. |
| `danger-solid` / `on-danger-solid` | `#e5484d` / white | | | Destructive buttons only (Reset, Delete). |

### Difficulty and ratings

| Token | Maps to | Use |
|---|---|---|
| `diff-easy`, `diff-medium`, `diff-hard` (+ `-soft`) | success, warning, danger | Problem difficulty only. |
| `rate-again` (+ `-soft`, `on-rate-again-soft`) | danger | The Again rating. |
| `rate-hard` | violet `#b9a0ff` (soft `#2a2140`, on-soft `#d8cbff`) | The Hard rating. Deliberately not amber or red. |
| `rate-good` | success | The Good rating. |
| `rate-easy` | accent | The Easy rating. |
| `heat-1` … `heat-4` | `#24305a` → accent | Activity heatmap, low to high. |

### Diagrams

The walkthrough player (`src/visual/Player.tsx`) draws with the tokens above through `var(--color-*)`, plus a few
drawing-only colours: `text-faint` (`#5a6070`, indices and "empty" placeholders), `viz-edge` / `viz-edge-strong`
(tree, graph and flow lines), `viz-done` / `viz-future` (hops walked and not yet reached) and `viz-violet` (fifth
hash-ring series). Use them for diagrams only. Class diagrams (LLD, the `classes` panel) use the same colours:
boxes like flow boxes, `viz-edge-strong` lines, a hollow triangle for "is a", a filled diamond for "has a" and a
dashed arrow for "uses". A single-step picture shows no player controls.

### Removed names

The colour names from before the design system (`line`, `line-2`, `ink`, `ink-2`, `muted`, `easy`, `medium`,
`hard`) are gone from the theme. The `old-token` lint rule keeps them out everywhere, including CSS and
`src/components/ui/`: use `border` / `border-strong`, `text` / `text-2` / `text-muted` (classes `text-text`,
`text-text-2`, `text-text-muted`), and `success` / `warning` / `danger` for status or `diff-*` for difficulty.

## Colour rules

These live in `src/lib/tone.ts`. Ask it for a tone; don't pick colours in screens.

- **Accuracy:** one rule everywhere: **green at 80% or more, amber at 50% or more, red below.**
  `accuracyTone(ratio)` / `accuracyToneOf(correct, total)` return `success` / `warning` / `danger`, or `neutral`
  when nothing was answered. `StatLine` takes `accuracy` and applies it for you. Stats, Practice, drills and any
  new screen use this; no screen has its own thresholds.
- **Difficulty** is green / amber / red (`difficultyText`, `difficultyFill`, `difficultySoft`, `<Badge difficulty>`,
  `<DifficultyDot>`). Use difficulty colours for nothing else.
- **Ratings** are Again red, Hard violet, Good green, Easy blue (`ratingText`, `ratingSoft`). Review history uses
  the rating colours, never difficulty colours.
- **Red means danger.** Use `danger` for something wrong or destructive. Not for "Hard", not for decoration.
  A destructive button is `Button variant="danger"` (`danger-solid`); a destructive row is `ListRow tone="danger"`.
- **Accent means "you can act on this" or "progress".** Don't use it for decoration or for status.
- Default number colour is `text` (no judgement). Colour a number only when it carries a judgement.

## Type

Inter Variable for all text; JetBrains Mono (`font-mono`) only for code, code-like answers and keyboard keys.
Numbers that line up use `tabular-nums`, not mono.

| Class | Size / line | Weight | Use |
|---|---|---|---|
| `text-hero` | 64 / 64, tight | 700 | One number only: the card count on the Revise stack. |
| `text-display` | 28 / 34, tight | 700 | Top-level page titles (the five tabs). |
| `text-title` | 20 / 26, tight | 700 | Detail-page titles, sheet titles, review question, end-screen headings. |
| `text-heading` | 16 / 22 | 600 | Card titles, group headings, large button labels, stat values. |
| `text-body` | 15 / 22 | 400 | Paragraphs, row titles, inputs. Use `font-semibold` for emphasis. |
| `text-small` | 13 / 18 | 400 | Meta, secondary lines, section labels (semibold), link buttons, stat labels. |
| `text-micro` | 12 / 16 | 600 | Badges, chart axis labels, tab-bar labels. Nothing else. |
| `text-diagram-xs` … `text-diagram-lg` | 8.5, 9, 10, 11, 11.5 | | Labels inside the walkthrough player's drawings only. |

- Weights: 400 (`font-normal`), 600 (`font-semibold`), 700 (`font-bold`). No `font-medium` or `font-light`.
- Each `text-*` step sets its own line height, letter-spacing and default weight; add a weight class only to change it.
- Sentence case everywhere: titles, buttons, labels, tabs. No `uppercase`, no `tracking-*` on labels.
- Keep line length under about 75 characters in prose (`max-w-prose` or the page column).
- Text is never cut off: no `truncate` / ellipsis and no `whitespace-nowrap` on labels that can be long. If it doesn't fit, it wraps. Only short fixed labels (badges, the small pill switcher, diagram labels) stay on one line.

## Spacing and layout

- 4 px grid: spacing steps 1, 2, 3, 4, 5, 6, 8, 10 (4–40 px). Avoid half steps (`1.5`, `2.5`, `3.5`) in new code;
  2 px (`0.5`) only inside charts.
- **Page:** `<Page>`: `px-4` (md: `px-8`), the phone column is `max-w-phone` (480 px). Every tab page uses the same
  `width` so the title never moves between tabs. A page that must fill the screen (Revise) adds `min-h-tab-page`
  and lets one child `flex-1` (the card stack).
- **Breakpoints.** Phone below `md` (768 px): the mobile layout, which wider screens must never change. Tablet
  `md`–`lg` (768–1023): bottom tab bar, wider single column, two columns only for short rows. Laptop `lg` (1024+):
  sidebar (`w-60`) instead of the tab bar, real multi-column layouts. Wide `xl` (1280+) and up: the same layouts,
  capped (`max-w-6xl` pages) and centred, never stretched. Change layout only through `md:` / `lg:` / `xl:` variants
  or container queries; a class without a variant is a phone class.
- **Container queries.** `Page` is a size container (`@container`), so a block can lay out by the page's own width:
  `@xl:` (576 px) for two-column lists and row layouts, `@4xl:` (896 px) for two-column detail pages and side-by-side
  code. The same problem page then shows tabs beside the Browse list and two columns as a full page. Use these for
  anything that can appear both full width and in a pane; use `lg:` for page-level structure.
- Between blocks on a page: `gap-4` to `gap-6`. Inside a card: `gap-3`.
- **Card padding:** `p-4`, md `p-5` (built into `Card`).
- **Rows:** `px-4`, min height 48 (`min-h-12`), compact 40 for read-only stats.
- **Controls:** heights 52 (`h-13`, one main action), 44 (`h-11`, default and all tap targets), 36 (`h-9`, inline),
  32 (`h-8`, chips and segmented items).

## Radius, elevation, stacking

| Token | px | Use |
|---|---|---|
| `rounded-chart` | 3 | Heatmap cells and chart bars (too small for `inner`). |
| `rounded-inner` | 8 | Badges, segmented thumb, anything inside a control. |
| `rounded-control` | 12 | Buttons, inputs, inset blocks, tiles. |
| `rounded-card` | 20 | Cards, row groups, sheets, toasts. |
| `rounded-full` | | Pills (chips, deck switcher), icon buttons, dots, rings. |

- **Shadow:** only `shadow-overlay`, for things that float over content (toast, laptop sheets). Everything else is
  surface plus border.
- **Stacking:** `z-sticky` (10) sticky headers and pinned bars, `z-nav` (40) tab bar and sidebar, `z-sheet` (50)
  sheets, `z-toast` (60) toasts. No raw `z-` numbers.
- **Motion:** only in answer to an action (open, expand, confirm, progress filling), 150–500 ms, and always with
  `motion-reduce:transition-none` on anything longer than a colour change. No entrance animations: they change
  page height and break scroll restoration.

## Components

All from `src/components/ui` (`import { Button, Card } from '../components/ui'`). `className` on a component is for
layout only (flex, gap, grid placement, margins). Never use it to change colour, radius, padding or type.

### Page and PageHeader

- `<Page width="wide" | "medium" | "narrow" | "session">`: the page column. Every tab page uses `wide`, Revise included. `narrow` keeps the 480 px phone column on laptops: drill setup and session end screens. `session` is the review column: wide on tablets, `max-w-5xl` and centred on laptops.
- Inside the Browse split (`BrowseSplit`, laptops) `Page` reads `usePane()` (`PaneContext`): `list` fills the left pane, `detail` is the centred right pane. `PageHeader` in detail mode drops its back button there. Don't read the pane anywhere else.
- `<PageHeader title subtitle aside>` (tab mode): `text-display` title and `aside` (the deck switcher) on one row,
  `subtitle` (date, one-line description) **under** it, so the title sits at the same y on every tab.
- `<PageHeader mode="detail" title subtitle aside onBack>`: back button, `text-title` h1, meta line under it,
  optional `sm` button on the right. Problem, chapter, pattern and drill-setup pages.
- Do: one `h1` per page, always from PageHeader. Don't: overlines above the title, custom title sizes.

### Button, ButtonLink, IconButton

| Variant | Look | Use |
|---|---|---|
| `primary` | accent fill | The main action. At most one `lg` primary per screen. |
| `secondary` | surface-2 fill, border-strong | Second action, "Keep going", Cancel. |
| `ghost` | accent text, no box (`muted` for grey) | Quiet actions: Show all, Later, Unmark, Clear. |
| `danger` | danger-solid fill | Destructive confirmation only. |

Sizes: `lg` 52 (one screen CTA), `md` 44 (default: sheets, cards, sidebar), `sm` 36 (inline row actions).
`block` makes it full width. Every button wraps a label that doesn't fit onto more lines, centred, the height growing from the size's minimum (never cut off, never past the edges); `wrap` left-aligns it for list-like buttons.

**Buttons beside other things in a row.** A button never shrinks in an ordinary flex row (`flex-none`). In a
`row-fit` row it may: a `Button`, `ButtonLink` or `Chip` that is a direct child of a `row-fit` element keeps its
natural width while it fits (flex-basis auto, so nothing moves for today's labels) and only shrinks and wraps its
label when it alone would run past the row. The text beside it is `min-w-1/3 flex-1`: it takes only the space
left over, but never less than a third of the row, so a long label can't squeeze it away. `PageHeader` (both
modes), `CardHeader`, `ListRow`'s `trailing` and `Toast` already work this way; for a title-plus-action row in a
screen (Browse's category headers and status chips, the Cards header, filter groups, problem links) add
`row-fit` to the row and `min-w-1/3 flex-1` to the text. `npm run check:overflow` puts a long label on every
button in a row on the main screens at 320 px and fails on any overflow or overlap.
`ButtonLink` is the same look for a router link; `buttonClass()` gives the look to an `<a>` or `NavLink`. `IconButton label="Back"` is a 44 px
(or `sm` 36 px) round button; `label` is required. One disabled style: 40% opacity.
Labels say what happens ("Start review", "Mark solved"), sentence case, no trailing arrows in the text (pass an
icon as a child if needed).

### Card, CardHeader, Inset, RowGroup

- `<Card>`: the one container. `flush` removes padding (for edge-to-edge rows or charts).
- `<CardHeader title right>`: heading on the left, meta or a ghost action on the right.
- `<Inset>`: a block sunk inside a card (`inset` bg, `rounded-control`, `p-3`).
- `<RowGroup label footer>`: SectionLabel, a card of `ListRow`s split by hairlines, footnote. Settings groups,
  option lists in sheets, short stat lists, the practice mode tiles.
- `<RowCard>`: the card of a RowGroup on its own, for lists whose heading is a `GroupHeader`.
- `<GroupHeader title meta progress action fold>`: the heading over one group of a long list (Browse categories,
  pattern groups): `text-heading` name, muted count on the right, an optional ghost action, an optional `sm`
  progress bar under it. `fold` turns the name into a chevron button that folds the group. Then a `RowCard`.
- Don't: nest cards in cards (use Inset), give a card its own radius or padding, use a whole card per list row.

### SectionLabel

`<SectionLabel>` is small, semibold, muted, sentence case: a quiet label over a group. If the group needs a real
title, use `CardHeader` or a `text-heading` heading. Never uppercase.

### ListRow

`<ListRow title subtitle leading trailing to|href|onClick compact tone flush>` (`href`: another site, new tab, external icon). 48 px (compact 40), `px-4`. Titles always wrap (no ellipsis), and `trailing` is a `row-fit` slot, so a long button label there wraps too; `flush` is for rows inside a padded `Card` (text lines up with the card's
content, the hover fill bleeds 8 px; the parent must be a flex column). `leading` is a
`CheckMark`, `DifficultyDot`, `IndexTile` or icon; `trailing` is small muted tabular text, a `Badge` or a `sm` Button. Link rows get a
chevron. `before` / `after` hold a control of their own beside the link (a `CheckToggle`: Browse problems,
chapters, blocks), `current` marks the row open beside a master list, `state` is the link's router state.
Rows live in a `RowGroup` or `RowCard`.

### Badge, Chip, ChipGroup, DifficultyDot

- `<Badge tone>`: non-interactive, `h-6`, `rounded-inner`, `text-micro`. Tones `neutral`, `accent`, `success`,
  `warning`, `danger`; `dashed` for locked; `difficulty="Hard"` for the difficulty badge.
- `<DifficultyDot d>`: an 8 px dot for dense lists.
- `<IndexTile n active>`: a 32 px square with a chapter's or block's number at the start of a row; `active`
  (read) takes the accent-soft tint.
- `<Chip selected onClick>`: a selectable pill (filters). Selected = raised fill and full-strength text, never an
  accent fill. `<ChipGroup>` picks one option from a few.

### CheckMark

The one "done" marker for solved problems and read chapters: a 20 px circle, success tint with a tick when done,
an empty ring when not. Use it in rows and next to titles. `<CheckToggle done label onClick>` is the same mark
as a 44 px tap target at the edge of a list row (ListRow `before` / `after`); elsewhere the action to mark something
is a `Button` (`sm` secondary inline, `md`/`lg` primary when it is the page's main action).

### StatLine

`<StatLine items align>`: one row of figures. Values `text-heading` tabular, labels `text-small` muted, no
separators. `align="center"` under centred content, `start` elsewhere. Pass `accuracy` (0–1) to colour a value with
the shared rule, or `tone` for anything else. Use it for every "number + label" line (Stats strip, Practice drill
line, Pace figures).

### ProgressBar

- `<ProgressBar value size tone>`: `sm` 4 px inside rows and lists, `md` 6 px in session headers and cards. Track is
  `border`. Tone defaults to accent; use `accuracyTone` for accuracy bars.

### The Revise stack

`ReviseStack`, `StackSlot`, `WeekStrip`, `MissedThisWeek` and `ReviseLayout` (`src/components/ReviseStack.tsx`) are
the Revise screen's own pieces, built from the components above. The top card is a `surface` card with a
`card-back` panel (the face-down hatch) holding the count in `text-hero`, and a `md` primary button look; up to three layers peek under it
(`border-strong`, fading), with their space always reserved so the page height doesn't change as the stack shrinks.
When there is no stack (all done, nothing due, first run) `StackSlot` holds its place: a dashed `border-strong`
outline with a heading, one line and at most two actions. The stack never shows a pattern, title or chapter; the
only things on the card back are the count and the next card's difficulty `Badge` (DSA).

### TextTabs, Segmented

- `<TextTabs>`: page-level view switch with an underline (Problems / Patterns, Chapters / Building blocks).
- The deck switcher (**DSA / HLD / LLD / Tech**) sits beside the title on Revise, Practice, Browse and Stats (in the sidebar on laptops).
- `<Segmented>`: one of 2–4 equal options inside a page (problem sections, code language, drill length).
  `size="sm"` is the compact full-radius pill used as the deck switcher (`block` fills the width: the sidebar's switcher). `wrap` (and `columns={2}`) for pickers
  with long names: the walkthrough approach picker and the chapter diagram picker.
- Don't build a third kind of switch.

### Chapter-deck pieces (HLD, LLD and Tech)

In `src/components/sd.tsx`, shared by chapter and problem pages and their reviews:

- `AskFirstCard`: the questions to ask first, one per row, each with its question in semibold and a muted
  **Why:** line (the label in `on-accent-soft`).
- `CardTags`: a Tech card's chips, `Badge`s toned by `cardTagTone` in `tone.ts`: the Java version accent-soft, the company types neutral. Never status colours.
- `CheatSheet`: a Tech topic's cheat sheet, a `Card` of term / line rows split by hairlines (side by side from `@xl`).
- `CodeFiles`: an LLD solution's files. The key files are a `RowGroup` (name in mono plus what each is for), the
  open file is a `CodeBlock`, and the other files are grouped by folder.

### TextField, Select, Switch

`<TextField label hint error mono leading>` (`leading`: an icon inside the field, e.g. search) and `<Select>`: 44 px, `inset` bg, `border-strong`, `rounded-control`,
`text-body`, accent border on focus, danger border and message on error. `mono` only for code-like or numeric
answers. `<Switch>` for on/off settings inside a row.

### Sheet, ConfirmSheet

The only modal primitives. `Sheet` locks page scroll (ref-counted, so sheets can stack), closes on Escape and on
the scrim. `ConfirmSheet` is Cancel + action side by side, `tone="danger"` for destructive actions, `disabled` to
hold the action (e.g. until "RESET" is typed); it is busy while `onConfirm` runs. Never build a second modal.

### EmptyState, Toast

- `<EmptyState title action secondary center>`: say what is going on, one line of direction, at most one action.
  Use for "nothing due", "no matches", and session end screens (`center`). `slot` is an empty area waiting to be filled
  (Browse's right pane on laptops): a dashed outline taking the free height, like the Revise stack's empty slot.
- `<Kbd tone>` and `<KeyHints keys>`: keyboard keys and a line of "key + what it does" hints. Hidden on phones. `onAccent`
  / `onSecondary` for a key inside a primary / secondary button. JetBrains Mono here is fine: it is a key, not a label.
- `<Toast actions>`: a floating message at the top (`z-toast`, `shadow-overlay`), actions as `sm` Buttons. The
  update bar is the one toast; Settings → About's **Check for updates** row is a `ListRow tone="accent"` whose
  state line is the subtitle (green when up to date, red on error) and which becomes a row with a `sm` primary
  **Update now** when a version is waiting. Both use `src/lib/appUpdate.ts`.

### Session pieces

- `<SessionHeader done total onClose closeLabel>`: the top of every review and drill: close button, progress bar, "3/10".
- `<OptionButton index state>`: one answer of a multiple-choice question (pattern drill). `state` is `idle`, `right`
  (green with a tick), `wrong` (red) or `dim`.
- `RatingButtons` and `RatingBar` (`src/components/ratings.tsx`): the four rating buttons in the `rate-*` colours, and the
  bar around them (prompt, buttons, key hints): pinned on phones, in the flow on tablets, pinned and centred on laptops.
  Shared by both reviews. Review keys come from `useReviewKeys` (`src/lib/reviewKeys.ts`): Space / Enter / → reveal,
  ← back, 1–4 rate, Esc end. Use it for any new review-like screen so the keys stay the same.
- `PracticeCard` (`src/components/PracticeCard.tsx`): icon tile, title and description for each Practice activity.

### Layout utilities

- `row-fit`: a row whose buttons may shrink and wrap (see Button above). `in-row-fit:` is the variant the
  shared buttons and chips use for it; screens only add `row-fit` to the row.
- `min-h-tab-page`: a page root that fills the height between the top and the tab bar (phone, tablet) or the window (lg+).
- `fold` + `fold-open` / `fold-closed`: a section body that folds by animating its one grid row (Browse categories).
- `max-h-sheet-body`: a sheet's scrolling body above a pinned action (filters sheet, DrillPeek).
- `card-back`: the hatched back of a face-down card (the Revise stack). Drawing only.

### Hover and focus

Pointer hover states live in the shared pieces (Tailwind's `hover:` only applies on devices that can hover, so
phones never show them): `ListRow` and Browse rows fill with `surface-2`, buttons brighten or fill, chips and tabs
lift to full text. Focus is the global 2 px accent outline; rows inside clipped groups and panes use an inset ring
(`focus-visible:-outline-offset-2`) so it isn't cut off. A selected row in a master list (the open problem) is
`bg-surface-2` with `aria-current="page"`.

## Enforcement

`npm run lint:design` ([`scripts/check-design.mjs`](../scripts/check-design.mjs)) runs as part of `npm run lint`.
It scans `src/` (except tests) and flags, per file. `src/components/ui/` and CSS files own the raw values, so only
the rules marked *everywhere* apply to them:

| Rule | Catches |
|---|---|
| `hex`, `rgb` | Raw colours (`#3A1A1C`, `rgb(…)`). |
| `arbitrary` | Arbitrary values: `p-[13px]`, `text-[15px]`, `rounded-[18px]`, `bg-[#…]`, `max-w-[640px]`. |
| `palette` | Tailwind palette colours: `text-red-500`, `bg-slate-800`, `bg-white`. |
| `caps-label` | A class string with both `uppercase` and `tracking-*`. |
| `font-size-px` | `fontSize={11}` / `fontSize: 13`. |
| `off-scale-text` | `text-xs` … `text-9xl` instead of the type scale. |
| `off-scale-weight` | `font-medium`, `font-light`, `font-extrabold` … |
| `off-scale-radius` | `rounded-sm` … `rounded-3xl` instead of inner/control/card/full. |
| `old-token` (everywhere) | The removed colour names, as classes (`text-ink`, `border-line`, `text-muted`, `bg-easy` …) or variables (`var(--color-ink)`, a `--color-line` definition). |
| `legacy-ui` (everywhere) | Imports from `ui/legacy` and the old `DifficultyBadge`, `PatternChip`, `PillChoice`. |

**The baseline.** Screens written before the design system break these rules. Their counts are recorded per file
and per rule in [`scripts/design-baseline.json`](../scripts/design-baseline.json) (1,339 at the start, in 32 files).
The check fails when:

- a file's count for any rule goes **up**, or
- a file that is not in the baseline (a new file, or one already migrated to zero) has **any** violation.

Counts going down never fail. After migrating a screen, run `npm run lint:design -- --update` and commit the smaller
baseline; a file that reaches zero drops out of the baseline and from then on must stay clean. `--list` prints every
current violation with its line. Never raise the baseline by hand: if the scale is missing something, add a token
or extend a component instead.

The baseline is empty: every screen is migrated, so every rule is absolute in every file. `ui/legacy.tsx` and the
old colour aliases are deleted; `legacy-ui` and `old-token` stop them from coming back. Nothing is allowlisted: the
walkthrough player draws with `var(--color-*)` and the diagram type scale.

## Changing a screen

Every screen is on the system. When changing one, screenshot it at 390×844 and 1280×800 before and after (mobile
only changes where intended) and update FEATURES.md where it describes visuals.

Things that must keep working: `DeckPanes` (all four decks mounted, title at the same y), `useCachedLiveQuery`
keys, scroll restoration (no entrance animations, keep reserved heights), the ref-counted sheet scroll lock,
`ConfirmSheet`'s props, `DrillPeek`, and the `tabSession` keys.
