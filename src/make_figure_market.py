"""Figure for market v1. Run from repo root after market.py."""
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

SURF, INK, INK2, MUT = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984"
BLUE, ORANGE = "#2a78d6", "#eb6834"
A = pd.read_csv("results/market_absorption.csv", index_col=0, parse_dates=True)
T = pd.read_csv("results/market_crwv_dd_trend.csv", index_col=0, parse_dates=True)
S = pd.read_csv("data/smh_us_d.csv", parse_dates=["Date"]).set_index("Date").Close


def style(ax):
    ax.set_facecolor(SURF)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=8.8)
    ax.grid(axis="y", alpha=.18, lw=.6, color=MUT); ax.set_axisbelow(True)


fig = plt.figure(figsize=(13, 9.6), facecolor=SURF)
gs = fig.add_gridspec(2, 2, hspace=.45, wspace=.25, height_ratios=[1, 1])

# A: shift with trips, SMH drawdown context
ax = fig.add_subplot(gs[0, :]); style(ax)
sh = A.ar_shift.dropna()
ax.plot(sh.index, sh, color=BLUE, lw=1.2)
ax.axhline(1, color=ORANGE, lw=1.4, ls="--")
ax.text(sh.index[0], 1.12, "M1 trip line (+1.0)", fontsize=8.4, color=INK2)
starts = sh.index[(sh >= 1).astype(int).diff() == 1]
last_label = None
for d in starts:
    ax.axvline(d, color=MUT, lw=.6, alpha=.6)
    prev = S[S.index <= d].iloc[-1] / S[S.index <= d - pd.Timedelta(days=30)].iloc[-1] - 1
    y = sh.max() * .97 if last_label is None or (d - last_label).days > 150 else sh.max() * .80
    ax.text(d, y, f"chips {prev:+.0%}\nin prior month", fontsize=7.4, color=INK2, ha="center", va="top")
    last_label = d
ax.set_ylabel("standardised shift (σ)", fontsize=9, color=INK2)
ax.set_title("A. How suddenly 12 AI stocks started moving as one (absorption-ratio shift): trips have followed falls in chip stocks",
             fontsize=11, weight="bold", color=INK, loc="left", pad=8)

# B: absorption ratio level
ax = fig.add_subplot(gs[1, 0]); style(ax)
ar = A.absorption_ratio
ax.plot(ar.index, ar, color=BLUE, lw=1.4)
ax.text(ar.index[-1], ar.iloc[-1], f"  {ar.iloc[-1]:.2f}", va="center", fontsize=9, color=INK, weight="bold")
ax.set_ylabel("share of variance, top 2 components", fontsize=9, color=INK2)
ax.set_title("B. The level is mid-range (43rd percentile since 2016)", fontsize=11, weight="bold", color=INK, loc="left", pad=8)

# C: CoreWeave distance to default
ax = fig.add_subplot(gs[1, 1]); style(ax)
ax.plot(T.index, T.dd, color=BLUE, lw=2, marker="o", ms=5, mec=SURF)
ax.axhline(1, color=ORANGE, lw=1.4, ls="--")
ax.text(T.index[0], 1.03, "M2 trip line (1.0)", fontsize=8.4, color=INK2)
ax.text(T.index[-1], T.dd.iloc[-1] - .08, f"{T.dd.iloc[-1]:.2f}", ha="center", va="top", fontsize=9, color=INK, weight="bold")
ax.set_ylim(0.6, max(T.dd.max() * 1.15, 1.9))
ax.set_ylabel("distance to default (σ)", fontsize=9, color=INK2)
ax.set_title("C. CoreWeave's distance to default, month-ends\n     (debt as filed at the time)", fontsize=11, weight="bold",
             color=INK, loc="left", pad=8)

fig.suptitle("Market v1: fragility read from prices", fontsize=13.5, weight="bold", color=INK, x=.07, ha="left", y=.99)
fig.text(.07, .955, "Prices: Yahoo Finance via yfinance. Basket: NVDA, AMD, AVGO, TSM, MU, ASML, AMAT, MSFT, GOOGL, AMZN, META, ORCL; "
         "500-day window, 250-day half-life (Kritzman et al. 2011). Chips = SMH.", fontsize=8.5, color=INK2)
fig.savefig("results/market_v1.png", dpi=145, facecolor=SURF, bbox_inches="tight")
print("saved results/market_v1.png")
