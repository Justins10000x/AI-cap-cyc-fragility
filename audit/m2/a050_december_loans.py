"""
a050_december_loans.py -- Astra AS014: December's money, without counting anything twice, and how a customer's trouble could reach CoreWeave's spending before any default. $ billion.
Sources: 10-Q for September 2026 (debt note, liquidity table); 7 and 14 December announcements (press copies of the release and the 8-K; the filings themselves aren't in data/).

    python3 -B audit/m2/a050_december_loans.py
"""
revolver = 2.500 - 1.200 - .546; d40 = 8.5 - 4.583; d55 = 2.6 - 1.555; dec = 4.347; parent = 3.0 + .65 + 1.5
print(f"Undrawn at 30 September: revolver {revolver:.3f}, DDTL 4.0 {d40:.3f}, DDTL 5.5 {d55:.3f}, total {revolver + d40 + d55:.3f}; the company's own table says 5.653, {revolver + d40 + d55 - 5.653:.3f} less")
print(f"December: shares and warrants 3.0, shares sold in the market 0.65, customer prepayment 1.5, new loan {dec}: {parent + dec:.2f}, which IS the 'more than 9.5'. The 14 December filing is the same loan closing. Adding it again would give {parent + 2 * dec:.1f}")
print(f"   free for the parent to use: {parent:.2f}; tied to one customer's equipment: {dec}")
tied = d40 + d55 + dec
print(f"Undrawn loans with December's, if nothing was drawn since September: {tied + revolver:.2f}, of which tied to equipment {tied:.2f} ({tied / (tied + revolver):.0%}); that is {tied / 27.618:.0%} of the last four quarters' capex (27.6)")
print("Draws end: DDTL 5.5 on 31 December 2026, DDTL 4.0 on 30 June 2027, December's loan on 30 September 2027")
