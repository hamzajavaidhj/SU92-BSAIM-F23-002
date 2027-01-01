"""Task B: four charts, four question types. Run after partA_process.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import geolib
import vizlib
from common import (COLOUR, DATA, HERE, LAST_COMPLETE, MAP_CMAP, MARKER, MODES,
                    SOURCE, load)

INK, SOFT = vizlib.PALETTE["ink"], vizlib.PALETTE["ink_soft"]


def monthly_on_time(daily):
    """Monthly punctuality per mode and network: SUM counts, then divide."""
    ok = daily[daily.valid_punctuality].assign(month=lambda t: t.date.dt.to_period("M"))
    g = ok.groupby(["month", "mode"])[["trips_on_time", "trips_operated"]].sum()
    t = (100 * g.trips_on_time / g.trips_operated).unstack()[MODES]
    n = g.groupby("month").sum()
    t["Network"] = 100 * n.trips_on_time / n.trips_operated
    t.index = t.index.to_timestamp()
    return t


def draw_trend(ax, table, modes=MODES):
    """Lines with direct labels. The partial month is hollow and shaded."""
    full = table[table.index <= LAST_COMPLETE + "-01"]
    part = table[table.index >= LAST_COMPLETE + "-01"]
    for name in [*modes, "Network"]:
        colour = COLOUR.get(name, INK)
        marker = MARKER.get(name, "X")
        style = "--" if name == "Network" else "-"
        ax.plot(full.index, full[name], style, color=colour, marker=marker, ms=4, label=name)
        if len(part) > 1:
            ax.plot(part.index, part[name], ":", color=colour, lw=1.2)
            ax.plot(part.index[-1:], part[name].iloc[-1:], marker, color=colour, mfc="white")
        ax.annotate(name, (table.index[-1], table[name].iloc[-1]), xytext=(8, 0),
                    textcoords="offset points", va="center", fontsize=8.5,
                    color=colour, fontweight="bold")
    ax.axvspan(pd.Timestamp("2026-08-16"), pd.Timestamp("2026-09-15"), color="#000", alpha=0.06)
    ax.axvspan(pd.Timestamp("2026-02-09"), pd.Timestamp("2026-02-22"), color=COLOUR["Metro"],
               alpha=0.08)
    ax.set_ylabel("departures on time (%)")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))


def chart1_trend(daily):
    t = monthly_on_time(daily)
    fig, ax = plt.subplots(figsize=(10, 5.6))
    draw_trend(ax, t)
    ax.set_ylim(65, 100)
    ax.set_title("Each mode slipped year on year, yet the network figure rose")
    ax.text(pd.Timestamp("2026-02-15"), 66.2, "Metro filed\nnothing 9-22 Feb",
            ha="center", fontsize=7.5, color=SOFT)
    ax.text(t.index[-1], 66.2, "Sep 2026\npartial", ha="center", fontsize=7.5, color=SOFT)
    vizlib.save_fig(fig, HERE / "partB_1.png", note=(
        "Decision supported: whether the Authority may claim punctuality is improving (it may not, "
        "without the mode split).\nMonthly sum(on time) / sum(operated departures), Apr 2025 - Sep 2026. "
        "y-axis starts at 65% (lines, not bars). 7 impossible rows excluded; 30 re-submissions dropped;\n"
        "63 unfiled mode-days not filled. Sep 2026 is provisional. " + SOURCE))
    plt.close(fig)


def chart2_composition(fares):
    trips = fares.groupby(["month", "mode"]).trips.sum().unstack()[MODES]
    total = trips.sum(axis=1)
    share = trips.div(total, axis=0) * 100
    x = np.arange(len(trips))
    partial = trips.index > LAST_COMPLETE
    fig, (a, b) = plt.subplots(2, 1, figsize=(10, 7), sharex=True,
                               gridspec_kw={"height_ratios": [1, 2.4]})
    bars = a.bar(x, total / 1e6, color=vizlib.PALETTE["muted"])
    for bar, p in zip(bars, partial):
        if p:
            bar.set_alpha(0.4), bar.set_hatch("///")
    a.set_title("Metro went from 28% to 49% of journeys while Bus fell from 43% to 24%")
    a.set_ylabel("journeys (million)")
    for i in (0, len(x) - 2):
        a.annotate(f"{total.iloc[i] / 1e6:.1f}m", (i, total.iloc[i] / 1e6), ha="center",
                   va="bottom", fontsize=8)
    bottom = np.zeros(len(x))
    hatch = dict(zip(MODES, ["", "..", "//", "xx"]))
    for m in MODES:
        bars = b.bar(x, share[m], bottom=bottom, color=COLOUR[m], edgecolor="white",
                     hatch=hatch[m], linewidth=0.6)
        for bar, p in zip(bars, partial):
            if p:
                bar.set_alpha(0.4)
        mid = bottom[-1] + share[m].iloc[-1] / 2
        b.annotate(f"{m} {share[m].iloc[-2]:.1f}%", (x[-1] + 0.6, mid), va="center",
                   color=COLOUR[m], fontsize=9, fontweight="bold")
        bottom += share[m].to_numpy()
    b.set_ylim(0, 100)
    b.set_ylabel("share of journeys (%)")
    b.set_xticks(x[::2], [pd.Timestamp(m + "-01").strftime("%b\n%y") for m in trips.index[::2]])
    vizlib.save_fig(fig, HERE / "partB_2.png", note=(
        "Decision supported: where capacity is needed, by where passengers actually travel.\n"
        "JOURNEYS (not boardings), monthly, Apr 2025 - Sep 2026; labels show Aug 2026, the last complete "
        "month; faded Sep 2026 is partial. 'All tickets' total rows removed.\nJourneys are drawn rather than "
        "revenue because the question is use; Metro's share of revenue is higher (58.8%). " + SOURCE))
    plt.close(fig)


def chart3_map(districts):
    feats = geolib.read_geojson(DATA / "regions.geojson")
    d = districts.set_index("code")
    rate = d.boardings_per_1000.to_dict()
    fig, ax = plt.subplots(figsize=(8.5, 8.5))
    edges = geolib.choropleth(ax, feats, rate, scheme="natural", k=5, cmap=MAP_CMAP,
                              edgecolor=SOFT, legend_title="boardings per\n1,000 residents")
    print("Jenks class breaks:", [round(e) for e in edges])
    lat_ts = geolib._collection_lat_ts(feats)
    top = d.boardings_per_1000.nlargest(3).index
    for f in feats:
        lon, lat = geolib.representative_point(f["ring"])
        px, py = geolib.equal_area_xy([lon], [lat], lat_ts=lat_ts)
        c = f["code"]
        label = f"{c}\n{rate[c] / 1000:.1f}k" if c in top else c
        ax.text(px[0], py[0], label, ha="center", va="center", fontsize=7.5,
                fontweight="bold" if c in top else "normal",
                color="white" if rate[c] > edges[3] else INK)
    ax.set_title("D12, D21 and D09 board the most per resident")
    vizlib.save_fig(fig, HERE / "partB_3.png", note=(
        "Decision supported: which districts show the heaviest use per resident (corridor siting).\n"
        "Boardings in the 12 months to 31 Aug 2026 per 1,000 residents (register population).\n"
        f"Natural (Jenks) breaks, k=5: {', '.join(f'{e:,.0f}' for e in edges)}. Equal-area projection.\n"
        "Extra D00 row excluded; 3 rows filed in thousands repaired. " + SOURCE))
    plt.close(fig)


def chart4_relationship(routes):
    r = routes.dropna(subset=["punctuality_pct"])
    fig, ax = plt.subplots(figsize=(9, 6))
    rs = {}
    for m in MODES:
        g = r[r["mode"] == m]
        rs[m] = g.crowding_index.corr(g.punctuality_pct)
        ax.scatter(g.crowding_index, g.punctuality_pct, s=55, color=COLOUR[m], marker=MARKER[m],
                   edgecolor="white", label=f"{m} (n={len(g)}, r={rs[m]:+.2f})")
        ax.annotate(m, (g.crowding_index.mean(), g.punctuality_pct.max()), xytext=(0, 9),
                    textcoords="offset points", ha="center", color=COLOUR[m], fontweight="bold")
    ax.axvline(1.0, color=SOFT, ls="--", lw=1)
    ax.text(1.01, 61.5, "at capacity", fontsize=8, color=SOFT)
    ax.set_xlabel("crowding index (peak passengers / capacity)")
    ax.set_ylabel("departures on time (%)")
    ax.set_ylim(60, 103)
    ax.legend(loc="lower right")
    ax.set_title("Pooled, crowding seems to go with punctuality; within Metro, BRT\n"
                 "and Ferry the direction is the opposite")
    pooled = r.crowding_index.corr(r.punctuality_pct)
    vizlib.save_fig(fig, HERE / "partB_4.png", note=(
        f"Decision supported: do not argue that crowding is harmless from the pooled r={pooled:+.2f}.\n"
        f"One point per route, {len(r)} of {len(routes)} (3 routes with punctuality code 999 excluded). "
        "Samples are small (3-21 per mode), so treat r as descriptive.\n" + SOURCE))
    plt.close(fig)
    print("within-mode r:", {k: round(v, 2) for k, v in rs.items()}, "pooled:", round(pooled, 2))


if __name__ == "__main__":
    vizlib.style_defaults()
    chart1_trend(load("ridership_daily.csv"))
    chart2_composition(load("fare_revenue.csv"))
    chart3_map(load("district_transit.csv"))
    chart4_relationship(load("routes.csv"))
    print("wrote partB_1.png .. partB_4.png")
