"""
A071 (29 Dec 2026): SpaceX's September 10-Q read from the filing itself (data/filings/spcx_10-Q_2026-10-22.htm), which has now arrived.

    ~/auditenv2/bin/python -B audit/spacex/a071_filing.py > audit/spacex/a071_output.txt

CONFLICT: Anthropic made this chat, is SpaceX's largest computing customer (by press), and competes with its AI unit.
"""
import html, re
t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", open("data/filings/spcx_10-Q_2026-10-22.htm", errors="ignore").read())))
def has(words): i = t.find(words); print(f"   {'found' if i >= 0 else 'NOT FOUND':10} \"{words}\""); return i >= 0
print("1. PRESS CLAIMS NOW IN THE FILING")
has("Customer B 34.5 %"); has("terminable by either party upon 90 days"); has("used to repay the SpaceX Bridge Loan"); has("Total $ 37,840")
print("\n2. THE 37.8 OF PURCHASES IT CAN'T CANCEL IS MOSTLY RADIO SPECTRUM, NOT CHIPS")
has("It also includes the Company’s commitments under the Spectrum Transaction, which are payable in cash and in the Company’s Class A common stock")
shares, cash, i26, i27 = 11.1, 8.5, 1.241 - .856, .828; total, y27 = 37.840, 25.569
print(f"   EchoStar's licences: {shares} in new shares, up to {cash} in cash at closing (expected 30 November 2027), interest of {i26:.2f} this quarter and {i27:.2f} in 2027: {shares + cash + i26 + i27:.1f} of the {total:.1f}")
print(f"   of the {y27:.1f} shown for 2027, about {shares + cash + i27:.1f} is that deal, so about {y27 - shares - cash - i27:.1f} is AI equipment and services. In all, about {total - shares - cash - i26 - i27:.1f} is not spectrum")
print(f"   cash still to pay for spectrum: {i26:.2f} in 2026 and {cash + i27:.1f} in 2027")
print("\n3. LIMIT ON SECURED BORROWING")
has("restrictions on additional liens in excess of 7.5 % of the Company’s consolidated total assets")
assets, valor = 254.045, 2.181 + 10.716; print(f"   7.5% of assets of {assets:.1f} is {.075 * assets:.1f}. The Valor equipment leases, booked as debt, are {valor:.1f}. Whether they use up the limit depends on carve-outs that the 10-Q doesn't give")
print("\n4. OTHER"); has("$5,000 million available to borrow under the SpaceX Credit Facility"); has("product rebates of $1,372 million")
print("   upfront payments came from space and connectivity customers, not computing: deferred revenue rose in those"); has("from upfront payments from our Space and Connectivity customers")
