"""A028: attack on research's 2027 capex bands (src/capex_season.py, 22 Dec 2026). Read-only. python -B audit/a028_capex_bands.py
Nine-month 2026 spending on each company's guided basis: Microsoft 118.1 and Meta 85.8 (with leases) from trackers read 22 Dec (secondary);
Alphabet 132.0 and Amazon 175.7 from the SEC snapshot 20261218. Third quarter on the same bases: 45.2, 34.9, 51.4, 77.3."""
import sys; sys.path.insert(0, "src"); import capex_season as s
G = {"Amazon": 220, "Alphabet": 200, "Meta": 140, "Microsoft": 170}; N = {"Amazon": 175.7, "Alphabet": 132.0, "Meta": 85.8, "Microsoft": 118.1}; Q3 = {"Amazon": 77.3, "Alphabet": 51.4, "Meta": 34.9, "Microsoft": 45.2}
out = []; P = lambda x="": (out.append(x), print(x)); E = s.CONSENSUS; g = sum(E.values()) / sum(G.values()) - 1
P(f"1. All four give exactly the analysts' figure: {g:+.1%}. The bands call that: '{s.band(g)[0]}'")
for c in G: P(f"      {c} alone, exactly the analysts' figure: {E[c]/G[c]-1:+.0%} -> '{s.band(E[c]/G[c]-1)[0]}'")
P("2. Growth from simply holding the fourth quarter's pace through 2027")
q4 = {c: G[c] - N[c] for c in G}; hold = {c: max(q4[c], Q3[c]) if c == "Amazon" else q4[c] for c in G}
for label, q in (("fourth quarter as guided", q4), ("same, but Amazon repeats its third quarter", hold)):
    y = sum(N.values()) + sum(q.values()); r = 4 * sum(q.values()); P(f"      {label}: Q4 ${sum(q.values()):.0f}B, 2026 ${y:.0f}B, flat 2027 ${r:.0f}B = {r/y-1:+.0%}; analysts' ${sum(E.values()):.0f}B is {sum(E.values())/y-1:+.0%} on 2026 and {sum(E.values())/r-1:+.0%} on the flat pace")
P(f"3. Amazon's guide leaves ${q4['Amazon']:.0f}B for Q4, after ${Q3['Amazon']:.0f}B in Q3 ({q4['Amazon']/Q3['Amazon']-1:+.0%}). If it repeats Q3, 2026 is ${N['Amazon']+Q3['Amazon']:.0f}B and the analysts' figure is {E['Amazon']/(N['Amazon']+Q3['Amazon'])-1:+.0%}")
open("audit/a028_output.txt", "w").write("\n".join(out) + "\n")
