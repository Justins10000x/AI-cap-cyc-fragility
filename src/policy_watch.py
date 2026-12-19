"""
policy_watch.py -- the policy channel: passages in each company's latest 10-Q and 10-K that refer to
the US remote-access rule, the Commerce Department's interim final rule "Addressing Remote Access to
Advanced Semiconductors" (RIN 0694-AK50; announced 16 Nov 2026, effective 19 Nov 2026; data centres
already serving companies headquartered in D:5 countries need authorisation by 17 Feb 2027).

Oracle's Q2 FY27 10-Q (15 Dec 2026) says it cancelled contracts because of the rule, with $13.3B of
refundable prepayments and no amount of backlog lost (audit A014). None of the three hypotheses names
policy as a mechanism, so this is information, not a light: it lists what each filing says, and it is
the resolution aid for the RAR questions in forecasts/calendar.csv (the resolver reads the passages;
the script decides nothing).

  mention  a sentence that names the rule, or ties November 2026 to remote access, advanced computing
           (or SI) services, or customers headquartered in designated countries
  effect   a mention whose sentence, or the next one, also speaks of cancelled, terminated or reduced
           contracts, RPO, backlog, bookings, revenue or refunds (a candidate only: "may affect" is a
           risk, not an effect, and the resolver judges)

    python src/policy_watch.py      # -> results/policy_mentions.csv
"""
from __future__ import annotations
import csv
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from filing_notes import to_text   # noqa: E402

DATA = os.environ.get("DATA_DIR", "data")
OUT = os.path.join("results", "policy_mentions.csv")
RULE_EFFECTIVE = "2026-11-19"
TOPIC = r"(?:remote access|remote[- ]computing|advanced computing|(?:SI|super intelligence|AI) computing|headquartered.{0,120}(?:designated|D:5|China))"
MENTION = [re.compile(p, re.I | re.S) for p in (
    r"Addressing Remote Access to Advanced Semiconductors",
    r"remote[- ]access rule",
    r"November\s+(?:\d{1,2},\s+)?2026.{0,300}" + TOPIC,          # matched within one sentence
    TOPIC + r".{0,300}November\s+(?:\d{1,2},\s+)?2026",
)]
EFFECT = re.compile(r"cancel|terminat|reduc|remaining performance obligation|\bRPO\b|backlog|bookings|refund|lost|loss of",
                    re.I)
# sentence ends, except after common abbreviations ("the U.S. Department", "Inc. and")
SENTENCE = re.compile(r"(?<=[.!?])(?<!U\.S\.)(?<!U\.K\.)(?<!\bInc\.)(?<!\bCorp\.)(?<!\bCo\.)(?<!\bNo\.)(?<!e\.g\.)(?<!i\.e\.)"
                      r"\s+(?=[A-Z(])")


def passages(text: str) -> list:
    """[(sentence, next sentence, is_effect_candidate)] for each sentence that mentions the rule."""
    sents = [s.strip() for s in SENTENCE.split(re.sub(r"\s+", " ", text)) if s.strip()]
    out = []
    for i, s in enumerate(sents):
        if any(p.search(s) for p in MENTION):
            nxt = sents[i + 1] if i + 1 < len(sents) else ""
            out.append((s, nxt, bool(EFFECT.search(s) or EFFECT.search(nxt))))
    return out


def scan(data_dir: str = DATA) -> list:
    rows = []
    for path in sorted(glob.glob(os.path.join(data_dir, "filings", "*_10-[QK]_*.htm"))):
        co, form, filed = os.path.basename(path)[:-4].split("_")
        ps = passages(to_text(open(path, encoding="utf-8", errors="ignore").read()))
        rows.append(dict(company=co, form=form, filed=filed, after_rule=filed >= RULE_EFFECTIVE,
                         mentions=len(ps), effect_candidates=sum(e for _, _, e in ps),
                         first_mention=ps[0][0][:600] if ps else "",
                         first_effect=next((f"{s} {n}"[:900] for s, n, e in ps if e), "")))
    return rows


if __name__ == "__main__":
    rows = scan()
    os.makedirs("results", exist_ok=True)
    with open(OUT, "w", newline="") as f:
        cols = ["company", "form", "filed", "after_rule", "mentions", "effect_candidates", "first_mention", "first_effect"]
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    for r in rows:
        tag = "" if r["after_rule"] else "  (filed before the rule)"
        print(f"{r['company']:5} {r['form']:5} {r['filed']}  mentions {r['mentions']:>2}, effect candidates "
              f"{r['effect_candidates']:>2}{tag}")
    print(f"wrote {OUT}")
