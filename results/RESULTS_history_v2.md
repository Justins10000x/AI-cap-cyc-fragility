# History v2: do the long-history lights hold up with what people knew at the time? (R008, X059, 23 December 2026)

`src/history_v2.py`, to `audit/r008_acceptance.md` as amended. Rules and code were committed before any score (eca26e8). Snapshot 20261223-3. Not advice.

> **Corrected the same night.** The first version said the lights look worse with figures as first published, and that H4's 2025 warning existed only in hindsight. **Both are wrong.** They came from comparing first figures with first figures, which isn't what anyone saw. The check on every past revision, named before the run, shows it.

**The lights did about as well in real time as they do in hindsight, but there have been too few downturns to prove that any of them works.**

| light, against downturns in computer investment since 1986 | today's figures | first against first (misleading) | **every figure as it stood that day** |
|---|---|---|---|
| H1: core orders below a year earlier | 5 of 6, 1 false alarm in 8 | 3 of 6, 1 in 7 | **5 of 6, none in 6** |
| H4: profits down while investment grows | 7 of 7, 2 in 10 | 5 of 7, 1 in 8 | **6 of 7, 2 in 9** |
| of those, a month or more ahead: H1 / H4 | 4 / 7 | 3 / 5 | **4 / 5** |

- **Why "first against first" misleads.** On the day, people compare the new figure with the year-ago figure *as revised by then*. Comparing two first figures skips that revision. In 2001 the error averaged 11 points of growth, because the orders series had just been redefined; in 2006 it was 10 points the other way. Even without a redefinition
  it is a poor guide.
- **Still not proven.** None of the 28 registered pairs passes: best q 0.22, or 0.16 by random spells, against a line of 0.10. If orders as they stood took the first prints' place, their q would be 0.19, or 0.105 by random spells. Close, not enough.
- **The audit ran a separate test on the full record and got "borderline"** (A043; its rule was fixed before it saw any p value, but after it had seen the hits). In a family of 31 pairs both lights reach q **0.09**, the first time either has cleared 0.10 on an honest test. Its rule also asked for p of 0.05 or less with any one downturn left out. Orders get 0.079
  without 2008, and profits 0.090 without 2019. **Close, and no.** The audit rebuilt both lights with its own code and found no month that differs.
- **The warnings often come late:** one or two months before 2001, and in the same month for orders in 2019 and profits in 2023.
- **The better credit measure doesn't pass either.** The bond premium above zero came before 6 of 7 downturns with 2 false alarms in 9, but it is on 44% of the time. Its q is 0.22.

## A live warning: H4 has been open since September 2025
- **It was real at the time.** On 25 September 2025 the yearly revision turned second-quarter profits from **+7.0% to −3.3%** on the year. H4 was on until the third-quarter figures came out in December (+4.2%).
- **Its window runs to September 2027.** For it to come true, computer investment has to be below a year earlier by then. It is now 42% above. So by next summer it would have to be lower than it was this summer ($940B a year).
- **Its record in real time:** of nine earlier warnings, two were false. That is a small sample, and one of the six hits came in the same month as the downturn.
- **H1, the premium and H3 are all off.**

## What this can't say
- **It isn't proof that the lights are useless.** With six or seven downturns, the corrected test has a floor: H1, H4 and the premium scored as well as *any* timing of the same light could (p 0.05, 0.02 and 0.03). A perfect light would not have passed among 28.
- **H4 "as it stood" is half real-time.** Profits are as they stood; investment is today's.
- **The "hot but safe" check has almost nothing to work with.** Since 1986, computer investment has grown 10% or more for a whole year in only three spells: 1995 to early 1996, which ended safely; late 2000, which was followed by a downturn within months; and now, since late 2025.
  In the first, every light was off. **One of each is no guide to the third.**
- **Today's figures and the figures of the day disagree, on or off, in about 20% of months** for both lights, partly because figures come out a month or two late.

## What follows
- **Block B8 stays at no reading for the 7 February update.** Agreed before this run. The case is now "too few downturns to tell", not "worse in real time".
- **The audit has ruled for later updates too:** H1 and H4 are shown as descriptions, read on the day's figures, and B8 gives no reading.
- **"Robust" rests on random spells from now on** (audit A042, `audit/r008_acceptance.md` amendment 4). The audit built 320 lights that really do warn: at the 1% level its slides found none of them, and random spells 55% to 83%. It changes no verdict here.
- **Never compare first figures with first figures again.** Use the figures as they stood on the day.

## For future tests only (R008 amendment 5, 24 December 2026)
Astra and the audit found two faults in how v2 judges a light. **They were written after seeing what each does to H1 and H4, so no verdict here changes.**
- **Leaving a downturn out must leave its warnings out too.** v2 keeps the warning, which then counts as a false alarm.
- **A warning counts only if it comes at least a month ahead.** v2 counts one in the same month (H1 in 2019, H4 in 2023).
- With both, the worst p with one downturn left out is 0.092 for H1 and 0.106 for H4 (audit A049). They would still not pass.

## The rules, checked
| rule | result |
|---|---|
| v1 comes back exactly on snapshot 20261202 | yes, all 21 pairs |
| real-time sample | orders from May 1998 in first prints, March 1997 as they stood (6 downturns either way); profits from 1986 (7) |
| tests counted | v1's 23, 6 for the premium, 3 for real-time orders; 72 choice sets reported, not chosen from |
| all past revisions (rule 2's check) | done; beside the family, not in it. A separate script, written another way, agrees in every month |
| changes after the rules were fixed | one bug (a row with blanked months can't be given a p value) and one added table (`_as_it_stood`) |

Tables: `results/history_v2_scores.csv`, `_as_it_stood`, `_leave_one_out`, `_controls`, `_first_figures`, `_choices`.
