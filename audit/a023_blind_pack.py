"""R023: build the blind forecaster's question pack from both registers, stripped of everything that
would leak the project's analysis. Kept: qid, statement, resolution rule, release time and forecast
deadline, resolves-by date. Dropped: every probability, timing evidence (it carries reasoning), origin
notes, baselines. Only questions still open to forecasting are included: not yet resolved, release not
yet passed, and resolves_by in the future.
Run from the repo root: python audit/a023_blind_pack.py  ->  audit/blind_pack/questions_open.csv
Read-only on everything except audit/blind_pack/."""
import csv, datetime, os
now = datetime.datetime.now(datetime.timezone.utc)
T = lambda s: datetime.datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=datetime.timezone.utc)
def rows(p):
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []
resolved = {r["qid"] for p in ("audit/outcomes.csv", "forecasts/outcomes.csv") for r in rows(p)}
cal = {r["release_id"]: r for r in rows("forecasts/calendar.csv")}
for r in rows("audit/calendar_qids.csv"):
    if r.get("expected_utc"): cal.setdefault(r["release_id"], {})["expected_utc"] = r["expected_utc"]
# ruled void by the originator, void not yet entered by the resolver (audit/ipe/rulings_2026-12-23.md)
VOIDED = {"GDP-Q426-INFO-GE20", "GDP-Q426-INFO-GE40", "GDP-Q426-INFO-GE60"}
resolved |= VOIDED
qs = {}
for p in ("forecasts/register.csv", "audit/register.csv"):
    for r in rows(p):
        q = r["qid"]
        if q in qs or q in resolved or r.get("kind") == "nowcast":
            continue
        if r["resolution_rule"].startswith("Identical to"):   # a counter-forecast row: use the originator's (A017, fixed 20 Dec)
            continue
        rel = (r.get("release_id") or "").strip()
        release_utc = cal.get(rel, {}).get("expected_utc", "") if rel else ""
        rb = (r.get("resolves_by") or "").strip()
        if release_utc and T(release_utc) - datetime.timedelta(hours=2) <= now:
            continue                                   # too late to forecast before the release
        if rb[:4].isdigit() and len(rb) >= 10 and datetime.date.fromisoformat(rb[:10]) < now.date():
            continue
        rule = r["resolution_rule"]
        if rule.startswith("Identical to forecasts/register.csv qid"):
            continue                                   # a counter-forecast row; the original carries the rule
        rule = rule.replace("2026Q3.json (0.495)", "2026Q3.json (value withheld: it is one of the project's own readings)")
        assert "0.495" not in rule, q
        deadline = (T(release_utc) - datetime.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%MZ") if release_utc else ""
        qs[q] = dict(qid=q, statement=r["statement"], resolution_rule=rule, release_utc=release_utc,
                     forecast_deadline_utc=deadline, resolves_by=rb)
os.makedirs("audit/blind_pack", exist_ok=True)
out = "audit/blind_pack/questions_open.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["qid", "statement", "resolution_rule", "release_utc", "forecast_deadline_utc", "resolves_by"])
    w.writeheader(); w.writerows(sorted(qs.values(), key=lambda d: (d["forecast_deadline_utc"] or "9999", d["qid"])))
print(f"{len(qs)} open questions -> {out} (built {now:%Y-%m-%dT%H:%MZ})")
