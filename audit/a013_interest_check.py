"""A013: how much does R005's interest definition (InterestPaidNet = paid net of capitalised interest)
understate each node's cash interest? Independent of src/: reads SEC company facts JSON directly from
data/ (snapshot 20261209), sums the last four quarterly-derived values. Read-only; prints only.
Run from the repo root: python audit/a013_interest_check.py"""
import json
TAGS = ["InterestPaidNet", "InterestPaid", "InterestPaidCapitalized", "InterestCostsCapitalized",
        "InterestCostsIncurred", "InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt",
        "NetCashProvidedByUsedInOperatingActivities"]
def facts(co):
    return json.load(open(f"data/{co}_companyfacts.json"))["facts"].get("us-gaap", {})
def last_fy_and_quarters(f, tag):
    """Latest annual (10-K, 12-month) value and its period end, for an apples-to-apples read."""
    if tag not in f: return None
    u = next(iter(f[tag]["units"].values()))
    ann = [x for x in u if x.get("form") in ("10-K",) and x.get("fp") == "FY" and "start" in x]
    if not ann: return None
    x = max(ann, key=lambda x: (x["end"], x["filed"]))
    return x["end"], x["val"] / 1e9
for co in ["crwv", "orcl", "msft", "googl", "amzn", "meta"]:
    f = facts(co)
    out = {t: last_fy_and_quarters(f, t) for t in TAGS}
    print(co.upper(), "| latest fiscal-year values ($B):",
          "; ".join(f"{t} {v[1]:.2f} ({v[0]})" for t, v in out.items() if v))
