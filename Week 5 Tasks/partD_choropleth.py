"""D3: normalised choropleth with counts beside it."""
from common import *
d, F, failed = district_data()
pooled = d.cases.sum()/d.population.sum()*1e5
assert failed == 0 and round(pooled, 1) == 52.8
e = g.breaks(d.rate, "natural", 5)
fig, (a, b) = plt.subplots(1, 2, figsize=(15, 9), gridspec_kw=dict(width_ratios=[1.3, 1]))
g.choropleth(a, F, dict(zip(d.code, d.rate)), "natural", 5, fmt="{:.1f}", legend_title="Cases per 100,000 residents\n(natural breaks)", legend_anchor=(1.0, 1.0))
names(a, F, {r.code: f"{r.code}\n{r.rate:.0f}" for r in d.itertuples()}, fs=7)
s = d.sort_values("cases"); cm = plt.get_cmap(g.PALETTE["sequential"])
b.barh(s.code + " " + s.district, s.cases, color=[cm(.18+.78*i/4) for i in g.class_of(s.rate, e)], ec=GREY, lw=.5)
for i, v in enumerate(s.cases): b.text(v+50, i, f"{v:,}", va="center", fontsize=7)
b.set_xlabel("Confirmed cases (count)"); b.spines[["top", "right"]].set_visible(False); b.set_title("Counts (bar shade = rate class)", loc="left")
a.set_title("The highest rates are in the north: Sibbi East, Tarmak, Ushkan", loc="left")
fig.tight_layout()
save(fig, "partD_choropleth.png", SRC + " " + BOUND + f"\nLambert cylindrical equal-area. National pooled rate {pooled:.1f} per 100,000 from {d.cases.sum():,} cases. Join: 24 of 24, 0 failed."
     f"\nSuppressed: nothing (smallest count {d.cases.min()}, smallest population {d.population.min():,}).")
lam = pooled*d.population/1e5; z = (d.cases-lam)/np.sqrt(lam)
print("breaks", np.round(e, 1), "GVF", round(g.gvf(d.rate, e), 3)); print("outside 95% Poisson limits of the national rate:", int((abs(z) > 1.96).sum()), "of 24")
print("top rate", d.nlargest(3, "rate")[["code", "district", "cases", "rate"]].to_string(index=False)); print("top count", d.nlargest(3, "cases")[["code", "district", "cases", "rate"]].to_string(index=False))
