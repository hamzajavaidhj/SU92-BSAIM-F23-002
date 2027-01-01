"""Part A: nine published charts (left) and nine redesigns (right)."""
import itertools, json
from common import *
N = {}
def pair(polar_left=False, w=14, h=5):
    fig = plt.figure(figsize=(w, h))
    return fig, fig.add_subplot(121, projection="polar" if polar_left else None), fig.add_subplot(122)
def t(ax, s): ax.set_title(s, fontsize=10, loc="left")
def done(fig, i, note=SRC): fig.tight_layout(w_pad=6); save(fig, f"case{i:02d}.png", note)

# 1 radius instead of area
h = read("health_indicators"); p = h.pop_m
assert len(h) == 60
fig, a, b = pair()
a.scatter(h.gdp_pc, h.healthcare_access, s=p**2, alpha=.4, color=GREY)
s = 2356 * p / p.max()
b.scatter(h.gdp_pc, h.healthcare_access, s=s, alpha=.55, color=BLUE, ec="white")
for ax in (a, b): ax.set_xscale("log"); ax.set_xlabel("GDP per capita (USD, log)"); ax.set_ylabel("Healthcare access (0-100)")
hs = [b.scatter([], [], s=2356*v/p.max(), color=BLUE, alpha=.55, label=f"{v:g} M") for v in (2, 50, 350)]
b.legend(handles=hs, title="Population", labelspacing=2.2, borderpad=1.2, loc="center left", bbox_to_anchor=(1, .5), frameon=False)
t(a, "Published: s = pop**2"); t(b, "Area proportional to population; all 60 countries visible")
N[1] = dict(ratio=round(p.max()/p.min()), drawn=round((p.max()/p.min())**2), under2=int((p < 2).sum()), under1pt=int((p**2 < 1).sum()), r=round(float(h.pop_m.corr(h.healthcare_access)), 2)); done(fig, 1)

# 2 raw counts
d, F, failed = district_data(); assert failed == 0 and d.cases.sum() == 30564 and d.population.sum() == 57857000
top_c = d.nlargest(3, "cases").code.tolist(); top_r = d.nlargest(3, "rate").code.tolist(); assert top_c == ["D17", "D13", "D09"]
code = {c: c for c in d.code}
fig, a, b = pair(h=5.5)
g.choropleth(a, F, dict(zip(d.code, d.cases)), legend_title="Cases (count)"); names(a, F, code)
g.choropleth(b, F, dict(zip(d.code, d.rate)), fmt="{:.1f}", legend_title="Cases per 100,000 residents\n(natural breaks)"); names(b, F, code)
t(a, "Published: top three by count " + ", ".join(top_c)); t(b, "Per resident the top three are " + ", ".join(top_r))
N[2] = dict(top_count=top_c, top_rate=top_r, r=round(float(d.cases.corr(d.population)), 3)); done(fig, 2, SRC + " " + BOUND + " Equal-area projection.")

# 3 min-max flattened by one country
mm = g.scale_frame(h, COLS, "minmax"); assert (mm.gdp_pc < .10).sum() == 58
fig, a, b = pair()
g.pcp(a, h, COLS, "minmax"); g.pcp(b, h, COLS, "rank")
t(a, "Published: min-max scaled, GDP looks flat"); t(b, "Percentile-rank scaled: GDP differences appear")
v = h.gdp_pc.sort_values(ascending=False)
N[3] = dict(below=58, median=round(float(mm.gdp_pc.median()), 3), spread=round(v.iloc[0]/v.iloc[-1]), top_ratio=round(v.iloc[0]/v.iloc[1], 1), q1=int(h.gdp_pc.quantile(.25)), q3=int(h.gdp_pc.quantile(.75))); done(fig, 3)

# 4 axis order
chain = corr_chain(h, COLS); assert chain == ["healthcare_access", "cases_per_100k", "urban_pct", "median_age", "gdp_pc"], chain
fig, a, b = pair()
g.pcp(a, h, COLS, "minmax"); g.pcp(b, h, chain, "minmax", highlight=h.healthcare_access < h.healthcare_access.quantile(.25))
rr = h.healthcare_access.corr(h.cases_per_100k)
t(a, "Published: file order"); t(b, f"Adjacent axes show the X crossing (r = {rr:.3f}); orange = lowest-access quarter")
N[4] = dict(chain=chain, r=round(float(rr), 3)); done(fig, 4, SRC + " Both panels min-max scaled; right order is greedy by |r|.")

