"""A030 (audit): could losses at lenders carry a failure from one AI borrower to the rest? Arithmetic on published figures. python -B audit/lenders/a030_stress.py
Sources, read 23 Dec 2026. BIS Bulletin 143 (16 Dec 2026); Athene, 'Athene's Role in Financing AI-Related Infrastructure' (30 Sep 2026 figures, gross of ACRA minorities) and
ir.athene.com (regulatory capital $38B, excess equity capital $1.8B); NAIC 2021 life bond factors (2.B 1.523%, 3.A 3.151%, before tax); JPMorgan third quarter (CET1 $304B);
MUFG 30 Jun 2026 (CET1 16.2 trillion yen; 155 yen to the dollar ASSUMED). Loan sizes: reported/debt_holders.csv (press). What each bank still holds is NOT public."""
out = []; P = lambda s="": (out.append(s), print(s))
P("1. Life insurers together (BIS, end-2025): worst case loses $14B on AI debt, about 2% of capital; the worst-hit tenth of AI holders over 7%")
P("2. Athene"); C, X = 38.0, 1.8; P(f"   all digital infrastructure $12.9B = {12.9/C:.0%} of $38B regulatory capital (the press's 105% divides by a narrower US surplus)")
for n, b in (("Oracle", 2.4), ("SpaceX/xAI", 3.1), ("Oracle and SpaceX/xAI", 5.5)): P(f"   {n} ${b}B: a 30 / 60% loss = ${b*.3:.1f}B / ${b*.6:.1f}B = {b*.3/C:.1%} / {b*.6/C:.1%} of regulatory capital, against ${X}B of excess equity capital")
P("3. What an Oracle cut to junk costs insurers, with no missed payment"); d = .03151 - .01523
P(f"   required capital rises {d:.2%} of the bonds held: about ${10*d*1000:.0f}M on the $10B of Oracle bonds US life insurers held in June, against roughly $650-700B of capital")
P("   Mortgage loans are graded on the property (CM1-CM5), so most of Athene's Oracle exposure ($1.7B of $2.4B) wouldn't be re-graded by the cut itself")
P("4. Banks: Oracle landlords' construction loans of $65.6B, 40% loss")
for n, cap, book in (("JPMorgan", 304, 19 + 9.6), ("MUFG", 16.2e3 / 155, 19)):
    for h, l in ((1.0, "if it sold none of its half"), (.3, "if 70% was sold")): P(f"   {n}: {l}, holds ${book*h:.1f}B, loses ${book*h*.4:.1f}B = {book*h*.4/cap:.1%} of CET1")
P(f"   everyone together: ${65.6*.4:.0f}B over more than 20 lenders")
P("5. What new landlord notes have cost (five-year, first claim on one campus; yield at issue)")
def ytm(price, c, n=10):
    lo, hi = 0, .5
    for _ in range(80):
        m = (lo + hi) / 2; v = sum(c / 2 / (1 + m / 2) ** k for k in range(1, n + 1)) + 100 / (1 + m / 2) ** n; lo, hi = (m, hi) if v > price else (lo, m)
    return lo
for d, n, c, px, t in (("Oct 2025", "WULF Compute $3.2B", 7.75, 100, "Fluidstack, Google backstop"), ("Nov 2025", "Cipher Compute $1.4B", 7.125, 100, "Fluidstack, Google backstop"), ("Nov 2025", "APLD ComputeCo $2.35B", 9.25, 97, "CoreWeave"),
    ("Jun 2026", "Stingray $0.8B", 6.0, 99.75, "Amazon"), ("Jul 2026", "Galaxy Helios II $3.5B", 9.875, 99.5, "CoreWeave"), ("8 Dec 2026", "APLD ComputeCo 4 $1.49B", 8.5, 95.607, "Meta guarantees the lease"), ("16 Dec 2026", "Raylan (TeraWulf) $5.25B", 10.25, 97.5, "Anthropic; Google backstop only once built")):
    P(f"   {d:11s} {n:26s} {c:6.3f}% at {px:7.3f} -> about {ytm(px, c):5.1%}   {t}")
P("   Simple five-year bullet arithmetic; real terms repay early, so these are close, not exact. Sources: company releases, Yahoo Finance (LCD), Nameplate Report")
open("audit/lenders/a030_output.txt", "w").write("\n".join(out) + "\n")
