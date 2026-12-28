"""
dashboard.py -- R022: one page that shows where things stand (audit/r021_r022_acceptance.md).

Two steps, so that no number is worked out on the page itself:
  tables()  writes the few small tables the page needs that no other script writes:
              results/futures.csv          the three futures from each chat's registered C, K, both and K2
              results/forecast_record.csv  each chat's scored forecasts, and each pair head to head
              results/next_releases.csv    the next five releases with their registration deadlines
              results/block_states_now.csv every block under its registered rule, all readings counted
                                           (results/block_states.csv keeps the January update's rule: only
                                           readings newer than the 13 December start)
  page()    draws results/dashboard.html from committed tables alone. Every number sits in an element that
            names its table, row and column; tests/test_dashboard.py checks each against the table.

A block is red only if its registered stress rule holds. "No reading" is grey, never a good sign.
Run by refresh.py after each download. Private: publishing it is the founder's decision.

    python src/dashboard.py
"""
from __future__ import annotations
import html
import os
import sys
from datetime import datetime, timedelta, timezone

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocks
import forecasts as fc
import snapshot

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/Justins10000x/AI-cap-cyc-fragility/blob/main/"
OUT = "results/dashboard.html"
CHATS = {"research": "Research", "audit": "Audit", "blind": "Blind"}


# ------------------------------------------------------------------ step 1: tables
def futures(regs: dict) -> pd.DataFrame:
    """F1 neither event, F2 capex turn only, F3 a credit event, split by whether it spreads (K2)."""
    rows = []
    for chat in ("research", "audit"):
        p = {r["qid"]: float(r["probability"]) for r in regs[chat] if r["qid"].startswith("R001-")}
        c, k, both, k2 = (p[f"R001-{x}"] for x in ("C", "K", "CK", "K2"))
        rows += [dict(chat=chat, future="F1", label="Holds up", pct=100 * (1 - c - k + both)),
                 dict(chat=chat, future="F2", label="Overbuilt, no credit event", pct=100 * (c - both)),
                 dict(chat=chat, future="F3a", label="Credit event that stays contained", pct=100 * (k - k2)),
                 dict(chat=chat, future="F3b", label="Credit event that spreads", pct=100 * k2)]
    return pd.DataFrame(rows).round({"pct": 1})


def record(root: str) -> pd.DataFrame:
    _, summary = fc.score(root)
    sk = pd.read_csv(os.path.join(root, "results", "forecast_scores_skill.csv"))
    rows = []
    for s in summary:
        if s["kind"] != "forecast":
            continue
        if s["author"] in CHATS:
            b = sk[(sk.author == s["author"]) & (sk.table == "skill")].set_index("group")
            u = b.loc["uninformed (0.5), same questions"]
            rows.append(dict(who=s["author"], resolved=s["n_scored"], open=s["n_open"], brier=round(s["mean_brier"], 3),
                             skill_vs_even=round(u.skill, 2), n_even=int(u.n),
                             skill_vs_base_rate=round(b.loc["base_rate"].skill, 2), n_base_rate=int(b.loc["base_rate"].n)))
        elif s["author"].startswith("head-to-head"):
            rows.append(dict(who=s["author"], resolved=s["n_scored"], head_to_head=s["mean_brier"], releases=s["releases"]))
    return pd.DataFrame(rows).astype({c: "Int64" for c in ("resolved", "open", "n_even", "n_base_rate", "releases")}
                                     if rows and "open" in rows[0] else {})


def next_releases(root: str, now: datetime, n: int = 5) -> pd.DataFrame:
    rows = []
    for c in sorted(fc.read_calendar(root), key=lambda c: c["expected_utc"]):
        t = fc._t(c["expected_utc"])
        if c["actual_utc"] or t < now:
            continue
        rows.append(dict(release=c["release"], expected_utc=c["expected_utc"], date_basis=c["date_basis"],
                         originator=c["originator"], questions=len(c["qid_list"]),
                         register_by_utc=(t - timedelta(hours=fc.LEAD_HOURS["originator"])).strftime(fc.TIME),
                         counter_by_utc=(t - timedelta(hours=fc.LEAD_HOURS["counter"])).strftime(fc.TIME)))
        if len(rows) == n:
            break
    return pd.DataFrame(rows)


def tables(root: str = ROOT, now: datetime | None = None) -> None:
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    regs, _ = fc.load(root)
    res = os.path.join(root, "results")
    futures(regs).to_csv(os.path.join(res, "futures.csv"), index=False)
    record(root).to_csv(os.path.join(res, "forecast_record.csv"), index=False)
    next_releases(root, now).to_csv(os.path.join(res, "next_releases.csv"), index=False)
    blocks.block_states(root).to_csv(os.path.join(res, "block_states_now.csv"), index=False)


