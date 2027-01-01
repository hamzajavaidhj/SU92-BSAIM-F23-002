"""Part A: rebuild the nine published charts (left) and plot the redesign (right)."""
import json
from common import *
style_defaults()
BLUE, ORANGE, GREEN = PALETTE["series"]; GREY = PALETTE["muted"]
F = {}
def read(n, **k): return pd.read_csv(DATA / f"{n}.csv", **k)
def pair(): return plt.subplots(1, 2, figsize=(13, 4.2))
def done(fig, i):
    fig.text(0.01, -0.02, "Synthetic course data, CDB601220 Week 4.", fontsize=7)
    fig.tight_layout(); fig.savefig(HERE / f"case{i:02d}.png", dpi=300, bbox_inches="tight"); plt.close(fig)
def label(a, title, y, x=""):
    a.set_title(title, fontsize=10, loc="left"); a.set_ylabel(y); a.set_xlabel(x)
    a.spines[["top", "right"]].set_visible(False)

# 1 text-sorted dates
d = read("case01_orders_stringdate"); s = d.sort_values("month"); steps = s.orders.diff()
assert len(s) == 24
drops = (-steps[steps < 0]).astype(int).tolist(); assert drops == [958, 978], drops
t = d.assign(m=pd.to_datetime(d.month + "-01", format="%Y-%m-%d")).sort_values("m")
fig, (a, b) = pair()
a.plot(s.month, s.orders, marker="o", color=GREY); a.set_ylim(0); a.tick_params(axis="x", rotation=90, labelsize=7)
label(a, "Published: 'a clear annual cycle'", "Orders per month")
b.plot(t.m, t.orders, marker="o", color=BLUE); b.set_ylim(0); b.tick_params(axis="x", rotation=45)
label(b, "In time order, orders rose every single month", "Orders per month", "Month")
F[1] = dict(drops=drops, falls_true=int((t.orders.diff() < 0).sum()), first=int(t.orders.iloc[0]), last=int(t.orders.iloc[-1])); done(fig, 1)

