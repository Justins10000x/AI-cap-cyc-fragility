"""
a063_spacex.py -- SpaceX isn't on this project's map. Should it be? $ billion.
CONFLICT, twice over: the audit is Claude, made by Anthropic. Anthropic is SpaceX's largest computing customer, and SpaceX owns xAI, a competitor of Anthropic. Astra should check this.

Read from SpaceX's 10-Q for September 2026 (0001628280-26-066880) through a web tool: cash, debt, cash flow, capital spending, purchase obligations.
From the press: the fourth-quarter plan (35 to 40), the chip lease of November (Saturn Funding Trust), analysts' figures for 2027, JPMorgan's outlook of December 2026.

    python3 -B audit/spacex/a063_spacex.py
"""
cash, due, debt = 51.294 + 38.561, 2.698, 38.989
ocf9, capex9, capq, ocfq, ocf_year = 13.097, 48.069, 19.593, 9.6, 15.8        # ocfq and ocf_year: press sums of filed figures
own = ocf_year + .75 * cash - due
print("1. The same test as X051: a year's cash flow and three quarters of cash, less debt due (no dividends)")
print(f"   own money {own:.0f}. Cash and securities {cash:.1f}, debt {debt:.1f}, nine months' cash flow {ocf9} against {capex9} spent")
for lab, x in (("the September quarter's pace", 4 * capq), ("the plan for the December quarter, middle 37.5", 150.0), ("JPMorgan's 2027", 295.0), ("Evercore's 2027", 336.0), ("Deutsche Bank's 2027", 207.0)):
    print(f"   {lab}: {x:.0f} a year, covered {own / x:.2f}, short by {max(0, x - own):.0f}")
print("   For scale, X051 at the latest pace: Oracle short by 62, Amazon 62, CoreWeave 38, all six 162. The first line flatters: this pile of cash is the share sale of June, and can be spent once")
print("2. Owed but not on the balance sheet")
lease, down = 42.7, 7.1
print(f"   chips leased for about five years through Saturn Funding Trust: {lease} of debt sold or planned (32.1 of bonds at up to 8.26%, the rest loans and private notes), after {down} paid up front. SpaceX's own debt is {debt:.0f}, so this more than doubles it")
print(f"   evenly over five years at 8%: about {lease * .08 / (1 - 1.08 ** -5):.0f} a year of rent, against {ocfq * 4:.0f} of cash flow at the September quarter's pace")
print("   signed purchases that can't be cancelled: 37.8, of which 25.6 in 2027 and 2.3 in the rest of 2026")
print("3. JPMorgan's outlook, taken apart (six companies: the project's five and SpaceX)")
six26, six27, gap27, five2 = 914, 1700, 475, 2240
s26 = capex9 + 37.5; f26 = six26 - s26; f27 = five2 - f26
print(f"   2026: {six26}, less SpaceX's {s26:.0f} leaves the five at {f26:.0f}. 2027: the five at {f27:.0f} and SpaceX at {six27 - f27:.0f}, which fits JPMorgan's separate 295")
print(f"   2027 cash flow must be {six27 - gap27}, so spending is covered {1 - gap27 / six27:.2f} times; 2026 about {1 - 121 / six26:.2f}; 2028 {1 - 334 / 2000:.2f}")
for o in (130, 150):
    print(f"   the four giants, if Oracle spends {o}: {f27 - o:.0f}. X052 says they can fund 1,006 to 1,185 themselves, once. So {f27 - o - 1185:.0f} to {f27 - o - 1006:.0f} would have to be borrowed or raised")
