"""
a051_small_builders.py -- X061's hand-read figures against the filings, and what the restricted cash is really for. Snapshot 20261223-3.

1  Every balance, commitment and loan figure in reported/small_builders.csv is looked up in the saved filing's text; the sums are redone.
2  The rule "restricted cash counts in full, because most of it is bond money set aside to finish a building" is checked against each filing's own words.
   I fixed the split below from the filings before computing any ratio: money for building, or that the filing expects to be released within a year, counts. Reserves for
   debt payments and cash held as security don't.
3  Covered, redone. Uses src/small_builders.py's panel and fund(), so only the inputs change.

    ~/auditenv2/bin/python -B audit/builders/a051_small_builders.py
"""
from pathlib import Path
import os
import re
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]; os.chdir(ROOT)
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "audit/leases")]
import small_builders as sb  # noqa: E402
from a024_fetch import text  # noqa: E402

Q = dict(apld="apld_10-Q_2026-10-07", cifr="cifr_10-Q_2026-11-02", corz="corz_10-Q_2026-11-05", iren="iren_10-Q_2026-11-05", wulf="wulf_10-Q_2026-11-06", dlr="dlr_10-Q_2026-10-30", eqix="eqix_10-Q_2026-10-28")
LOOK = [  # company, what, pattern that must be in the filing
    ("apld", "due 112,645", r"Current portion of debt 112,645"), ("apld", "revolver 82.4 drawn, 241.0 letters of credit", r"\$ ?82\.4 million was drawn[^.]*\. ?\d* million|\$ ?241\.0 million of standby"), ("apld", "revolver 430", r"to \$ ?430\.0 million"),
    ("cifr", "due 112,704", r"Short-term borrowings 112,704"), ("cifr", "commitments 1,610.1", r"commitments of approximately \$ ?1,610\.1 million"), ("cifr", "letters of credit 40.6; cap 50", r"\$ ?40\.6 million of letters of credit outstanding"),
    ("cifr", "850 convertible, 16 Oct", r"issued \$ ?850\.0 million aggregate principal"), ("corz", "commitments 4.4bn, 202.2 passed on", r"\$ ?202\.2 million will be passed through to CoreWeave"), ("corz", "revolver 100, undrawn", r"up to \$ ?100\.0 million"),
    ("iren", "due 950", r"Debt, current portion 19 950"), ("iren", "commitments 18,947", r"commitments of \$ ?18,947 million"), ("iren", "chips 2,693 and buildings 2,131", r"net of computer hardware \( 2,131 \)[^P]*Payments for computer hardware \( 2,693 \)"),
    ("wulf", "due 81,330 + 491,544", r"Current portion of long-term debt 81,330 46,316 Short-term convertible notes 491,544"), ("wulf", "revolver 250, 74 letters of credit", r"\$ ?74\.0 million was issued under the Company's Revolving"),
    ("dlr", "due 386,470 + 2,604,401", r"386,470[\s\S]{0,200}2,604,401"), ("dlr", "nine-month cash flow 1,977,486", r"operating activities\W*1,977,486"), ("dlr", "nine-month building 3,166,212", r"3,166,212"), ("dlr", "nine-month dividends 1,802,174", r"1,802,174"),
    ("dlr", "cash 802,903 and 806,351", r"802,903[\s\S]{0,120}3,448[\s\S]{0,60}806,351"), ("dlr", "commitments 4.1bn less 314.0", r"314\.0 million, related to construction contracts of approximately\W*\$?\W*4\.1 billion"),
    ("eqix", "due 1,665 + 6", r"mortgage and loans payable 6 17 Current portion of senior notes 1,665"), ("eqix", "commitments 6.4bn", r"approximately \$ ?6\.4 billion of unaccrued capital expenditure")]
