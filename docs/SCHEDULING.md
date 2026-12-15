# How the app decides what to show you

This page explains how the daily flashcards are picked and ordered, and what that means for two kinds of user:

- **The steady solver:** solves a few problems a day and marks each one in the app as it's done.
- **The importer:** arrives with 100+ problems already solved and marks them all at once (LeetCode import, or **Mark all solved** on a category).

Most of this applies to all four decks (DSA, HLD, LLD and Tech). The parts that only apply to DSA are marked.

---

## The building blocks

**A card** is one problem (DSA) or one question from a chapter (HLD), an LLD problem or pattern, or a Tech topic. Every card has its own memory state: when it's next **due**, its **stability** (roughly, how many days you'd still remember it) and its **difficulty**.

**The scheduler** is [FSRS](https://github.com/open-spaced-repetition/fsrs4anki/wiki/The-Algorithm), a modern spaced-repetition model. After each rating it updates that card's stability and difficulty and picks the next due date. The goal is to show the card again when you're about **90% likely** to still remember it, the point where a review does the most good for the least time. Intervals are capped at 180 days, and a little randomness stops cards learned together from always returning together.

**New cards and review cards.** A card you've never rated in the app is *new*. Once you rate it, it's a *review* card. The difference matters because each day has two limits:

- **Cards per day** (default 5 for DSA, 8 for HLD, 6 for LLD, 3 for Tech): the total.
- **New cards per day** (default 1 for DSA, 4 for HLD, 3 for LLD, 1 for Tech): how many of the total may be new.
- **Tech focus** (Settings → Tech deck → Focus on): when set to a company type, Tech's plan, Keep going and pace forecast only draw from cards tagged with it. The other cards keep their memory state and come back when the focus returns to All.

New cards are capped because every new card brings future reviews with it. Let 30 in at once and, a few days later, they all come due together.

---

## How a card gets its first review date

| How it was marked | First review | Counts as |
|---|---|---|
| Ticked in the app, **Solved it alone** | about 3 days later | a first rating of Good |
| Ticked in the app, **Needed a hint** | about 1–2 days later | Hard |
| Ticked in the app, **Watched the solution** | the next day | Again |
| **Mark all solved** / **LeetCode import** | from today, a few a day within your limits, spread across topics | Good, but treated as *backlog* (below) |

An imported problem's real solve date is unknown; it could have been last month or last year. So the app doesn't try to guess: your **first rating is the calibration**. Press Again and FSRS treats it as forgotten and brings it back soon. Press Good after weeks away and FSRS learns you know it well and pushes it far out.

---

## How today's list is picked

Once a day (your day starts at 4 am by default) the app builds a fixed list and keeps it, so closing and reopening resumes where you were.

1. **Only cards you've marked** (solved problems, or chapters marked read) are ever considered.
2. **Due review cards** (due today or earlier) are sorted by need:
   - cards you last pressed **Again** on first,
   - then the **most overdue relative to their gap**: 3 days late on a 2-day gap beats 3 days late on a 30-day gap,
   - then the ones you're **most likely to have forgotten**.
3. **New cards** are taken up to the new-cards limit, in this order:
   1. **DSA problems you marked in the app yourself**, earliest first-review date first. A problem you solved this week never waits behind an import backlog.
   2. **Everything else, spread across topics:** the DSA backlog (imported or bulk-marked, never reviewed yet) across categories and patterns; HLD, LLD and Tech cards across the chapters, problems or topics you've marked. Each pick goes to a topic that:
      - **hasn't come up in your last 5 cards** (when every topic has, the one seen longest ago). This carries over from day to day, so you don't get a run of tree problems or a week of chapter 1,
      - DSA: is one **you miss most often**; patterns you haven't reviewed yet count as average,
      - you've **seen the fewest cards of** so far.

      Inside a topic, DSA goes **easier first** and avoids **two Hards back to back**; chapters keep their own card order. Ties break by a per-day shuffle (DSA) or the order you marked the chapters.
   - Imported problems can be picked on any day. Their first-review dates only space out the queue.
4. **Spare slots** (not enough reviews due) go to more new cards, so you still get your full daily count.
5. **The session order** then mixes the list for momentum (Settings → Session order): by default it opens with something you know, alternates weak and strong, and finishes on a win.

**Keep going** uses the same order.

If the list is short of the daily size and more cards become due during the day (say you mark a few problems solved), it tops itself up.

---

## What it learns about you, and what it doesn't

**Per card: yes.** Every rating updates that card's memory model. Cards you miss come back sooner and more often; cards you know drift out to weeks, then months.

**Across cards: partly.** FSRS treats each card on its own. Missing three sliding-window problems doesn't by itself make other sliding-window problems come sooner. The app covers part of that gap:

- **Weak-pattern ordering (DSA):** the imported backlog leans towards the patterns you miss most, while still rotating through topics. A pattern needs a few reviews before its own miss rate counts for much. Until then it's treated as average.
- **Weak spots** (Revise → More ways to revise): an extra-practice session of the cards and patterns you've been missing. It doesn't change the schedule.
- **Pattern drill** (Practice): trains recognising the pattern itself.

**Your personal forgetting curve: not yet.** FSRS uses its standard parameters, which fit most people well. Once you have about 400 reviews it becomes worth fitting the parameters to your own history. That's planned as a **Personalise** button in Settings.

---

## Catch-up mode (DSA)

After a bulk mark or import of 20+ problems, Revise offers once:

> **Catch up faster?** 80 imported problems are waiting for their first review. Allow 3 new cards a day (instead of 1) until they've all been seen, about 27 days.

If you say yes, the new-cards limit rises to 3 (adjustable in Settings) **only while backlog cards remain**. When the last imported problem has had its first review, catch-up **turns itself off** and the normal limit returns. You can switch it on or off any time in Settings → DSA → Catch up on imports.

---

## The forecast

The **Pace** card (on Stats) answers: *at my current settings, how long until I've been through everything once?*

- **Your N solved problems:** counted from today, how long until every problem you've marked comes up at least once, and the date that lands on.
- **All 150 problems:** the same, as if you marked the rest today (the guesstimate for the whole list).
- HLD, LLD and Tech show the same two numbers for cards from read chapters (or solved problems) and for the whole deck.

It doesn't just divide by your daily limit. That would be far too optimistic, because cards you've already seen keep coming back and take slots. Instead it **plays your real daily plan forward**, day by day, with FSRS and your own mix of Again / Hard / Good (a default of 10% / 20% / 70% until you have 30 reviews). It updates when you change your settings or review.

## Goal pacing

Set an optional **goal date** per deck in Settings. the same Pace card on Stats then adds the goal (and Revise shows a one-line nudge only when you're behind): the date, the days left and, for the same two targets (your cards, and the whole deck), whether today's daily limits finish by that date (**On track** / **Behind**, with how many days the current settings take).

When you're behind, it works out the smallest change that would get you there, using the same simulation:

1. If your current total per day can work, it keeps that total and finds the fewest **new** cards a day that finish in time (usually the bottleneck after a big import).
2. Otherwise it finds the smallest total per day that can, then the fewest new cards within it.

Both searches rely on one fact: more cards a day, or more new ones, never makes the simulation finish later, so a binary search needs about a dozen simulated runs (each cut short at the goal date) instead of trying every combination. A **Use X/day · Y new** button applies the suggestion after you confirm it; nothing changes until then. Results are recomputed each day and whenever cards, reviews or settings change. The highest totals it will suggest match the Settings limits (50 a day for DSA, 30 for HLD, LLD and Tech); if even that isn't enough, it says the date isn't reachable.

---

## Simulations

100 imported problems, rated about 10% Again / 20% Hard / 70% Good, with first reviews spread as above. "Mixed" adds one problem solved by hand every day on top.

| Scenario | Half the imports seen | All imports seen | Hand-solved problems wait for their first review |
|---|---|---|---|
| 100 imported, 5/day, 1 new | day 15 | **day 39** | – |
| 100 imported, 5/day, 3 new | day 14 | day 30 | – |
| 100 imported, 8/day, 3 new | day 10 | **day 21** | – |
| 100 imported, 5/day, 1 new, catch-up 3 | day 14 | day 30 | – |
| Mixed, 5/day, 1 new | day 25 | day 84 | **3 days** (exactly on schedule) |
| Mixed + catch-up | day 19 | day 44 | 3 days |

Before the new-card ordering was added, the mixed case looked very different: hand-solved problems waited **34 days on average (up to 39)** for their first review, stuck behind the import backlog. Now they're reviewed on the day they're due, and the backlog fills the remaining slots.

The first weeks after an import feel the same either way: 3–5 imported problems a day while there are few reviews. Once reviews build up, the new-cards limit decides how fast the backlog drains, which is what catch-up is for.

---

## What this means in practice

**If you solve a few a day:** mark each one in the app with how it went. Leave the defaults. Each problem gets its first review on time, and the review load grows gently with your solving.

**If you import 100+:**

- Expect roughly **5–6 weeks** to see every imported problem once at the defaults, or about **4 weeks** with catch-up on.
- Rate honestly on the first review. That's what tells the app which of your old solves you really remember.
- Keep solving and marking new problems as usual. They jump the queue, so their first reviews are never delayed.
- Check the Pace card on Stats after changing the daily limits to see the effect before committing to it.
