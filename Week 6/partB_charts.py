"""Week 6, Task B: trend, composition, relationship. Run after partA_process.py."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import vizlib

HERE = Path(__file__).resolve().parent
d = pd.read_csv(HERE / "clean/grid_daily.csv", parse_dates=["date"])
m = pd.read_csv(HERE / "clean/generation_mix.csv")
g = pd.read_csv(HERE / "clean/district_grid.csv")
vizlib.style_defaults()
BLUE = "#0072B2"

# ---- Chart 1: TREND (daily file) ----------------------------------------
mon = d.groupby(["zone", pd.Grouper(key="date", freq="MS")]).outage_minutes.agg(["mean", "count"])
whole = mon[mon.index.get_level_values("date") < "2026-09-01"]["mean"]
avg = d.groupby("zone").outage_minutes.mean()
fig, axes = plt.subplots(2, 3, figsize=(11, 6), sharex=True, sharey=True)
for ax, z in zip(axes.flat, sorted(avg.index)):
    s = whole.loc[z]
    ax.plot(s.index, s.values, color=BLUE)
    part = mon.loc[(z, pd.Timestamp("2026-09-01"))]
    ax.plot([pd.Timestamp("2026-09-01")], [part["mean"]], "o", mfc="white", color="grey")
    ax.set_title(f"{z}: {avg[z]:.0f} min/day overall", fontsize=10)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[4, 10]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
axes.flat[0].set_ylim(0, mon["mean"].max() * 1.08)
fig.supylabel("Mean interruption minutes per reported zone-day")
fig.suptitle(f"No zone stands out: all six average {avg.min():.0f} to {avg.max():.0f} interruption minutes per reported day", x=0.01, ha="left", weight="bold")
fig.text(0.01, -0.005, "Decision supported: do not split the budget by zone; compare districts instead.", fontsize=9)
fig.tight_layout()
vizlib.save_fig(fig, HERE / "partB_1.png", note="Source: grid_daily.csv (synthetic, CDB601220). Monthly mean of reported days, Apr 2025-Aug 2026; "
                "unreported days excluded, not zeroed. Hollow dot: Sep 2026, 1-11 only (partial). Zone totals are not per household.")
plt.close(fig)

# ---- Chart 2: COMPOSITION (generation file) -----------------------------
order = ["Fossil", "Hydro", "Imported", "Wind", "Solar"]
cols = ["#555555", "#56B4E9", "#DDDDDD", "#009E73", "#E69F00"]
months = ["2025-09", "2026-09"]
m["group"] = m.subsource.where(m.source == "Renewable", m.source)
t = m.pivot_table(index="month", columns="group", values="mwh", aggfunc="sum").loc[months, order] / 1e6
fig, ax = plt.subplots(figsize=(10, 3.8))
left = pd.Series(0.0, index=months)
for name, c in zip(order, cols):
    ax.barh(["Sep 2025", "Sep 2026"], t[name], left=left, color=c, label=name, edgecolor="white")
    for i, mo in enumerate(months):
        share = t.loc[mo, name] / t.loc[mo].sum()
        ax.text(left[mo] + t.loc[mo, name] / 2, i, f"{share:.0%}" if name != "Solar" else f"{share:.1%}",
                ha="center", va="center", fontsize=8, color="white" if name == "Fossil" else "black")
    left += t[name]
for i, mo in enumerate(months):
    ax.text(left[mo] + 0.1, i, f"{left[mo]:.2f} TWh", va="center", fontsize=9)
ax.invert_yaxis(); ax.set_xlim(0, 12.4); ax.set_xlabel("Energy generated in the month (TWh)"); ax.grid(axis="y", visible=False)
ax.legend(ncol=5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
sol = t.Solar.pct_change().iloc[-1]; tot = t.sum(axis=1).pct_change().iloc[-1]
ax.set_title(f"Solar rose {sol:.0%} in a year while total generation fell {abs(tot):.1%}", pad=32)
fig.tight_layout()
fig.text(0.01, -0.005, "Decision supported: how the board may word its solar claim (quote the share AND the falling total).", fontsize=9)
vizlib.save_fig(fig, HERE / "partB_2.png", note="Source: generation_mix.csv (synthetic). Same month compared (Sep vs Sep); published Total rows removed; "
                "Fossil = gas+coal+furnace oil; Hydro = dam+run-of-river.\nApr 2025 to Sep 2026: total -5.0%, solar +82.1% in MWh, 4.1% to 7.9% of mix.")
plt.close(fig)

# ---- Chart 3: RELATIONSHIP (register) -----------------------------------
g["rate"] = g.outages / g.households * 1000
r = g.income_pc_usd.corr(g.rate)
rho = g.income_pc_usd.rank().corr(g.rate.rank())
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.scatter(g.income_pc_usd, g.rate, s=45, color=BLUE)
label = set(g.nlargest(5, "rate").code) | set(g.nsmallest(2, "rate").code)
for x in g[g.code.isin(label)].itertuples():
    ax.annotate(f"{x.code} {x.district}", (x.income_pc_usd, x.rate), xytext=(5, 3), textcoords="offset points", fontsize=8)
ax.set_xlabel("Income per person (USD per year)"); ax.set_ylabel("Interruptions per 1,000 households (12 months)")
ax.set_ylim(0, None)
word = "Lower-income districts tend to have more" if r < -0.3 else ("Higher-income districts tend to have more" if r > 0.3 else "Income does not clearly predict")
ax.set_title(f"{word} interruptions per household (r = {r:+.2f})")
fig.text(0.01, -0.005, "Decision supported: whether the reliability budget should also be treated as an equity measure.", fontsize=9)
vizlib.save_fig(fig, HERE / "partB_3.png", note=f"Source: district_grid.csv (synthetic), n=24, none excluded. Pearson r={r:+.2f}, rank correlation={rho:+.2f}. "
                "Labels: 5 highest and 2 lowest rates. Association, not cause.")
plt.close(fig)
vizlib.cvd_report(cols)
print(avg.round(1), r, rho, sol, tot)