# $M. counted: for building, or expected to be released within a year. The rest: reserves for debt payments, or security
CASH = {"apld": (0.0, "the filing: 'debt service reserves and letters of credit secured by cash'. The 313 shown as current pays interest during construction"),
        "cifr": (1719.403, "current part: note money that may only be spent on named sites. The other 477 is debt-service accounts and security for a power contract"),
        "corz": (837.603 - 347.9, "348 is the debt-service reserve on the 7.75% notes; the rest is held in escrow for construction"),
        "iren": (2208.0, "'reserve accounts' for loans and letters of credit, but the filing expects 2,208 to be released within a year"),
        "wulf": (486.702 - 295.3, "295 is cash security for letters of credit to a power company; 266 is long-term. What the other 191 is for isn't said")}


def main():
    out = []; say = lambda s="": (out.append(s), print(s))
    say("1. Hand-read figures found in the saved filings"); bad = 0
    T = {c: text(open(f"data/filings/{f}.htm", "rb").read()) for c, f in Q.items()}
    for c, what, pat in LOOK:
        ok = bool(re.search(pat, T[c])); bad += not ok; say(f"   {'ok      ' if ok else 'MISSING '}{c:5s}{what}")
    k = text(open("data/filings/iren_10-K_2026-08-27.htm", "rb").read()); say(f"   {'ok      ' if '1,335.1 million' in k else 'MISSING '}iren chips 1,335.1 in the year to June 2026 (10-K); less 100 in its first quarter, over three: {(1335.081 - 100) / 3:.1f}")
    say(f"   not found: {bad} of {len(LOOK)}. Sums: Digital Realty 386.470 + 2604.401 = {386.470 + 2604.401:.3f}; Applied Digital's notes 1490 x .95607 = {1490 * .95607:.1f}; TeraWulf's 5250 x .975 = {5250 * .975:.1f}; revolvers {430 - 82.39 - 241:.1f}, {50 - 40.6:.1f}, {250 - 74:.0f}")
    m = re.search(r"further 17,374,990 Ordinary shares for total gross proceeds of approximately \$ ?(\d+) million", T["iren"]); atm = float(m.group(1))
    say(f"   LEFT OUT: IREN sold shares for ${atm:.0f}M after 30 September (its 10-Q, note 25). The file says nothing was found")
    w = re.search(r"Upon conversion of the 2030 Convertible Notes, the Company will pay[^.]*\.", T["wulf"]); say(f"   TeraWulf's convertible: '{w.group(0)[:150]}...' So counting it as due is right")
    say("2 and 3. Restricted cash by purpose ($M), and what it does to the share of a year's building that is covered")
    hand = sb.read_by_hand(); since = hand.pivot_table(index="company", columns="item", values="usd_mn", aggfunc="sum").fillna(0.0); rows = []
    for c, name in sb.BUILDERS.items():
        p = sb.panel(c, hand); a = sb.fund(p, **sb.CENTRAL); n = sb.fund(p, **{**sb.CENTRAL, "restricted": False}); q = p.copy(); q.iloc[-1, q.columns.get_loc("restricted")] = CASH[c][0]; b = sb.fund(q, **sb.CENTRAL)
        new = since.at[c, "raised_since"] - since.at[c, "due_since"] + (atm if c == "iren" else 0.0); d = sb.fund(q, **sb.CENTRAL, extra=new)
        rows.append(dict(company=name, restricted=a["restricted_cash"], for_building=CASH[c][0], covered_x061=a["covered"], covered_by_purpose=b["covered"], covered_none=n["covered"], months=12 * b["covered"], with_raised_since=d["covered"], why=CASH[c][1]))
        say(f"   {name:16s} {a['restricted_cash']:6.0f}, of which counts {CASH[c][0]:6.0f}   covered {a['covered']:.2f} -> {b['covered']:.2f} ({12 * b['covered']:.0f} months; none counted {n['covered']:.2f}); with money raised since {d['covered']:.2f}"); say(f"{'':20s}{CASH[c][1]}")
    r = pd.DataFrame(rows); say(f"   the five: restricted {r.restricted.sum() / 1e3:.1f}bn, for building {r.for_building.sum() / 1e3:.1f}bn ({r.for_building.sum() / r.restricted.sum():.0%}); middle builder {r.covered_x061.median():.2f} -> {r.covered_by_purpose.median():.2f}")
    r.to_csv("audit/builders/a051_covered.csv", index=False, float_format="%.3f"); open("audit/builders/a051_output.txt", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