# ------------------------------------------------------------------ step 2: the page
class Tables:
    """Reads committed tables and hands out marked cells. Nothing else may put a number on the page."""

    def __init__(self, root: str):
        self.root, self.cache, self.used = root, {}, set()

    def df(self, name: str) -> pd.DataFrame:
        if name not in self.cache:
            self.cache[name] = pd.read_csv(os.path.join(self.root, name), dtype=str, keep_default_na=False)
        return self.cache[name]

    def cell(self, name: str, row: int, col: str, show=lambda v: v) -> str:
        v = self.df(name).loc[row, col]
        self.used.add(name)
        e = lambda x: html.escape(str(x), quote=True)
        return f'<span class="n" data-t="{e(name)}" data-r="{row}" data-c="{e(col)}" data-v="{e(v)}">{e(show(v))}</span>'

    def link(self, name: str, text: str = "table") -> str:
        self.used.add(name)
        return f'<a href="{REPO}{name}" title="{name}">{text}</a>'


STATE = {"stress": ("Stress", "s"), "stress_more": ("Stress, and more of it", "s"), "easing": ("Easing", "e"),
         "neither": ("Neither rule met", "o"), "no_reading": ("No reading yet", "g"),
         "on_0": ("None on", "o"), "on_1": ("One on", "o"), "on_2plus": ("Two or more on", "s")}
LIGHTS = ("results/watchlist_status.csv", "results/watchlist_easing.csv", "results/watchlist_structure.csv")
# X8 sets B7's colour with a year's lag, and E2 is the same measure without it (audit, session 22). Y9, Y10 and Y11 join B12 and B10 after 7 February
ALSO = {"B7": ("E2",), "B10": ("Y10", "Y11"), "B12": ("Y9",)}
pct = lambda v: f"{float(v):g}%"
signed = lambda v: "no data" if v == "" else f"{float(v):+.2f}".replace("-", "\u2212")


def when(v: str) -> str:
    t = datetime.strptime(v, fc.TIME)
    return f"{t.day} {t:%b}, {t:%H:%M}"


