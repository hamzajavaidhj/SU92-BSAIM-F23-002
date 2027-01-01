"""Bonus: reported COVID-19 deaths per 100,000 people, Asia (real data).
Data: Our World in Data, owid-covid-latest.csv (github.com/owid/covid-19-data), downloaded 2027-01-01.
Boundaries: Natural Earth 1:110m admin-0 countries (github.com/nvkelso/natural-earth-vector, master), downloaded 2027-01-01."""
import json
from matplotlib.patches import Patch, Polygon
from common import *
d = pd.read_csv(DATA/"owid_latest.csv").set_index("iso_code")
gj = json.load(open(DATA/"ne_110m_countries.geojson"))
have, none, missing = [], [], []
for f in gj["features"]:
    p = f["properties"]
    if p["CONTINENT"] != "Asia": continue
    code = {"PSX": "PSE"}.get(p["ADM0_A3"], p["ADM0_A3"])
    ok = code in d.index and d.total_deaths.get(code, 0) > 0      # missing or zero = treated as not reported
    geom = f["geometry"]; polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys: (have if ok else none).append(dict(code=code, ring=[tuple(q) for q in poly[0]]))
    if not ok: missing.append(p["NAME"])
rate = {f["code"]: d.total_deaths[f["code"]]/d.population[f["code"]]*1e5 for f in have}
codes = sorted(rate); vals = np.array([rate[c] for c in codes]); e = g.breaks(vals, "natural", 5)
cm = plt.get_cmap("Blues"); shade = [cm(.18+.78*i/4) for i in range(5)]
lat_ts = g._collection_lat_ts(have+none)
fig, ax = plt.subplots(figsize=(13, 8))
for feats, is_data in ((have, True), (none, False)):
    for f in feats:
        x, y = g.equal_area_xy(*np.array(f["ring"]).T, lat_ts=lat_ts)
        ax.add_patch(Polygon(np.c_[x, y], fc=shade[int(g.class_of([rate[f["code"]]], e)[0])] if is_data else "white", ec=GREY, lw=.5, hatch=None if is_data else "///"))
ax.autoscale_view(); ax.set_aspect("equal"); ax.axis("off")
ax.legend(handles=[Patch(fc=shade[i], label=f"{e[i]:.1f} - {e[i+1]:.1f}") for i in range(5)] + [Patch(fc="white", ec=GREY, hatch="///", label="no data / zero reported")], title="Reported COVID-19 deaths\nper 100,000 residents", loc="lower left", frameon=False)
top_r = sorted(rate, key=rate.get, reverse=True)[:3]; top_c = sorted(rate, key=lambda c: d.total_deaths[c], reverse=True)[:3]
ax.set_title(f"Per resident, reported deaths are highest in {', '.join(d.location[c] for c in top_r)}", loc="left")
save(fig, "partF_map.png", "Data: Our World in Data (cumulative, latest row, mostly Aug 2024). Boundaries: Natural Earth 1:110m admin-0. Both downloaded 2027-01-01.\nEqual-area projection; natural breaks, 5 classes. Countries too small for 1:110m (e.g. Singapore, Bahrain, Maldives) are not drawn. Reporting completeness differs by country.")
print("mapped", len(codes), "| no data:", missing); print("top rate", [(d.location[c], round(rate[c], 1)) for c in top_r]); print("top count", [(d.location[c], int(d.total_deaths[c])) for c in top_c]); print("breaks", np.round(e, 1))
