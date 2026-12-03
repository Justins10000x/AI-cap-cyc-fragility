"""Figure for history v1. Run from repo root after history.py."""
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

SURF, INK, INK2, MUT = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984"
BLUE, ORANGE, AQUA, NEUTRAL = "#2a78d6", "#eb6834", "#1baf7a", "#c9c8c2"
S = pd.read_csv("results/history_signals.csv", index_col=0, parse_dates=True)
R = pd.read_csv("results/history_scores.csv")
import history as h
d = {k: h.load(k) for k in h.FILES}
EV = {"capex": [e for e in h.capex_events(d["ipe"]) if e >= pd.Timestamp(h.START)],
      "equity": [e for e in h.equity_events(d["nasdaq"]) if e >= pd.Timestamp(h.START)]}
NAMES = {"orders_core": "core capital-goods orders falling", "orders_tech": "tech orders falling",
         "capex_decel": "IT investment growth halved", "earnings_squeeze": "profits falling, IT capex rising",
         "credit": "Baa credit spread +1pt", "supplier_decel": "chip production growth halved",
         "any3": "three or more on"}
ORDER = ["orders_core", "capex_decel", "earnings_squeeze", "credit", "any3", "orders_tech", "supplier_decel"]


def style(ax, grid="y"):
    ax.set_facecolor(SURF)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=8.8)
    if grid: ax.grid(axis=grid, alpha=.18, lw=.6, color=MUT)
    ax.set_axisbelow(True)


fig = plt.figure(figsize=(13, 10.8), facecolor=SURF)
gs = fig.add_gridspec(2, 1, hspace=.32, height_ratios=[1.25, 1])

# ---- A: timeline of signals and events
ax = fig.add_subplot(gs[0]); style(ax, grid=None)
for i, k in enumerate(ORDER[::-1]):
    v = S[k]
    on = v == 1
    for start, grp in (on != on.shift()).cumsum()[on].groupby((on != on.shift()).cumsum()[on]):
        idx = on[(on != on.shift()).cumsum() == start].index
        ax.add_patch(plt.Rectangle((idx[0], i - .32), idx[-1] - idx[0] + pd.Timedelta(days=30), .64,
                                   color=BLUE if k != "any3" else INK2, lw=0, zorder=3))
    nod = v.isna()
    if nod.any() and v.first_valid_index() is not None and v.first_valid_index() > S.index[0]:
        ax.add_patch(plt.Rectangle((S.index[0], i - .32), v.first_valid_index() - S.index[0], .64,
                                   facecolor="none", hatch="////", edgecolor=NEUTRAL, lw=0, zorder=2))
for e in EV["capex"]:
    ax.axvline(e, color=ORANGE, lw=1.8, zorder=4)
for e in EV["equity"]:
    ax.axvline(e, color=INK, lw=1, ls=":", zorder=4)
import matplotlib.dates as mdates
ax.xaxis_date()
ax.xaxis.set_major_locator(mdates.YearLocator(4))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.set_yticks(range(len(ORDER)), [NAMES[k] for k in ORDER[::-1]], fontsize=9, color=INK2)
ax.set_ylim(-.7, len(ORDER) - .3)
ax.set_xlim(S.index[0], S.index[-1] + pd.Timedelta(days=60))
ax.legend(handles=[Patch(color=BLUE, label="signal on"),
                   Line2D([0], [0], color=ORANGE, lw=1.8, label="IT capex downturn begins"),
                   Line2D([0], [0], color=INK, lw=1, ls=":", label="Nasdaq peak before a 30%+ fall"),
                   Patch(facecolor="none", hatch="////", edgecolor=NEUTRAL, label="no data")],
          loc="upper center", bbox_to_anchor=(.5, -.06), ncol=4, fontsize=8.6, frameon=False, labelcolor=INK)
ax.set_title("A. Analogues of our warning lights, 1986–2026: when each was on, against past downturns",
             fontsize=11, weight="bold", color=INK, loc="left", pad=8)

# ---- B: skill vs chance, capex and equity events
ax = fig.add_subplot(gs[1]); style(ax, grid="x")
rows = []
for k in ORDER:
    for et in ("capex", "equity"):
        r = R[(R.signal == k) & (R.event == et)].iloc[0]
        rows.append((k, et, r.skill, r.null_skill_mean, r.q_skill))
y = np.arange(len(ORDER))[::-1]
for j, (et, colr, off) in enumerate((("capex", ORANGE, .19), ("equity", INK2, -.19))):
    vals = [r for r in rows if r[1] == et]
    sk = np.array([r[2] for r in vals]); nu = np.array([r[3] for r in vals]); q = np.array([r[4] for r in vals])
    ax.barh(y + off, sk, .34, color=colr, alpha=1, edgecolor=SURF, lw=1.5, zorder=3,
            label=f"vs {'IT capex downturns' if et == 'capex' else 'Nasdaq bear markets'}")
    ax.scatter(nu, y + off, marker="|", s=120, color=INK, zorder=4)
    for yi, s_, qi in zip(y + off, sk, q):
        ax.text(max(s_, 0) + .02, yi, f"q={qi:.2f}" + (" ✓" if qi <= .05 else ""), va="center", fontsize=7.8,
                color=INK, weight="bold" if qi <= .05 else "normal")
ax.axvline(0, color=MUT, lw=.8)
ax.set_yticks(y, [NAMES[k] for k in ORDER], fontsize=9, color=INK2)
ax.set_xlim(-.6, .95)
ax.set_xlabel("skill = share of downturns warned of (within 24 months) minus share of warnings that were false alarms;"
              "  | = average of 2,000 time-shifted copies", fontsize=8.4, color=INK2)
ax.legend(loc="lower right", fontsize=8.4, frameon=False, labelcolor=INK)
ax.set_title("B. Which ones beat chance? (q = false-discovery-adjusted p-value across all 21 tests; ✓ = q ≤ 0.05)",
             fontsize=11, weight="bold", color=INK, loc="left", pad=8)

fig.suptitle("History v1: would our warning lights have seen past downturns coming?",
             fontsize=13.5, weight="bold", color=INK, x=.07, ha="left", y=.985)
fig.text(.07, .955, "Source: FRED (BEA, Census, Federal Reserve, Moody's, Nasdaq). Today's revised data, not what was "
         "known at the time. Rules fixed before scoring (src/history.py).", fontsize=8.5, color=INK2)
fig.savefig("results/history_v1.png", dpi=145, facecolor=SURF, bbox_inches="tight")
print("saved results/history_v1.png")
