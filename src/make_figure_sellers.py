"""Figure for sellers v1 (margin vs turnover, the accelerator, Nvidia earnings quality).
Run from repo root after dupont.py, accelerator.py and seller_quality.py."""
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

SURF, INK, INK2, MUT = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]
NEUTRAL, BAND = "#c9c8c2", "#e4e3de"
D = pd.read_csv("results/dupont_combined.csv", index_col=0); D.index = pd.PeriodIndex(D.index, freq="Q")
A = pd.read_csv("results/accelerator_panel.csv", index_col=0); A.index = pd.PeriodIndex(A.index, freq="Q")
S = pd.read_csv("results/accelerator_scenarios.csv")
N = pd.read_csv("results/seller_quality_nvda.csv", index_col=0, parse_dates=True)
B = 1e9


def style(ax, grid="y"):
    ax.set_facecolor(SURF)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=8.8)
    ax.grid(axis=grid, alpha=.18, lw=.6, color=MUT); ax.set_axisbelow(True)


def endlabel(ax, x, y, txt, dy=0):
    ax.text(x + pd.Timedelta(days=25), y + dy, txt, va="center", fontsize=8.5, color=INK)


fig = plt.figure(figsize=(13, 11.6), facecolor=SURF)
gs = fig.add_gridspec(2, 2, hspace=.5, wspace=.3)

# ---- A: margin vs turnover, indexed
ax = fig.add_subplot(gs[0, 0]); style(ax)
d = D[D.index >= pd.Period("2019Q1", "Q")].dropna(subset=["turnover"])
x = d.index.to_timestamp(how="end")
base = d.loc[pd.Period("2021Q3", "Q")]
for col, colr, lab in (("margin", SERIES[0], "operating margin"), ("turnover", SERIES[1], "revenue per $ of capital"),
                       ("return_on_capital", INK2, "return on capital")):
    v = d[col] / base[col]
    ax.plot(x, v, color=colr, lw=2 if col != "return_on_capital" else 1.4, ls="-" if col != "return_on_capital" else "--")
    endlabel(ax, x[-1], v.iloc[-1], f"{lab} {v.iloc[-1] - 1:+.0%}")
ax.axhline(1, color=MUT, lw=.8)
ax.axvline(base.name.to_timestamp(how="end"), color=NEUTRAL, lw=1, ls=":")
ax.set_xlim(x[0], x[-1] + pd.Timedelta(days=560))
ax.set_ylabel("index, Q3 2021 = 1", fontsize=9, color=INK2)
ax.set_title("A. Five hyperscalers: the fall in returns is all\n     capital outrunning revenue, not margins",
             fontsize=11, weight="bold", color=INK, loc="left", pad=8)

# ---- B: Nvidia revenue vs five's capex
ax = fig.add_subplot(gs[0, 1]); style(ax)
a = A[A.index >= pd.Period("2022Q1", "Q")]
x = a.index.to_timestamp(how="end")
ax.plot(x, a.capex / B, color=SERIES[1], lw=2, marker="o", ms=4, mec=SURF)
ax.plot(x, a.nvda / B, color=SERIES[0], lw=2, marker="o", ms=4, mec=SURF)
endlabel(ax, x[-1], a.capex.iloc[-1] / B, f"five hyperscalers' capex ${a.capex.iloc[-1]/B:.0f}B")
endlabel(ax, x[-1], a.nvda.iloc[-1] / B, f"Nvidia revenue ${a.nvda.iloc[-1]/B:.0f}B")
st = A.loc[pd.Period("2024Q1", "Q"):, "ratio"]
ax.text(x[1], a.capex.max() / B * .92, f"Nvidia revenue / capex (4 quarters):\n{st.min():.2f}–{st.max():.2f} "
        f"every quarter since Q1 2024", fontsize=8.6, color=INK2, va="top")
ax.set_xlim(x[0], x[-1] + pd.Timedelta(days=520))
ax.set_ylabel("$ billions per quarter", fontsize=9, color=INK2)
ax.set_title("B. Nvidia's revenue moves in lockstep with\n     the five's capex",
             fontsize=11, weight="bold", color=INK, loc="left", pad=8)

