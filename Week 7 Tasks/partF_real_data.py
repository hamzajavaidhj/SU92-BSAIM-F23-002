"""Task F1: the same pipeline on REAL data - Chicago Transit Authority daily boardings.

Source: CTA, "Ridership - Daily Boarding Totals" (City of Chicago open data, dataset 6iiy-9s97),
copy taken from https://github.com/ageron/data (ridership/), downloaded 2027-01-01.
Run: python partF_real_data.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import vizlib
from common import CLEAN, HERE

BUS, RAIL = "#009E73", "#0072B2"

# 1. audit
raw = pd.read_csv(HERE / "partF_data" / "cta_daily_boardings.csv", thousands=",")
raw["date"] = pd.to_datetime(raw.service_date, format="%m/%d/%Y")
print(raw.dtypes)
dups = raw.duplicated()
print(f"rows {len(raw)} | duplicate rows {dups.sum()} | in order {raw.date.is_monotonic_increasing}")
print(raw.date[dups].dt.strftime("%Y-%m").value_counts().to_string())
print("bus + rail != total:", int((raw.bus + raw.rail_boardings != raw.total_rides).sum()))
print("range:\n", raw[["bus", "rail_boardings", "total_rides"]].agg(["min", "max"]))

# 2. clean
d = raw[~dups].sort_values("date").set_index("date")
assert d.index.is_unique and len(pd.date_range(d.index.min(), d.index.max())) == len(d)
CLEAN.mkdir(exist_ok=True)
d.to_csv(CLEAN / "cta_daily_boardings.csv")
inflate = raw[raw.date.dt.strftime("%Y-%m") == "2011-10"].total_rides.sum() / d.loc["2011-10"].total_rides.sum()

# 3. decisions table
(HERE / "partF_decisions.md").write_text(f"""# Part F1 - real data: CTA daily boardings

Source: Chicago Transit Authority, *Ridership - Daily Boarding Totals* (dataset 6iiy-9s97), copy from
github.com/ageron/data, downloaded 2027-01-01.

**Named defect:** {dups.sum()} dates are filed twice with identical values (all of October 2011 and July 2014).
Summing the raw file makes October 2011 {inflate:.2f}x too high.

| What | How detected | Rule | Rows |
|---|---|---|---|
| Duplicate days | identical full rows | keep the first copy | {dups.sum()} |
| File not in date order | date column not monotonic | parse %m/%d/%Y and sort | all |
| 2021 ends on 30 Nov | last date | compare January-November only | - |
""", encoding="utf-8")

# 4. one screen (January to November, so every year is like for like)
vizlib.style_defaults()
jn = d[d.index.month <= 11]
yearly = jn.groupby(jn.index.year)[["bus", "rail_boardings"]].sum() / 1e6
change = 100 * (yearly.loc[2021] / yearly.loc[2019] - 1)
by_type = jn.groupby([jn.index.year, "day_type"]).total_rides.mean()
types = {"W": "Weekday", "A": "Saturday", "U": "Sunday/holiday"}
kept = [100 * by_type.loc[(2021, k)] / by_type.loc[(2019, k)] for k in types]

fig = plt.figure(figsize=(13, 8))
gs = fig.add_gridspec(2, 2, height_ratios=[1.3, 1], hspace=0.45, wspace=0.3, top=0.86)
ax = fig.add_subplot(gs[0, :])
for col, label, colour, marker in [("bus", "Bus", BUS, "^"), ("rail_boardings", "Rail", RAIL, "o")]:
    ax.plot(yearly.index, yearly[col], marker=marker, color=colour)
    ax.annotate(label, (2021, yearly[col].iloc[-1]), xytext=(8, 0), textcoords="offset points",
                color=colour, fontweight="bold", va="center")
ax.set_ylim(0)
ax.set_xticks(yearly.index[::2])
ax.set_ylabel("boardings, Jan-Nov (million)")
ax.set_title("Both services collapsed in 2020 and had not recovered in 2021")
a = fig.add_subplot(gs[1, 0])
a.bar(["Bus", "Rail"], [-change.bus, -change.rail_boardings], color=[BUS, RAIL])
for i, v in enumerate(change):
    a.text(i, -v + 1, f"{-v:.0f}%", ha="center", fontweight="bold")
a.set_ylim(0, 80)
a.set_ylabel("fall in boardings (%)")
a.set_title("Rail fell further than bus (2021 vs 2019)")
b = fig.add_subplot(gs[1, 1])
b.bar(list(types.values()), kept, color=vizlib.PALETTE["muted"])
for i, v in enumerate(kept):
    b.text(i, v + 1, f"{v:.0f}%", ha="center", fontweight="bold")
b.set_ylim(0, 100)
b.set_ylabel("2021 daily average, % of 2019")
b.set_title("Weekdays recovered least")
fig.suptitle("Chicago transit in 2021 was still far below its pre-pandemic level",
             x=0.01, ha="left", fontsize=15, fontweight="bold")
vizlib.save_fig(fig, HERE / "partF_screen.png", note=(
    "BOARDINGS (not journeys). January-November of each year, 2001-2021. 62 duplicate days removed.\n"
    "Source: Chicago Transit Authority, Daily Boarding Totals, via github.com/ageron/data, "
    "downloaded 2027-01-01."))
print("change 2021 vs 2019:", change.round(1).to_dict(), "| kept by day type:", [round(k) for k in kept])
