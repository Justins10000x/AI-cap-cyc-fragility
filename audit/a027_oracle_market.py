"""A027: what Oracle's default insurance says, and what it does to R021. Read-only. python -B audit/a027_oracle_market.py
CDS readings are secondary (press, read 22 Dec 2026): 384.87bp on 4 Dec, a reported record 420bp close on 8 Dec, 377.5 before and 374 after results,
near 380 on 18 Dec (about 2bp inside a high-yield index). Other prints that week: 316, 349."""
import sys; sys.path.insert(0, "audit"); import io, contextlib, math
with contextlib.redirect_stdout(io.StringIO()): import a025b_contagion_check as c
print("1. Default odds the insurance implies (40% recovery, risk-neutral, so above real-world odds)")
for bp in (316, 374, 420): h = bp / 1e4 / .6; print(f"   {bp}bp: {1-math.exp(-h):.1%} in a year, {1-math.exp(-2*h):.1%} in two, {1-math.exp(-5*h):.0%} in five")
print("   These are odds of DEFAULT. K also counts junk at two agencies, which is likelier than default.")
print("2. R021 with a higher stand-alone chance of two-agency junk for Oracle (correlation only, tau 0.5)")
for p in (.031, .07, .105, .15, .20, .25): print(f"   Oracle alone {p:.1%}: follows CoreWeave {c.second('crwv','orcl',p0=p)[0]:.0%}; CoreWeave follows Oracle {c.second('orcl','crwv',p0=p)[0]:.0%}")
