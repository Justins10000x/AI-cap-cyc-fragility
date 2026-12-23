"""
a044_market_scoring.py -- is forecasts/market_prices.csv scored as it says? A copy of the registers is given invented outcomes in a scratch folder, src/forecasts.py scores it,
and the numbers are worked out again by hand. Nothing in the project is written.

    python3 -B audit/scoring/a044_market_scoring.py
"""
from pathlib import Path
import csv
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import forecasts as f  # noqa: E402

FAKE = {"META-Q4-CAPEX27-GE180": 1, "META-Q4-CAPEX27-GE200": 1, "GOOGL-Q4-CAPEX27-GE300": 1, "GOOGL-Q4-CAPEX27-GE350": 0, "AMZN-Q4-CAPEX27-GE270": 1, "AMZN-Q4-CAPEX27-GE300": 0,
        "CRWV-BANKRUPT-2027": 0, "ORCL-JUNK-EITHER-2027H1": 0}


def main():
    reg = {}
    for who, p in (("research", "forecasts/register.csv"), ("audit", "audit/register.csv")):
        for r in csv.DictReader(open(ROOT / p, encoding="utf-8")):
            reg[who, r["qid"]] = r
    price = {}
    for r in sorted(csv.DictReader(open(ROOT / "forecasts/market_prices.csv", encoding="utf-8")), key=lambda r: r["read_utc"]):
        price.setdefault(r["qid"], float(r["probability"]))
    for q in FAKE:
        r = reg["audit", q]
        if r["baseline"] == "market_implied":
            price[q] = float(r["baseline_probability"])
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for d in ("forecasts", "audit", "blind", "results"):
            (t / d).mkdir()
            for x in (ROOT / d).glob("*.csv"):
                shutil.copy(x, t / d / x.name)
        with open(t / "forecasts/outcomes.csv", "a", newline="", encoding="utf-8") as o:
            w = csv.writer(o)
            for q, y in FAKE.items():
                w.writerow([q, y, "2027-02-05", "research", "invented for a test"])
        s = {(r["author"], r["group"]): r for r in f.skill(str(t)) if r["table"] == "skill"}
        rows, summ = f.adjustments(str(t))
        rel = f.release_of(f.load(str(t))[0], f.read_calendar(str(t)))
        print("releases used for clustering:", {q: rel(q) for q in FAKE})
    for who in ("research", "audit"):
        bc = sum((float(reg[who, q]["probability"]) - y) ** 2 for q, y in FAKE.items()) / len(FAKE)
        bb = sum((price[q] - y) ** 2 for q, y in FAKE.items()) / len(FAKE)
        r = s[who, "market_implied"]
        print(f"{who:9s} n {r['n']} (expected {len(FAKE)}); Brier {r['brier']:.5f} by hand {bc:.5f}; market {r['baseline_brier']:.5f} by hand {bb:.5f}; skill {r['skill']:+.3f} by hand {1 - bc / bb:+.3f}")
    print("which price is used for my two questions:", {q: price[q] for q in ("CRWV-BANKRUPT-2027", "ORCL-JUNK-EITHER-2027H1")})
    print("blind chat rows on these questions today:", [q for q in FAKE if any(r["qid"] == q for r in csv.DictReader(open(ROOT / "blind/register.csv", encoding="utf-8")))])


if __name__ == "__main__":
    main()