# 2 row number hides closure
d = read("case02_shop_closed", parse_dates=["date"]).set_index("date"); y = d.sales_pkr_k; x = np.arange(len(y))
assert len(y) == 69 and y.iloc[0] == 207 and y.iloc[-1] == 253
full = y.reindex(pd.date_range(y.index.min(), y.index.max())); miss = full[full.isna()].index
pre, post = y[y.index < miss.min()], y[y.index > miss.max()]
fig, (a, b) = pair()
a.plot(x, y, color=GREY); c = np.polyfit(x, y, 1); a.plot(x, np.polyval(c, x), color=ORANGE); label(a, "Published: 'steady 22% growth'", "Sales (PKR thousand)", "Row number")
b.plot(full.index, full, color=BLUE); b.axvspan(miss.min(), miss.max(), color=PALETTE["grid"])
for p in (pre, post): b.hlines(p.mean(), p.index.min(), p.index.max(), color=ORANGE, ls="--"); b.text(p.index[len(p)//2], p.mean()+14, f"mean {p.mean():.0f}", ha="center")
b.tick_params(axis="x", rotation=45); b.set_ylim(0, 300); label(b, f"Flat, closed {len(miss)} days, then flat at a higher level", "Daily sales (PKR thousand)", "Date")
F[2] = dict(missing=len(miss), start=str(miss.min().date()), end=str(miss.max().date()), pre=round(pre.mean(),1), post=round(post.mean(),1), step=round((post.mean()/pre.mean()-1)*100,1),
            slope_pre=round(np.polyfit(np.arange(len(pre)),pre,1)[0],3), slope_post=round(np.polyfit(np.arange(len(post)),post,1)[0],3)); done(fig, 2)

# 3 level summed
d = read("case03_bandwidth_levels", parse_dates=["ts"]).set_index("ts")
S = d.concurrent_users.resample("D").sum(); M = d.concurrent_users.resample("D").mean(); n = d.concurrent_users.resample("D").count()
J, K = "2025-06", "2025-07"
assert abs(S[J].mean()-8800) < 200 and abs(S[K].mean()-12500) < 200
fig, (a, b) = pair()
a.plot(S.index, S, color=GREY); a.set_ylim(0); a.tick_params(axis="x", rotation=45); label(a, "Published: 'peak load jumped 43% on 1 July'", "Concurrent users (daily SUM: wrong)")
b.plot(M.index, M, color=BLUE, label="daily mean"); b.plot(M.index, d.concurrent_users.resample("D").max(), color=ORANGE, label="daily peak"); b.set_ylim(0, 950); b.legend(frameon=False, ncol=2); b.tick_params(axis="x", rotation=45)
twin = b.inset_axes([0.08, 0.08, 0.84, 0.25]); twin.bar(n.index, n, color=GREY); twin.set_title(f"hours recorded per day ({n[J].min()}-{n[J].max()} in June, 24 in July)", fontsize=8); twin.set_xticks([]); twin.set_yticks([])
label(b, "Load did not change; the logger began recording all 24 hours", "Concurrent users (daily mean and max)")
g = lambda s, m: round(float(s[m].mean()), 1)
F[3] = dict(sumJ=g(S,J), sumK=g(S,K), meanJ=g(M,J), meanK=g(M,K), nJ=g(n,J), nK=g(n,K), maxJ=g(d.concurrent_users.resample("D").max(),J), maxK=g(d.concurrent_users.resample("D").max(),K),
            bytesJ=round(d.bytes_served[J].mean()), bytesK=round(d.bytes_served[K].mean())); done(fig, 3)

# 4 trailing lag
y = read("case04_intervention_lag", parse_dates=["date"], index_col="date").conversion_pct
T = y.rolling(31).mean(); C = y.rolling(31, center=True).mean()
assert str(T.idxmin().date()) == "2025-09-07"
fig, (a, b) = pair()
for ax, line, col, ttl in [(a,T,GREY,"Published: 'started working 7 September'"),(b,C,BLUE,f"The turn was around {C.idxmin():%d %B}, about {(T.idxmin()-C.idxmin()).days} days earlier")]:
    ax.plot(y.index, y, color=PALETTE["grid"]); ax.plot(T.index, line, color=col); ax.axvline(line.idxmin(), color=ORANGE, ls="--"); ax.tick_params(axis="x", rotation=45)
    label(ax, ttl, "Conversion (%)" + (", 31-day trailing mean" if ax is a else ", 31-day centred mean"))
F[4] = dict(trailing=str(T.idxmin().date()), centred=str(C.idxmin().date()), lag=(T.idxmin()-C.idxmin()).days, centred7=str(y.rolling(7,center=True).mean().idxmin().date())); done(fig, 4)

# 5 seasonal window
y = read("case05_revenue_window", parse_dates=["month"], index_col="month").revenue_pkr_m
w = y["2025-05":"2025-11"]; assert len(w)==7 and w.iloc[0]==158.8 and w.iloc[-1]==92.2
yoy = (w.values / y["2024-05":"2024-11"].values - 1)*100
fig, (a, b) = pair()
a.plot(w.index, w, marker="o", color=GREY); a.set_ylim(0); a.tick_params(axis="x", rotation=45); label(a, "Published: 'fallen six straight months'", "Revenue (PKR m per month)")
for yr, col, al in [(2023,GREY,1),(2024,GREEN,1),(2025,BLUE,1)]:
    v = y[str(yr)]; b.plot(range(1,13), v, marker="o", color=col, label=str(yr))
b.set_ylim(0); b.set_xticks(range(1,13), list("JFMAMJJASOND")); b.legend(frameon=False); label(b, "The same fall happens every year, and 2025 is above 2024", "Revenue (PKR m per month)", "Month")
tot = y.groupby(y.index.year).sum()
F[5] = dict(yoy_min=round(yoy.min(),1), yoy_max=round(yoy.max(),1), t23=round(tot[2023],1), t24=round(tot[2024],1), t25=round(tot[2025],1),
            fall24=round((y["2024-11"].iloc[0]/y["2024-05"].iloc[0]-1)*100,1)); done(fig, 5)

# 6 partial month
y = read("case06_monthly_partial", parse_dates=["date"], index_col="date").orders
m = y.resample("MS").sum(); cnt = y.resample("MS").count(); assert len(m)==10 and m.iloc[-2]==10805 and m.iloc[-1]==4041
rate = y.resample("MS").mean()
fig, (a, b) = pair()
a.bar(m.index.strftime("%b"), m, color=GREY); label(a, "Published: 'orders collapsed in October'", "Orders per month (sum)")
bars = b.bar(rate.index.strftime("%b"), rate, color=[BLUE]*9+["white"], edgecolor=BLUE); bars[-1].set_hatch("///"); b.bar_label(bars, fmt="%.0f", fontsize=8)
label(b, "Orders per day kept rising (October: 11 days only, hatched)", "Mean orders per day")
F[6] = dict(oct_days=int(cnt.iloc[-1]), sep_rate=round(rate.iloc[-2],1), oct_rate=round(rate.iloc[-1],1), sep11=int(y["2025-09-01":"2025-09-11"].sum()), oct11=int(m.iloc[-1])); done(fig, 6)

# 7 moving baseline
d = read("case07_stacked_products", parse_dates=["month"], index_col="month"); cols = list(d.columns); total = d.sum(axis=1)
assert round(total.min())==548 and round(total.max())==709
fig = plt.figure(figsize=(13, 4.8)); gs = fig.add_gridspec(2, 4)
a = fig.add_subplot(gs[:, :2]); a.stackplot(d.index, d.T, labels=cols, colors=[BLUE, ORANGE, GREEN, PALETTE["series_4th"]]); a.legend(frameon=False, fontsize=7, ncol=4, loc="lower left"); a.tick_params(axis="x", rotation=45)
label(a, "Published: 'Product D erratic since mid-2024'", "Revenue (PKR m per month)")
for i, c in enumerate(cols):
    b = fig.add_subplot(gs[i//2, 2+i%2]); b.plot(d.index, d[c], color=ORANGE if c=="product_b" else BLUE); b.set_ylim(0, 270); b.tick_params(labelsize=7); b.set_xticks(d.index[[0,12,24]], ["2023","2024","2025"])
    label(b, f"{c}: monthly sd {d[c].diff().std():.1f}", "PKR m")
vol = d.diff().std(); top = d.product_a+d.product_b+d.product_c
F[7] = dict(vol={c: round(float(v),1) for c,v in vol.items()}, corr=round(float(total.diff().corr(d.product_b.diff())),3), base_sd=round(float(top.diff().std()),1), d0=round(d.product_d["2023"].mean(),1), d2=round(d.product_d["2025"].mean(),1)); done(fig, 7)

# 8 overlapping parts
d = read("case08_channel_attrib"); cols = [c for c in d if c.startswith("touch_")]; share = d[cols].mean()*100
assert list(share.round(1)) == [42.6, 32.3, 27.5, 28.6]
names = [c[6:] for c in cols]; k = d[cols].sum(axis=1)
fig, (a, b) = pair()
a.pie(share, labels=[f"{n} {v:.1f}%" for n,v in zip(names,share)], colors=[BLUE,ORANGE,GREEN,PALETTE["series_4th"]]); a.set_title("Published: 'search drives 43%'", fontsize=10)
order = share.sort_values().index; solo = (d[cols][k==1].sum()/len(d)*100)
yy = np.arange(4); b.barh(yy+0.2, share[order], 0.4, color=BLUE, label="touched by channel"); b.barh(yy-0.2, solo[order], 0.4, color=GREY, label="touched by this channel only"); b.set_yticks(yy, [o[6:] for o in order])
for i,o in enumerate(order): b.text(share[o]+.5, i+.2, f"{share[o]:.1f}%", va="center", fontsize=8); b.text(solo[o]+.5, i-.2, f"{solo[o]:.1f}%", va="center", fontsize=8)
b.legend(frameon=False, fontsize=8); label(b, f"Channels overlap: {int((k>=2).sum()):,} customers had 2+ touches", "", "% of all 4,000 customers")
F[8] = dict(total=round(share.sum(),1), multi=int((k>=2).sum()), multi_pct=round((k>=2).mean()*100,1), solo={c[6:]: round(float(v),1) for c,v in solo.items()}); done(fig, 8)

# 9 share of falling total
d = read("case09_premium_share"); sh = d.premium_revenue_pkr_m/d.total_revenue_pkr_m*100
assert round(sh.iloc[0],1)==24.0 and round(sh.iloc[-1],1)==38.0
fig, (a, b) = pair()
a.plot(d.quarter, sh, marker="o", color=GREY); a.set_ylim(0, 45); a.annotate("38.0%", (7, sh.iloc[-1]), xytext=(6.2, 41)); a.tick_params(axis="x", rotation=45); label(a, "Published: 'premium 38%, a record'", "Premium share of revenue (%)")
other = d.total_revenue_pkr_m-d.premium_revenue_pkr_m
b.bar(d.quarter, d.premium_revenue_pkr_m, color=BLUE, label="premium"); b.bar(d.quarter, other, bottom=d.premium_revenue_pkr_m, color=GREY, label="other")
for i,(p,tt) in enumerate(zip(d.premium_revenue_pkr_m,d.total_revenue_pkr_m)): b.text(i,p/2,f"{p:.0f}",ha="center",color="white",fontsize=8); b.text(i,tt+8,f"{tt:.0f}",ha="center",fontsize=8)
b.legend(frameon=False); b.tick_params(axis="x", rotation=45); label(b, "Premium is flat-to-down; everything else collapsed", "Revenue (PKR m per quarter)")
ch = lambda s: round((s.iloc[-1]/s.iloc[0]-1)*100,1)
F[9] = dict(prem=ch(d.premium_revenue_pkr_m), total=ch(d.total_revenue_pkr_m), other=ch(other)); done(fig, 9)
json.dump(F, open(HERE/"partA_numbers.json","w"), indent=1, default=float)
for k_, v in F.items(): print(k_, v)
