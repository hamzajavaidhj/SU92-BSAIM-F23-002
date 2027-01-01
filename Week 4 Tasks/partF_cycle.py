"""Part F: is Construction's seasonal swing growing, or just the level?
Source: US BLS unemployed persons by industry (not seasonally adjusted), 2000-2010, via
https://raw.githubusercontent.com/vega/vega-datasets/main/data/unemployment-across-industries.json
Downloaded 2027-01-01."""
import json
from statsmodels.tsa.seasonal import seasonal_decompose
from common import *
from tslib import cycle_plot, banked_figsize
style_defaults()
raw = pd.DataFrame(json.load(open(DATA/"unemployment_industries.json")))
raw["m"] = pd.to_datetime(dict(year=raw.year, month=raw.month, day=1))
print("categories:", raw.series.nunique())
s = raw[raw.series == "Construction"].set_index("m")["count"].sort_index().astype(float)
print(audit_index(s, "MS"))
assert s.index.is_unique and len(s) == len(pd.date_range(s.index[0], s.index[-1], freq="MS"))
add = seasonal_decompose(s, model="additive", period=12); mul = seasonal_decompose(s, model="multiplicative", period=12)
y = s.groupby(s.index.year).agg(["mean","max","min","count"]); y = y[y["count"] == 12]
swing = y["max"]-y["min"]; rel = swing/y["mean"]
r_abs, r_rel = np.corrcoef(y["mean"], swing)[0,1], np.corrcoef(y["mean"], rel)[0,1]
print(pd.DataFrame({"level": y["mean"].round(), "swing_thousand": swing, "swing_over_level": rel.round(2)}))
print(f"r(level, swing)={r_abs:.2f}  r(level, relative swing)={r_rel:.2f}")
ra, rm = add.resid.dropna(), (mul.resid.dropna()-1)
for n, x, lv in [("additive", ra, add.trend), ("multiplicative", rm, mul.trend)]:
    lv = lv.reindex(x.index); hi = lv > lv.median()
    print(f"{n}: residual sd high-level / low-level = {x[hi].std()/x[~hi].std():.2f}")
w, ht = banked_figsize(s.to_numpy(), width=12)
fig = plt.figure(figsize=(12, ht+7)); gs = fig.add_gridspec(3, 2, height_ratios=[ht, 3.5, 3])
a = fig.add_subplot(gs[0,:]); a.plot(s.index, s, color=PALETTE["series"][0]); a.set_ylim(0); a.set_ylabel("Unemployed (thousands, monthly level)")
a.set_title(f"Construction unemployment (banked to 45 degrees: {w:g} x {ht:.2f} in)", loc="left")
b = fig.add_subplot(gs[1,:]); cycle_plot(b, s); b.legend(ncol=6, fontsize=7, frameon=False); b.set_ylabel("Unemployed (thousands)"); b.set_title("Every year is high in winter and low in late summer (darker = later)", loc="left")
for k,(ttl, x, unit) in enumerate([("Additive residuals", add.resid, "thousands"), ("Multiplicative residuals", mul.resid, "ratio")]):
    ax = fig.add_subplot(gs[2,k]); ax.plot(x.index, x, color=PALETTE["series"][k]); ax.axhline(0 if k==0 else 1, color=PALETTE["muted"]); ax.set_title(ttl, loc="left"); ax.set_ylabel(unit)
for ax in fig.axes: ax.spines[["top","right"]].set_visible(False)
fig.text(.01,0,"Source: US Bureau of Labor Statistics via vega-datasets, downloaded 2027-01-01.", fontsize=8)
fig.tight_layout(); fig.savefig(HERE/"partF_cycle.png", dpi=300, bbox_inches="tight")