def page(root: str = ROOT, snap: str | None = None) -> str:
    T = Tables(root)
    now = T.df("results/block_states_now.csv")
    jan = T.df("results/block_states.csv").set_index("block").state
    trips = T.df("reported/trips.csv")
    where = {}                                              # light code -> (table, row)
    for name in LIGHTS:
        for i, c in enumerate(T.df(name).code):
            where[c] = (name, i)
    order = {"s": 0, "e": 1, "o": 2, "g": 3}
    idx = sorted(now.index, key=lambda i: (order[STATE[now.state[i]][1]], i))
    n_s = sum(STATE[s][1] == "s" for s in now.state)
    words = "No one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen".split()
    title = f"{words[n_s].capitalize()} of {words[len(now)]} areas " + ("is" if n_s == 1 else "are") + " in stress"

    tiles = []
    for i in idx:
        label, cls = STATE[now.state[i]]
        codes = [c.split()[0] for c in now.lights[i].split(";")]
        states = dict(x.split() for x in now.lights[i].split("; "))
        lines = []
        for c in codes:
            key = "T6" if c in ("T6a", "T6b") else c
            if key in where and (states[c] == "stress" if cls == "s" else states[c] == "easing" if cls == "e" else False):
                t, r = where[key]
                lines.append(f"<p>{T.cell(t, r, 'signal')}: {T.cell(t, r, 'latest')}</p>")
                logged = [j for j in trips.index if trips.light[j] == key]
                if cls == "s" and logged:
                    lines.append(f"<p>Logged cause: {T.cell('reported/trips.csv', logged[-1], 'cause')}</p>")
        for key in ALSO.get(now.block[i], ()):                # a close relative of the light that set the state
            t, r = where[key]
            lines.append(f"<p>Beside it: {T.cell(t, r, 'signal')}: {T.cell(t, r, 'latest')}"
                         + (f"; stress if {T.cell(t, r, 'threshold')}" if "threshold" in T.df(t).columns else "") + "</p>")
        fresh = "" if jan.get(now.block[i]) != "no_reading" or cls == "g" else "<small>Nothing new since the December baseline</small>"
        big = " wide" if cls == "s" else ""
        tiles.append(f'<li class="{cls}{big}" id="{now.block[i]}"><h3>{T.cell("results/block_states_now.csv", i, "name")}</h3>'
                     f'<b>{T.cell("results/block_states_now.csv", i, "state", lambda v: STATE[v][0])}</b>{"".join(lines)}{fresh}</li>')

    fut = T.df("results/futures.csv")
    bars = ""
    for chat in ("research", "audit"):
        seg = "".join(f'<i class="{fut.future[i]}" style="flex:{fut.pct[i]}">{T.cell("results/futures.csv", i, "pct", pct)}</i>'
                      for i in fut.index if fut.chat[i] == chat)
        bars += f'<div class="bar"><strong>{CHATS[chat]}</strong><div>{seg}</div></div>'
    key = "".join(f'<li><i class="{fut.future[i]}"></i>{fut.label[i]}</li>' for i in fut.index if fut.chat[i] == "research")

    rec = T.df("results/forecast_record.csv")
    R = "results/forecast_record.csv"
    rows = "".join(f'<tr><th scope="row">{CHATS[rec.who[i]]}</th><td>{T.cell(R, i, "resolved")}</td><td>{T.cell(R, i, "open")}</td>'
                   f'<td>{T.cell(R, i, "brier")}</td><td>{T.cell(R, i, "skill_vs_even", signed)} <small>on {T.cell(R, i, "n_even")}</small></td>'
                   f'<td>{T.cell(R, i, "skill_vs_base_rate", signed)} <small>on {T.cell(R, i, "n_base_rate")}</small></td></tr>'
                   for i in rec.index if rec.who[i] in CHATS)
    h2h = "".join(f'<li>{T.cell(R, i, "head_to_head")}, on {T.cell(R, i, "resolved")} shared questions'
                  f'{" (stated more than a day apart)" if "gap" in rec.who[i] else ""}</li>'
                  for i in rec.index if rec.who[i].startswith("head-to-head"))

    C, cu = "results/cushion.csv", T.df("results/cushion.csv")       # the latest quarter and the same one in earlier years
    cushion = "".join(f'<tr><th scope="row">{T.cell(C, i, "quarter")}</th><td>{T.cell(C, i, "over_year")}</td><td>{T.cell(C, i, "over_pace")}</td>'
                      f'<td>{T.cell(C, i, "liquid_bn")}</td></tr>' for i in range(0, len(cu), 4))

    A, ad = "results/customer_advances.csv", T.df("results/customer_advances.csv")       # a description (audit A061), newest quarter first, then the four together
    advances = "".join(f'<tr><th scope="row">{T.cell(A, i, "quarter")}</th>' + "".join(f'<td>{T.cell(A, i, c)}</td>' for c in ("billed_ahead", "not_yet_paid", "net", "can_be_cancelled")) + "</tr>"
                       for i in ad.index)

    X = "results/spacex.csv"                                        # added 28 Dec 2026 (audit A063): not one of the companies events C and K name
    spacex = "".join(f'<tr><th scope="row">{lab}</th>' + "".join(f"<td>{T.cell(X, i, c)}</td>" for c in ("spending", "covered", "short_by")) + "</tr>"
                     for i, lab in ((0, "At September's pace"), (1, "At its plan for this quarter"), (3, "The same, with cash flow at September's pace"), (4, "And if its leased chips are part of that plan")))

    nr, N = T.df("results/next_releases.csv"), "results/next_releases.csv"
    rel = "".join(f'<tr><th scope="row">{T.cell(N, i, "release")}</th><td>{T.cell(N, i, "expected_utc", when)}'
                  f'{" <small>estimated</small>" if nr.date_basis[i] == "estimated" else ""}</td>'
                  f'<td>{CHATS[nr.originator[i]]}, {T.cell(N, i, "register_by_utc", when)}</td><td>{T.cell(N, i, "counter_by_utc", when)}</td>'
                  f'<td>{T.cell(N, i, "questions")}</td></tr>' for i in nr.index)

    word = {"TRIPPED": "Stress", "stress": "Stress", "easing": "Easing", "clear": "Clear", "neither": "Neither"}
    alll = "".join(f'<tr class="{"s" if T.df(t).status[i] in blocks.STRESS_WORDS else ""}"><th scope="row">{T.df(t).code[i]}</th>'
                   f'<td>{T.cell(t, i, "signal")}</td><td>{T.cell(t, i, "latest")}</td>'
                   f'<td>{T.cell(t, i, "status", lambda v: word.get(v, v.capitalize()))}</td></tr>' for t in LIGHTS for i in T.df(t).index)
    snap = snap or snapshot_date(root)
    link = T.link
    body = TEMPLATE
    for k, v in dict(TITLE=title, SNAP=snap, TILES="".join(tiles), BARS=bars, KEY=key, ROWS=rows, H2H=h2h, REL=rel, ALL=alll, CUSHION=cushion, L_CUSHION=link(C), SPACEX=spacex, L_SPACEX=link(X), ADVANCES=advances, L_ADVANCES=link(A),
                     L_BLOCKS=link("results/block_states_now.csv"), L_FUT=link("results/futures.csv"), L_REC=link(R),
                     L_REL=link(N), L_LIGHTS=", ".join(link(t, w) for t, w in zip(LIGHTS, ("stress", "easing", "credit structure")))).items():
        body = body.replace("{{" + k + "}}", v)
    assert "{{" not in body, "a slot in the page was not filled"
    return body


def snapshot_date(root: str) -> str:
    d = snapshot.current(os.path.join(root, "data"))
    if d is None:
        return "an unrecorded snapshot"
    t = datetime.strptime(str(d)[:8], "%Y%m%d")
    return f"{t.day} {t:%B %Y}"


TEMPLATE = open(os.path.join(ROOT, "src", "dashboard_template.html"), encoding="utf-8").read()


def main() -> None:
    os.chdir(ROOT)
    tables()
    text = page()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {OUT} ({len(text) // 1024} KB), {text.count('data-v=')} marked values")


if __name__ == "__main__":
    main()