# ---- C: guide vs forecasts
ax = fig.add_subplot(gs[1, 0]); style(ax, grid="x")
labels = [s.replace(" (2026-09-25)", "\n(25 Sep 2026)") for s in S.forecast]
y = np.arange(len(S))[::-1]
guide = S.nvda_at_ratio.iloc[0] + S.gap_to_guide.iloc[0]
ax.barh(y, S.nvda_at_ratio / B, .55, color=SERIES[0], edgecolor=SURF, lw=2, zorder=3)
ax.errorbar(S.nvda_at_ratio / B, y, xerr=[(S.nvda_at_ratio - S.nvda_low) / B, (S.nvda_high - S.nvda_at_ratio) / B],
            fmt="none", ecolor=INK2, elinewidth=1, capsize=3, zorder=4)
ax.axvline(guide / B, color=SERIES[1], lw=2, zorder=5)
ax.text(guide / B, len(S) - .35, f"Nvidia's fiscal 2028 guide\n≈ \\${guide/B:.0f}B (+75%)", color=INK, fontsize=8.6,
        ha="right", va="bottom")
for yi, r in zip(y, S.itertuples()):
    ax.text(r.nvda_at_ratio / B - 8, yi, f"\\${r.nvda_at_ratio/B:.0f}B", va="center", ha="right", fontsize=8.6,
            color="white", weight="bold", zorder=6)
ax.set_yticks(y, [f"{l}\ncapex \\${c/B:,.0f}B" for l, c in zip(labels, S.capex_2027)], fontsize=8.2, color=INK2)
ax.set_xlim(0, guide / B * 1.12)
ax.set_ylim(-.6, len(S) + .2)
ax.set_xlabel("Nvidia revenue implied at the observed ratio, $ billions (bars: 0.53; whiskers: 0.49–0.55)",
              fontsize=8.4, color=INK2)
ax.set_title("C. The guide needs more capex than any\n     forecast for the five, or more buyers",
             fontsize=11, weight="bold", color=INK, loc="left", pad=8)

# ---- D: Nvidia earnings quality
ax = fig.add_subplot(gs[1, 1]); style(ax)
n = N[N.index >= "2022-01-01"]
# one axis: both measures are expressed as a share of their own trip line (1 = trips)
iv = n.inventory_days / 150.0
cc = 0.70 / n.cash_conversion_ex_gains
ax.plot(n.index, iv, color=SERIES[0], lw=2, marker="o", ms=4, mec=SURF)
ax.plot(n.index, cc, color=SERIES[1], lw=2, marker="o", ms=4, mec=SURF)
ax.axhline(1, color=INK2, lw=1.2, ls="--")
ax.text(n.index[0], 1.03, "trip line (S1 / S2)", fontsize=8.2, color=INK2)
hi_lo = sorted([(iv.iloc[-1], f"inventory {n.inventory_days.iloc[-1]:.0f} days"),
                (cc.iloc[-1], f"cash conversion {n.cash_conversion_ex_gains.iloc[-1]:.2f}")])
endlabel(ax, n.index[-1], hi_lo[0][0], hi_lo[0][1], dy=-.035)
endlabel(ax, n.index[-1], hi_lo[1][0], hi_lo[1][1], dy=+.035)
ax.annotate("2022 downturn:\n212 days", (pd.Timestamp("2023-01-29"), 211.66 / 150), xytext=(pd.Timestamp("2023-09-01"), 1.32),
            fontsize=8.2, color=INK2, arrowprops=dict(arrowstyle="-", color=MUT, lw=.8))
ax.set_xlim(n.index[0] - pd.Timedelta(days=30), n.index[-1] + pd.Timedelta(days=430))
ax.set_ylabel("share of the trip line (1 = trips)", fontsize=9, color=INK2)
ax.set_title("D. Nvidia: inventory (÷150 days) and cash\n     conversion (0.70 ÷ value), against the trip lines",
             fontsize=11, weight="bold", color=INK, loc="left", pad=8)

fig.suptitle("Sellers v1: why returns are falling, and what it means for the company that sells the chips",
             fontsize=13.5, weight="bold", color=INK, x=.07, ha="left", y=.985)
fig.text(.07, .955, "Source: SEC XBRL company facts and filing text; Nvidia's Oct-2026 quarter from its 8-K; guidance and "
         "capex forecasts as reported (reported/). Panels B–C: Nvidia's fiscal quarters mapped to calendar quarters.",
         fontsize=8.5, color=INK2)
fig.savefig("results/sellers_v1.png", dpi=145, facecolor=SURF, bbox_inches="tight")
print("saved results/sellers_v1.png")
