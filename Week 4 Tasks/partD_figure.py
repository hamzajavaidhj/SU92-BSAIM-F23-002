"""Part D: the 2x2 e-commerce review figure (300 dpi)."""
from matplotlib.patches import Patch
from common import *
style_defaults()
h, daily, log = load_sessions(); cat, clog = load_catalogue()
BLUE, ORANGE, GREEN = PALETTE["series"]
sub = cat.groupby(["category","subcategory"], as_index=False).net_revenue_pkr_m.sum()
sub["share"] = sub.net_revenue_pkr_m/sub.net_revenue_pkr_m.sum()*100
assert abs(sub.share.sum()-100) < 1e-6
ref = pd.read_csv(DATA/"shares_eight.csv").set_index("subcategory").share_pct
gap = (sub.set_index("subcategory").share-ref).abs(); assert gap.max() <= 0.3, gap
hues = dict(zip(sub.groupby("category").net_revenue_pkr_m.sum().sort_values(ascending=False).index, [BLUE,ORANGE,GREEN,"#8C4F78"]))

fig, axs = plt.subplots(2, 2, figsize=(16, 11)); (a, b), (c, d) = axs
roll = daily.rolling(7, center=True, min_periods=5).mean().where(daily.notna())   # break at unrecorded days
a.plot(daily.index, daily, color="#C4CBD3", lw=.8, label="daily total"); a.plot(roll.index, roll, color=BLUE, lw=1.8, label="7-day centred mean")
bf = pd.Timestamp("2024-11-29"); a.annotate(f"Black Friday {daily[bf]:,.0f}", (bf, daily[bf]), xytext=(15,-5), textcoords="offset points", fontsize=9)
a.axvspan(pd.Timestamp("2025-09-01"), daily.index[-1], color=PALETTE["grid"]); a.text(daily.index[-1], daily.max()*.6, "Sep: 1-11\nonly", ha="right", fontsize=8)
a.set_ylim(0); a.set_ylabel("Sessions per day (sum)"); a.legend(frameon=False, fontsize=8, loc="upper left")
growth = (daily["2025-04-01":"2025-08-31"].median()/daily["2024-04-01":"2024-08-31"].median()-1)*100
a.set_title(f"Typical daily traffic up {growth:.0f}% year on year (7-day centred mean)", loc="left", fontsize=11)

hm = h.sessions.groupby([h.index.dayofweek, h.index.hour]).mean().unstack()
im = b.imshow(hm, aspect="auto", cmap=PALETTE["sequential"], vmin=0); b.grid(False)
days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]; b.set_yticks(range(7), days); b.set_xticks(range(0,24,3))
b.set_xlabel("Hour of day"); b.set_ylabel("Day of week"); fig.colorbar(im, ax=b, label="Mean sessions per hour")
pd_, ph = hm.stack().idxmax()
wk = (hm.loc[5:6].values.mean()/hm.loc[0:4].values.mean()-1)*100
b.set_title(f"Weekends run {wk:.0f}% above weekdays; peak {days[pd_]} {ph:02d}:00", loc="left", fontsize=11)

cats = cat.groupby("category").net_revenue_pkr_m.sum()/cat.net_revenue_pkr_m.sum()*100
mob = cats.idxmax()
import squarify
def layout(values, x, y, w, ht):
    return squarify.squarify(squarify.normalize_sizes(list(values), w, ht), x, y, w, ht)
parents = cat.groupby("category").net_revenue_pkr_m.sum().sort_values(ascending=False)
for name, box in zip(parents.index, layout(parents, 0, 0, 100, 100)):   # parents first, children inside
    kids = sub[sub.category == name].sort_values("net_revenue_pkr_m", ascending=False)
    for row, r in zip(kids.itertuples(), layout(kids.net_revenue_pkr_m, box["x"], box["y"], box["dx"], box["dy"])):
        c.add_patch(plt.Rectangle((r["x"], r["y"]), r["dx"], r["dy"], fc=hues[name], ec="white", lw=1))
        c.text(r["x"]+r["dx"]/2, r["y"]+r["dy"]/2, f"{row.subcategory}\n{row.share:.1f}%", ha="center", va="center", color="white", fontsize=9)
    c.add_patch(plt.Rectangle((box["x"], box["y"]), box["dx"], box["dy"], fill=False, ec="white", lw=5))
c.set_xlim(0, 100); c.set_ylim(100, 0); c.axis("off")
c.legend(handles=[Patch(color=v, label=f"{k} {cats[k]:.1f}%") for k,v in hues.items()], loc="upper center", bbox_to_anchor=(.5,0), ncol=2, frameon=False, fontsize=8)
c.set_title(f"{mob} is the largest mass: {cats[mob]:.0f}% of net revenue", loc="left", fontsize=11)

t = sub.sort_values("net_revenue_pkr_m")
bars = d.barh(t.subcategory, t.net_revenue_pkr_m, color=[hues[x] for x in t.category])
d.bar_label(bars, labels=[f"{v:,.1f} ({s:.1f}%)" for v,s in zip(t.net_revenue_pkr_m,t.share)], padding=3, fontsize=8)
d.set_xlim(0, t.net_revenue_pkr_m.max()*1.22); d.set_xlabel("Net revenue, PKR million (sum, Apr 2024 - 11 Sep 2025)")
d.set_title(f"Phones earn {t.net_revenue_pkr_m.iloc[-1]/t.net_revenue_pkr_m.iloc[-2]:.1f}x Laptops, the next largest", loc="left", fontsize=11)
for ax in (a,d): ax.spines[["top","right"]].set_visible(False)
for s_ in b.spines.values(): s_.set_visible(False)
note = (f"Synthetic course data (CDB601220). Traffic: {log['duplicates_removed']} duplicate rows removed, {log['sentinels']} '-1' values set missing (affected days scaled to 24 h), "
        f"{log['missing_days']} unrecorded days left as gaps; each time-series panel is about 2:1 (width:height).\nRevenue: 1 duplicate SKU removed; {clog['neg_n']} negative-net SKUs ({clog['neg_value']:.2f} PKR m) excluded from areas and shares. No 'Other' bucket.")
fig.tight_layout(h_pad=3); fig.text(.01,-.01,note,fontsize=8,va="top")
fig.savefig(HERE/"partD_figure.png", dpi=300, bbox_inches="tight")
print(f"growth {growth:.1f} weekend {wk:.1f} peak {days[pd_]} {ph} cats", cats.round(1).to_dict(), "max share gap", round(gap.max(),2))
print(sub.round(2).to_string(index=False)); print({k:v for k,v in log.items() if k!='audit'}); print(log["audit"])