# 5 quantiles over noise
f = read("case05_flat_rates").set_index("code").loc[[x["code"] for x in F]]; rate = f.cases/f.population*1e5
pooled = f.cases.sum()/f.population.sum()*1e5; lam = pooled*f.population/1e5; z = (f.cases-lam)/np.sqrt(lam)
fig, a, b = pair()
g.choropleth(a, F, rate.to_dict(), "quantile", 5, fmt="{:.2f}", legend_title="Cases per 100,000\n(quantiles)")
fl = g.funnel_limits(np.linspace(f.population.min(), f.population.max(), 200), pooled)
b.fill_between(fl.population/1e6, fl.lo, fl.hi, color=g.PALETTE["grid"]); b.scatter(f.population/1e6, rate, color=BLUE); b.axhline(pooled, color=GREY)
b.set_xlabel("Population (millions)"); b.set_ylabel("Cases per 100,000"); t(a, "Published: 'five-level gradient'"); t(b, f"All 24 inside the 95% Poisson band (largest |z| = {z.abs().max():.2f})")
N[5] = dict(lo=round(rate.min(), 2), hi=round(rate.max(), 2), spread=round((rate.max()-rate.min())/rate.mean()*100, 1), z=round(float(z.abs().max()), 2)); done(fig, 5)

# 6 small numbers
s = read("smallarea_cases"); s["rate"] = s.cases/s.population*1e5; P = s.cases.sum()/s.population.sum()*1e5
u = s[s.unit == "U32"].iloc[0]; assert u.cases == 9 and u.population == 22000
fig, a, b = pair()
top = s.nlargest(12, "rate").iloc[::-1]; a.barh(top.unit, top.rate, color=[ORANGE if x == "U32" else GREY for x in top.unit]); a.axvline(P, color="black", ls=":"); a.set_xlabel("Cases per 100,000")
fl = g.funnel_limits(np.linspace(s.population.min(), s.population.max(), 400), P)
b.fill_between(fl.population, fl.lo, fl.hi, color=g.PALETTE["grid"]); b.scatter(s.population, s.rate, color=np.where(s.unit == "U32", ORANGE, BLUE)); b.axhline(P, color=GREY)
b.annotate("U32: 9 cases, 22,000 people", (u.population, u.rate), xytext=(15, -4), textcoords="offset points", fontsize=8); b.set_xlabel("Population"); b.set_ylabel("Cases per 100,000")
t(a, "Published: ranked rates (12 highest)"); t(b, "Funnel: noise is wide where populations are small")
from scipy.stats import poisson
N[6] = dict(pooled=round(P, 2), u=round(float(u.rate), 1), times=round(float(u.rate/P), 1), expected=round(float(P*u.population/1e5), 1), p=float(poisson.sf(8, P*u.population/1e5))); done(fig, 6)

# 7 modifiable areal unit problem
r24 = d.income_pc_usd.corr(d.rate); assert round(r24, 3) == -0.308
def agg(x, key):
    y = x.assign(inc=x.income_pc_usd*x.population).groupby(key)[["cases", "population", "inc"]].sum()
    return y.inc/y.population, y.cases/y.population*1e5
inc6, rate6 = agg(d, "zone")
# alternative 24 units: areal interpolation on a sample grid (assumes uniform density inside a district)
A = shapes("districts_alt"); xs, ys = np.meshgrid(np.arange(66.025, 74, .05), np.arange(24.025, 36, .05)); pts = np.c_[xs.ravel(), ys.ravel()]
from matplotlib.path import Path as MP
def label(feats):
    lab = np.full(len(pts), "", dtype=object)
    for f_ in feats: lab[MP(f_["ring"]).contains_points(pts)] = f_["code"]
    return lab
G = pd.DataFrame({"code": label(F), "alt": label(A), "w": np.cos(np.radians(pts[:, 1]))}); G = G[(G.code != "") & (G.alt != "")]
share = G.groupby(["code", "alt"]).w.sum(); share = share/share.groupby("code").transform("sum")
x = share.rename("share").reset_index().merge(d, on="code")
for c in ("cases", "population"): x[c] = x[c]*x.share
inca, ratea = agg(x, "alt")
ra, r6 = inca.corr(ratea), inc6.corr(rate6)
fig, axs = plt.subplots(1, 4, figsize=(16, 4))
for ax, (xx, yy, ttl) in zip(axs, [(d.income_pc_usd, d.rate, f"Published: 24 districts, r = {r24:.2f}"), (inc6, rate6, f"6 zones: r = {r6:.2f}"), (inca, ratea, f"24 alternative units: r = {ra:.2f} (estimated)")]):
    ax.scatter(xx, yy, color=BLUE); t(ax, ttl); ax.set_xlabel("Income per head (USD)"); ax.set_ylabel("Cases per 100,000")
