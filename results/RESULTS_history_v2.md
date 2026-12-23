# History v2: do the long-history lights hold up with what people knew at the time? (R008, X059, 23 December 2026)

`src/history_v2.py`, to `audit/r008_acceptance.md` as amended. Rules and code were committed before any score (eca26e8). Snapshot 20261223-2. Not advice.

**No long-history light is shown to work. With the figures published at the time, the two best ones look worse, not better.**

| light, against downturns in computer investment since 1986 | today's figures | figures as first published |
|---|---|---|
| H1: core orders below a year earlier | warned before 5 of 6 | **3 of 6** |
| H4: profits down while investment grows | 7 of 7 | **5 of 7** |

- **Revisions change the reading often.** First and today's figures disagree, on or off, in 19% of months for orders, 16% for the profit squeeze, and 30% to 35% for the other three. So a light read on the day is less reliable than any test on today's data suggests.
- **None of the 28 pairs passes.** The best q is 0.22 (0.16 by random spells); the line is 0.10. None passes when any one downturn is left out, or under any of 72 other sets of choices.
- **The better credit measure doesn't pass either.** The bond premium above zero came before 6 of 7 downturns with 2 false alarms in 9. But it is on 44% of the time, and its q is 0.22.
- **The audit tested H4 separately** (A040), with its rule fixed first. Both got the same 5 of 7, with the same leads (1990, 2001, 2008, 2016 and 2019) and the same false alarm (1998). It warned one month before 2001, not twelve.

## What this can't say
- **It isn't proof that the lights are useless.** With six or seven downturns, the corrected test has a floor: H1, H4 and the premium scored as well as *any* timing of the same light could (p 0.05, 0.02 and 0.03). A perfect light would not have passed among 28.
- **H1's real-time result has a known fault.** The orders series changed its definition in April 2001, in the middle of a downturn, and first figures from before and after can't be compared. Leaving those months out gives 3 of 6 too, with 2 false alarms instead of 1. The full
  record of every revision settles it, and comes with the next download.
- **The "hot but safe" check has almost nothing to work with.** Since 1986, computer investment has grown 10% or more for a whole year in only three spells: 1995 to early 1996, which ended safely; late 2000, which was followed by a downturn within months; and now, since late 2025.
  In the first, every light was off. **One of each is no guide to the third.**

## What follows
- **Block B8 stays at no reading for the 7 February update.** Decided before this run; this run supports it.
- **Why H4 is out: its real-time record,** not that it is "partly built from the downturns" (my earlier reason). The audit showed that reason doesn't explain its score (A039).
- **The June 2025 profit warning in WATCHLIST.md exists only in revised data.** The first figures then showed profits up 12% to 13% on the year (audit A040).
- **For any light read from revised data, the write-up should say how often first figures would have read differently.**

## The rules, checked
| rule | result |
|---|---|
| v1 comes back exactly on snapshot 20261202 | yes, all 21 pairs |
| real-time sample | orders from May 1998 (6 downturns); profits from 1986 (7) |
| tests counted | v1's 23, 6 for the premium, 3 for real-time orders; 72 choice sets reported, not chosen from |
| changes after the rules were fixed | one bug: a row with blanked months can't be given a p value, so it shows counts only |
| not done yet | the check on every past revision |

Tables: `results/history_v2_scores.csv`, `_leave_one_out`, `_controls`, `_first_figures`, `_choices`.
