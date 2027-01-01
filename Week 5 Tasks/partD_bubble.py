"""D1: four-variable bubble chart."""
from common import *
h = read("health_indicators"); regions = sorted(h.region.unique()); k = 2356/h.pop_m.max()
fig, ax = plt.subplots(figsize=(12, 8))
for reg, col in zip(regions, REGION_COL):
    s = h[h.region == reg]; ax.scatter(s.gdp_pc, s.healthcare_access, s=k*s.pop_m, color=col, alpha=.65, ec="black", lw=.5)
ax.set_xscale("log"); ax.set_xlabel("GDP per capita (USD per person per year, log scale)"); ax.set_ylabel("Healthcare access (index 0-100)"); ax.set_ylim(0, 100)
rich, big, sick = h.loc[h.gdp_pc.idxmax()], h.loc[h.pop_m.idxmax()], h.loc[h.cases_per_100k.idxmax()]
for r, txt, off in [(rich, f"{rich.country}: richest (kept; log axis)", (-175, 22)), (big, f"{big.country}: {big.pop_m:.0f} M people", (-60, 55)), (sick, f"{sick.country}: highest rate, {sick.cases_per_100k:.0f}/100k", (-75, 45))]:
    ax.annotate(txt, (r.gdp_pc, r.healthcare_access), xytext=off, textcoords="offset points", fontsize=9, arrowprops=dict(arrowstyle="-", color=GREY))
hue = ax.legend(handles=[ax.scatter([], [], s=60, color=c, label=n) for n, c in zip(regions, REGION_COL)], title="Region (colour)", loc="upper left", frameon=False)
ax.add_artist(hue)
ax.legend(handles=[ax.scatter([], [], s=k*v, color=GREY, ec="black", label=f"{v:g} million") for v in (2, 50, 350)], title="Population (area)", loc="center left", bbox_to_anchor=(1.01, .5), labelspacing=2.8, borderpad=1.3, handletextpad=2.2, frameon=False)
ax.spines[["top", "right"]].set_visible(False); ax.set_title("Richer countries tend to report better healthcare access, with wide scatter", loc="left")
save(fig, "partD_bubble.png", SRC + " Area is proportional to population (4 to 2,356 pt^2). The GDP outlier is kept on a log axis.")
