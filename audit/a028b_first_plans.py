"""A028, part 2: research's rebuilt capex rule (pace = plan / 4 x fourth quarter) run on the first plans of earlier years. python -B audit/a028b_first_plans.py
Plans ($B): 2025, Amazon 100 (TechCrunch, 6 Feb 2025), Alphabet 75, Meta 60-65. 2026, Amazon 200, Alphabet 175-185, Meta 115-135 (TechCrunch, 5 Feb 2026). 2024, Meta
30-37 (Investing.com call summary); Alphabet and Amazon gave no figure. Fourth quarters: Amazon 26.3 (cash), Meta 7.9 (with leases); the others from SEC snapshot 20261218,
Meta's 2024 and 2025 without lease principal (about 0.4 to 0.7 more with it). Outcomes: SEC data; 2026 is October's guidance."""
import sys; sys.path.insert(0, "src"); import capex_season as s
Y = {2024: ({"Meta": 33.5}, {"Meta": 7.9}, {"Meta": 37.3}), 2025: ({"Amazon": 100, "Alphabet": 75, "Meta": 62.5}, {"Amazon": 26.3, "Alphabet": 14.3, "Meta": 14.4}, {"Amazon": 131.8, "Alphabet": 91.4, "Meta": 69.7}),
     2026: ({"Amazon": 200, "Alphabet": 180, "Meta": 125}, {"Amazon": 39.5, "Alphabet": 27.9, "Meta": 21.4}, {"Amazon": 220, "Alphabet": 200, "Meta": 140})}
r = lambda p: "peaks, then falls" if p < s.FALLING else "levels off" if p <= s.RISING else "keeps rising"; out = []
for y, (plan, q4, act) in Y.items():
    P, Q, A = (sum(d.values()) for d in (plan, q4, act)); out.append(f"{y} ({', '.join(plan)}): first plan ${P:.0f}B, pace {P/4/Q:.2f} -> '{r(P/4/Q)}'. Then ${A:.0f}B, pace {A/4/Q:.2f} -> '{r(A/4/Q)}'. Beat its first plan by {A/P-1:.0%}")
out.append("Three years, one of them a single company: a warning about the wording, not a basis for new cut-offs"); print("\n".join(out)); open("audit/a028b_output.txt", "w").write("\n".join(out) + "\n")
