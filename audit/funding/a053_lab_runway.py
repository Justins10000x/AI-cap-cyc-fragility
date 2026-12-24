"""
a053_lab_runway.py -- Astra AS017: does "Anthropic could pay its bills for about three years with no new money" (A033) hold? No.
CONFLICT: the audit is Claude, made by Anthropic. The error made Anthropic look safer than the filing supports.
Inputs, $ billion, are Astra's readings of the 424B4 of 19 Nov 2026 (accession 0001628280-26-074944). Astra is made by OpenAI, a competitor. I haven't read the filing myself.

    python3 -B audit/funding/a053_lab_runway.py
"""
cash = 131.845 + 117.0 - 4.3; first, to2030, total = 70.7, 451.6, 900.9
rest = (to2030 - first) / 3.25                       # October 2027 to December 2030
print(f"Cash after November's offering and its tax: {cash:.1f}. Signed commitments: first year {first}, to the end of 2030 {to2030}, all {total}")
print(f"   covers the first year {cash / first:.2f} times, and {cash / to2030:.0%} of everything to 2030")
print(f"A033 divided cash by the FIRST year's commitments and called it years. But the bill grows: {first} in year one, about {rest:.0f} a year after that")
print(f"   on commitments alone, with no revenue at all, cash lasts {1 + (cash - first) / rest:.1f} years, not {cash / first:.1f}. Pay, tax and anything not yet signed would shorten it; revenue would lengthen it. Neither is known, so no number of years is supported")
thru27 = first + rest / 4
print(f"What still holds: commitments to the end of 2027 come to about {thru27:.0f}, {cash / thru27:.1f} times covered. So signed bills through 2027 don't depend on new money")
use = cash - 5.0
print(f"Its credit agreement needs $5B of free cash at each quarter end (Astra AS021), so {use:.1f} can be spent: first year {use / first:.2f} times, to the end of 2027 {use / thru27:.1f} times, to 2030 {use / to2030:.0%}")
for c, b in ((100, 75), (130, 75), (100, 45), (130, 45)):
    print(f"   OpenAI, press figures only: {c} of cash, {b} a year of burn: {c / b:.1f} years")
