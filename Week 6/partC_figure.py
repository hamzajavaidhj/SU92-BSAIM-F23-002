"""Week 6, Task C: one figure on where supply is least reliable. Run after partA."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import geolib, vizlib

HERE = Path(__file__).resolve().parent
DATA = next(p for p in (HERE / "data", HERE.parent / "data") if p.exists())
g = pd.read_csv(HERE / "clean/district_grid.csv")
feats = geolib.read_geojson(DATA / "regions.geojson")
vizlib.style_defaults()

g["rate"] = g.outages / g.households * 1000
nat = g.outages.sum() / g.households.sum() * 1000
top = g.nlargest(3, "rate"); by_count = g.nlargest(3, "outages")
rates = dict(zip(g.code, g.rate))

fig, (a, b) = plt.subplots(1, 2, figsize=(13, 7.5), gridspec_kw={"width_ratios": [1, 1]})
edges = geolib.choropleth(a, feats, rates, scheme="natural", k=5, fmt="{:.1f}",
                          legend_title="Interruptions per\n1,000 households", legend_loc="upper center", legend_anchor=(0.5, 0.0))
lat_ts = geolib._collection_lat_ts(feats)
for f in feats:
    row = g[g.code == f["code"]].iloc[0]
    x, y = geolib.equal_area_xy(row.lon, row.lat, lat_ts)
    strong = f["code"] in set(top.code)
    dark = geolib.class_of([rates[f["code"]]], edges)[0] >= 3
    a.text(x, y, f["code"], ha="center", va="center", fontsize=10 if strong else 7.5,
           weight="bold" if strong else "normal", color="white" if dark else "black")

s = g.sort_values("rate")
colors = ["#D55E00" if c in set(top.code) else "#0072B2" for c in s.code]
b.barh(s.code + " " + s.district, s.rate, color=colors)
b.axvline(nat, color="black", ls="--", lw=1)
b.text(nat + 0.5, 0, f"national {nat:.1f}", fontsize=8)
for i, x in enumerate(s.itertuples()):
    b.text(x.rate + 0.5, i, f"{x.rate:.1f}", va="center", fontsize=8, bbox=dict(fc="white", ec="none", pad=0.5))
b.set_xlabel("Interruptions per 1,000 households, 12 months"); b.set_xlim(0, s.rate.max() * 1.12)
b.grid(axis="y", visible=False); b.tick_params(axis="y", labelsize=8)
names = ", ".join(f"{x.district} ({x.code})" for x in top.itertuples())
fig.suptitle(f"Supply is least reliable per household in {names}", x=0.01, ha="left", weight="bold", fontsize=13)
fig.tight_layout()
vizlib.save_fig(fig, HERE / "partC_figure.png",
    note=f"Source: district_grid.csv, regions.geojson (synthetic, CDB601220). 12 months, 24 districts, none suppressed. Denominator: billed households.\n"
         f"Jenks natural breaks, 5 classes: {', '.join(f'{e:.1f}' for e in edges)}. Lambert cylindrical equal-area. Orange bars/bold codes: 3 highest rates.")
print("breaks", [round(e, 2) for e in edges], "national", round(nat, 2))

worst_rate, worst_cnt = list(top.code), list(by_count.code)
fmt = lambda codes: ", ".join(f"{c} {g.set_index('code').district[c]} ({g.set_index('code').rate[c]:.1f})" for c in codes)
both = set(worst_rate) & set(worst_cnt)
losers = [c for c in worst_rate if c not in both]
note = f"""# Task C note

**Reader:** the National Grid Authority board member voting on the reliability budget split.

**Message:** Per household, supply is worst in {fmt(worst_rate)}, against a national pooled rate of {nat:.1f} interruptions per 1,000 households.

**Parameters and reasons**
- Denominator: billed households, because interruptions are experienced by connections, not by people or land.
- Classes: Jenks, 5, because it groups similar rates together. Edges: {', '.join(f'{e:.1f}' for e in edges)}.
- Projection: Lambert cylindrical equal-area, so ink on the map is proportional to land area.
- Scheme: one sequential blue; darker means worse. Bars start at zero and are sorted by rate.
- Window: the register's 12 months. No district suppressed or merged.

**Counterfactual.** A raw-count version would point to {fmt(worst_cnt)}. Count is almost entirely household numbers (r = {g.outages.corr(g.households):+.3f}; for rate r = {g.rate.corr(g.households):+.3f}).
Funding by count would take money away from {fmt(losers)}.
Only {fmt(sorted(both))} is on both lists: it is there because its rate is high as well as its size, not because of size alone.

**Caveats.** This measures frequency, not duration (duration is missing for two districts). The map under-represents populous small districts, so the bar chart carries the comparison.
"""
(HERE / "partC_note.md").write_text(note, encoding="utf-8")