axs[3].barh(["6 zones", "24 alternative", "24 districts"], [r6, ra, r24], color=[GREY, GREY, BLUE]); axs[3].set_xlim(-1, 0); t(axs[3], "Redesign: report r for every zoning")
fig.tight_layout(); save(fig, "case07.png", SRC + " " + BOUND)
N[7] = dict(r24=round(float(r24), 3), r6=round(float(r6), 3), ralt=round(float(ra), 3))

# 8 area is not people
e = g.breaks(d.rate, "natural", 5); k = g.class_of(d.rate, e); topm = k >= 3
big = d.nlargest(5, "population")
A_sh, P_sh = big.area_km2.sum()/d.area_km2.sum(), big.population.sum()/d.population.sum(); assert round(A_sh*100, 1) == 12.6 and round(P_sh*100, 1) == 59.9
fig, a, b = pair(h=5.5)
g.choropleth(a, F, dict(zip(d.code, d.rate)), fmt="{:.1f}", legend_title="Cases per 100,000")
shade = [plt.get_cmap(g.PALETTE["sequential"])(.18+.78*i/4) for i in k]
g.outlines(b, F, color=GREY); lat_ts = g._collection_lat_ts(F); pt = [g.representative_point(f_["ring"]) for f_ in F]
px, py = g.equal_area_xy([q[0] for q in pt], [q[1] for q in pt], lat_ts=lat_ts)
b.scatter(px, py, s=900*d.population/d.population.max(), c=shade, ec="black", lw=.6, zorder=5)
g.size_legend(b, d.population.to_numpy()/1e6, max_pt=900, title="Residents (M)", fmt="{:.1f}")
t(a, "Published: 'look how much is dark'"); t(b, "Circle area = people, shade = rate class (same classes as left)")
N[8] = dict(area_top=round(float(d.area_km2[topm].sum()/d.area_km2.sum()*100), 1), pop_top=round(float(d.population[topm].sum()/d.population.sum()*100), 1), case_top=round(float(d.cases[topm].sum()/d.cases.sum()*100), 1), n_top=int(topm.sum()), r_dens=round(float((d.population/d.area_km2).corr(d.rate)), 3)); done(fig, 8, SRC + " " + BOUND + " Equal-area projection.")

# 9 radar area depends on order
rp = read("region_profiles")
area = lambda v: .5*np.sin(np.pi/3)*sum(v[i]*v[(i+1) % 6] for i in range(6))
orders = [(0,)+q for q in itertools.permutations(range(1, 6)) if q[0] < q[-1]]
wins = sum(area(rp.region_a.values[list(o)]) > area(rp.region_b.values[list(o)]) for o in orders)
assert round(area(rp.region_a.values)) == 9933 and round(area(rp.region_b.values)) == 9433
fig, a, b = pair(polar_left=True)
ang = np.linspace(0, 2*np.pi, 7)
for col, c in (("region_a", BLUE), ("region_b", ORANGE)):
    v = np.r_[rp[col], rp[col].iloc[0]]; a.plot(ang, v, color=c, label=col); a.fill(ang, v, color=c, alpha=.25)
a.set_xticks(ang[:-1], rp.indicator); a.legend(loc="lower left", bbox_to_anchor=(-.35, -.05)); t(a, "Published: radar")
q = rp.assign(gap=rp.region_a-rp.region_b).sort_values("gap"); y = np.arange(6)
b.hlines(y, q.region_a, q.region_b, color=GREY); b.scatter(q.region_a, y, color=BLUE, label="Region A"); b.scatter(q.region_b, y, color=ORANGE, marker="s", label="Region B")
b.set_yticks(y, q.indicator); b.set_xlim(0, 100); b.set_xlabel("Rating (0-100)"); b.legend(); t(b, f"Means {rp.region_a.mean():.1f} vs {rp.region_b.mean():.1f}; each leads on different indicators")
N[9] = dict(orders=len(orders), a_wins=int(wins), b_wins=len(orders)-int(wins), diff=round(float(rp.region_a.mean()-rp.region_b.mean()), 2)); done(fig, 9)
json.dump(N, open(HERE/"partA_numbers.json", "w"), indent=1)
for k_, v in N.items(): print(k_, v)
