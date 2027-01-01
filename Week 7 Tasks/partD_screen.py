"""Task D: the one screen (5 panels). Run after partA_process.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import dashlib
import geolib
import vizlib
from common import CHANNEL_PLAN, COLOUR, DATA, HERE, MAP_CMAP, MARKER, MODES, SOURCE, load

INK, SOFT, GREY = vizlib.PALETTE["ink"], vizlib.PALETTE["ink_soft"], vizlib.PALETTE["muted"]


def punctuality():
    d = load("ridership_daily.csv")
    d = d[d.valid_punctuality]
    q = d.date.dt.to_period("Q").astype(str)
    return dashlib.rate_decomposition(d[q == "2025Q2"], d[q == "2026Q2"], "mode",
                                      "trips_on_time", "trips_operated")


def fare_bridge(first="2025-04", last="2026-08"):
    """Exact split of the monthly revenue change: volume + mix + fare level."""
    f = load("fare_revenue.csv").groupby(["month", "mode"])[["trips", "revenue_pkr"]].sum()
    a, b = f.loc[first].loc[MODES], f.loc[last].loc[MODES]
    p0, p1 = a.revenue_pkr / a.trips, b.revenue_pkr / b.trips
    s0, s1 = a.trips / a.trips.sum(), b.trips / b.trips.sum()
    volume = (b.trips.sum() - a.trips.sum()) * (s0 * p0).sum()
    mix = b.trips.sum() * ((s1 - s0) * p0).sum()
    fares = (b.trips * (p1 - p0)).sum()
    total = b.revenue_pkr.sum() - a.revenue_pkr.sum()
    assert abs(volume + mix + fares - total) < 1
    return {"More journeys": volume, "Shift to dearer modes": mix,
            "Fare per journey": fares, "Total change": total}, a, b


def panel_verdict(ax, dec):
    names = ["Service within\neach mode", "Change in\nmode mix", "Published\nnetwork figure"]
    vals = [dec["within"], dec["mix"], dec["change"]]
    ax.barh(names, vals, color=[INK, GREY, "white"], edgecolor=INK,
            hatch=None, height=0.62)
    ax.invert_yaxis()
    ax.axvline(0, color=INK, lw=1)
    for i, v in enumerate(vals):
        ax.annotate(f"{v:+.2f} pts", (v, i), xytext=(5 if v > 0 else -5, 0),
                    textcoords="offset points", va="center",
                    ha="left" if v > 0 else "right", fontweight="bold", fontsize=11)
    ax.set_xlim(-2.4, 4.2)
    ax.set_xlabel("change in on-time, percentage points")
    ax.set_title("NO: service got less punctual.\n"
                 f"The {dec['change']:+.2f} rise comes from running more Metro")


def panel_modes(ax, dec):
    g = dec["groups"].loc[MODES]
    for i, m in enumerate(MODES):
        row = g.loc[m]
        ax.plot([row.rate_before, row.rate_after], [i, i], color=COLOUR[m], lw=2)
        ax.plot(row.rate_before, i, MARKER[m], color=COLOUR[m], mfc="white", ms=9)
        ax.plot(row.rate_after, i, MARKER[m], color=COLOUR[m], ms=7)
        ax.text(row.rate_before + 1.2, i,
                f"{row.rate_before:.1f} → {row.rate_after:.1f}%  ({row.delta:+.2f})\n"
                f"share of departures {row.share_before:.1f} → {row.share_after:.1f}%",
                va="center", fontsize=8.5, color=COLOUR[m])
    ax.set_yticks(range(4), MODES)
    ax.set_ylim(3.6, -0.6)
    ax.set_xlim(68, 114)
    ax.set_xticks(range(70, 101, 10))
    ax.set_xlabel("departures on time (%): open = 2025 Q2, filled = 2026 Q2")
    ax.set_title("Is it real? All four modes fell")


def panel_map(ax, d):
    feats = geolib.read_geojson(DATA / "regions.geojson")
    rate = d.set_index("code").boardings_per_1000.to_dict()
    edges = geolib.choropleth(ax, feats, rate, cmap=MAP_CMAP, edgecolor=SOFT,
                              legend_title="boardings per\n1,000 residents",
                              legend_anchor=(0.98, 1.0))
    lat_ts = geolib._collection_lat_ts(feats)
    for f in feats:
        lon, lat = geolib.representative_point(f["ring"])
        x, y = geolib.equal_area_xy([lon], [lat], lat_ts=lat_ts)
        c = f["code"]
        ax.text(x[0], y[0], c, ha="center", va="center", fontsize=7,
                color="white" if rate[c] > edges[3] else INK)
    ax.set_title("Where use per resident is highest")
    return edges


def panel_districts(ax, d):
    top = d.nlargest(6, "boardings_per_1000")
    count_rank = d.boardings_annual.rank(ascending=False).astype(int)
    ax.barh(top.code + " " + top.district, top.boardings_per_1000 / 1000, color=GREY)
    ax.invert_yaxis()
    for i, (idx, row) in enumerate(top.iterrows()):
        ax.text(row.boardings_per_1000 / 1000 + 0.4, i,
                f"{row.boardings_per_1000 / 1000:.1f}k  (rank {count_rank[idx]} by raw count)",
                va="center", fontsize=8.5)
    ax.set_xlim(0, 48)
    ax.set_xlabel("thousand boardings per 1,000 residents, year to Aug 2026")
    ax.set_title("Next corridor: look first at D12 and D21,\nwhich a raw count would miss")


def panel_fares(ax):
    parts, a, b = fare_bridge()
    names, vals = list(parts), [v / 1e6 for v in parts.values()]
    ax.barh(names, vals, color=[GREY, GREY, GREY, INK], height=0.62)
    ax.invert_yaxis()
    ax.axvline(0, color=INK, lw=1)
    for i, v in enumerate(vals):
        ax.text(max(v, 0) + 6, i, f"{v:+,.0f}m", va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(min(vals + [0]) - 20, max(vals) * 1.15)
    growth_j = 100 * (b.trips.sum() / a.trips.sum() - 1)
    growth_r = 100 * (b.revenue_pkr.sum() / a.revenue_pkr.sum() - 1)
    ax.set_title(f"Fare box: revenue {growth_r:+.1f}%, journeys {growth_j:+.1f}%. The gap is the "
                 "move to Metro, not higher fares")
    per = " | ".join(f"{m} {a.revenue_pkr[m] / a.trips[m]:.1f} → {b.revenue_pkr[m] / b.trips[m]:.1f}"
                     for m in MODES)
    ax.set_xlabel("change in monthly fare revenue, million PKR, Apr 2025 → Aug 2026\n"
                  f"PKR per journey: {per}")
    return parts


def main():
    assert dashlib.channel_conflicts(CHANNEL_PLAN)["ok"]
    vizlib.style_defaults()
    districts = load("district_transit.csv")
    dec = punctuality()
    fig = plt.figure(figsize=(16, 14))
    ax = dashlib.dashboard_grid(
        fig, [["verdict", "modes"], ["map", "districts"], ["fares", "fares"]],
        headline="Punctuality is not improving: every mode got worse. The network average rose "
                 "only because the mix moved to Metro",
        standfirst="Punctuality: on-time departures / operated departures, 2025 Q2 vs 2026 Q2.  "
                   "Map and ranking: BOARDINGS per 1,000 residents, year to 31 Aug 2026.  "
                   "Money: JOURNEYS and PKR, Apr 2025 vs Aug 2026.",
        height_ratios=[1, 1.8, 0.65], hspace=0.5, wspace=0.28, top=0.88)
    panel_verdict(ax["verdict"], dec)
    panel_modes(ax["modes"], dec)
    edges = panel_map(ax["map"], districts)
    panel_districts(ax["districts"], districts)
    bridge = panel_fares(ax["fares"])
    vizlib.save_fig(fig, HERE / "partD_screen.png", note=(
        "7 impossible rows excluded from punctuality; 30 re-submissions dropped; 63 unfiled mode-days "
        "not filled; Sep 2026 (partial) not used. Network on-time: "
        f"{dec['rate_before']:.2f}% → {dec['rate_after']:.2f}%.\n"
        f"Map: Jenks breaks {', '.join(f'{e:,.0f}' for e in edges)}; equal-area projection. "
        "Revenue split: volume, then mix, then fare per journey (exact). Do not add district views "
        "built from routes: they count 3.096 times.\n" + SOURCE))
    plt.close(fig)
    print({k: round(v / 1e6, 1) for k, v in bridge.items()})
    d = districts
    five = d.nlargest(5, "population")
    print("r count/pop", round(d.boardings_annual.corr(d.population), 3),
          "r rate/pop", round(d.boardings_per_1000.corr(d.population), 3))
    print("top count", d.nlargest(3, "boardings_annual").code.tolist(),
          "top rate", d.nlargest(3, "boardings_per_1000").code.tolist())
    print("5 most populous", five.code.tolist(),
          f"land {100 * five.area_km2.sum() / d.area_km2.sum():.1f}%",
          f"people {100 * five.population.sum() / d.population.sum():.1f}%")
    print(d.set_index("code").loc[["D17", "D09", "D13", "D12", "D21"],
          ["district", "population", "boardings_annual", "boardings_per_1000"]])


if __name__ == "__main__":
    main()
