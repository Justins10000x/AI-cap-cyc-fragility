"""Figure for contagion v1. Run from repo root after contagion.py."""
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

SURF, INK, INK2, MUT = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984"
BLUE, ORANGE = "#2a78d6", "#eb6834"
S = pd.read_csv("results/contagion_scenarios.csv")
X = pd.read_csv("results/contagion_exposure.csv").set_index("company")


def style(ax):
    ax.set_facecolor(SURF)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis="x", alpha=.18, lw=.6, color=MUT); ax.set_axisbelow(True)


fig, axes = plt.subplots(1, 2, figsize=(13, 5.4), facecolor=SURF, gridspec_kw=dict(wspace=.45))
order = ["Amazon", "Microsoft", "CoreWeave", "Oracle"]

ax = axes[0]; style(ax)
v = X.loc[order, "times_revenue"]
ax.barh(range(4), v, .55, color=[BLUE, BLUE, BLUE, ORANGE], edgecolor=SURF, lw=2, zorder=3)
for i, c in enumerate(order):
    ax.text(v[c] + .08, i, f"{v[c]:.1f}x" if v[c] >= .1 else f"{v[c]:.2f}x", va="center", fontsize=9, color=INK)
    ax.text(v[c] + .55, i, f"(\\${X.loc[c, 'openai_bn']:.0f}B)", va="center", fontsize=9, color=INK2)
ax.set_yticks(range(4), order, fontsize=9.5, color=INK2)
ax.set_xlim(0, v.max() * 1.45)
ax.set_xlabel("OpenAI-related backlog or commitments ÷ last 4 quarters' revenue", fontsize=9, color=INK2)
ax.set_title("A. How much each cloud's future rests on OpenAI", fontsize=11, weight="bold", color=INK, loc="left", pad=8)

ax = axes[1]; style(ax)
phi = sorted(S.phi.unique())[1]
A = S[S.phi == phi]
c = A[A.central].set_index("company")
g = A.groupby("company").hit_pct_op_income_per_year
cos = ["Amazon", "Microsoft", "Oracle"]
y = np.arange(len(cos))
ax.barh(y, c.loc[cos, "hit_pct_op_income_per_year"], .55, color=[BLUE, BLUE, ORANGE], edgecolor=SURF, lw=2, zorder=3)
lo, hi = g.min().loc[cos], g.max().loc[cos]
ax.errorbar(c.loc[cos, "hit_pct_op_income_per_year"], y, xerr=[c.loc[cos, "hit_pct_op_income_per_year"] - lo,
            hi - c.loc[cos, "hit_pct_op_income_per_year"]], fmt="none", ecolor=INK2, capsize=3, lw=1, zorder=4)
for i, co in enumerate(cos):
    ax.text(hi[co] + .01, i, f"{c.loc[co, 'hit_pct_op_income_per_year']:.0%}", va="center", fontsize=9.5, color=INK, weight="bold")
ax.set_yticks(y, cos, fontsize=9.5, color=INK2)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.set_xlim(0, hi.max() * 1.3)
ax.set_xlabel("yearly profit hit, % of current operating income (whiskers: range of assumptions)", fontsize=9, color=INK2)
cw = c.loc["CoreWeave"]
nv = c.nvda_revenue_lost.iloc[0]
ax.text(0, -.32, f"CoreWeave (no operating profit): distance to default {cw.dd_before:.2f} → {cw.dd_after:.2f}.   "
        f"Second round: Nvidia revenue −\\${nv:.0f}B.", transform=ax.transAxes, fontsize=8.6, color=INK2)
ax.set_title(f"B. If OpenAI pays {phi:.0%} less for two years\n     (= raising half of what its plan needs)",
             fontsize=11, weight="bold", color=INK, loc="left", pad=8)

fig.suptitle("Contagion v1: how a shortfall at OpenAI would spread", fontsize=13.5, weight="bold", color=INK,
             x=.07, ha="left", y=1.04)
fig.text(.07, .965, "Exposures are reported estimates (Oracle: S&P 'about half'; Microsoft: lower bound from its CFO; "
         "CoreWeave: 2025 contracts); profits and debt are filed. Scenario arithmetic, not a forecast.",
         fontsize=8.5, color=INK2)
fig.savefig("results/contagion_v1.png", dpi=145, facecolor=SURF, bbox_inches="tight")
print("saved results/contagion_v1.png")
