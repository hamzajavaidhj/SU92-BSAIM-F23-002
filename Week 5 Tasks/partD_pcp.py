"""D2: parallel coordinates."""
from common import *
h = read("health_indicators"); order = corr_chain(h, COLS)
fig, ax = plt.subplots(figsize=(12, 7))
g.pcp(ax, h, order, "rank", highlight=h.region == "Borealis", hl_color=ORANGE)
labels = {"healthcare_access": "Healthcare access\n(index)", "cases_per_100k": "Cases\nper 100,000", "urban_pct": "Urban\n(%)", "median_age": "Median age\n(years)", "gdp_pc": "GDP per capita\n(USD)"}
ax.set_xticklabels([labels[c] for c in order]); ax.tick_params(axis="x", pad=8)
ax.set_title("Lower healthcare access goes with higher case rates (orange: Borealis)", loc="left", pad=22)
r = h[order].corr()
save(fig, "partD_pcp.png", SRC + f" Axes scaled by percentile rank; end labels are raw min and max.\nOrder: greedy by |r| (slide 24). r(access, cases) = {r.iloc[0,1]:.3f}; r(urban, median age) = {r.loc['urban_pct','median_age']:.3f}.")
print(order); print(r.round(3)); print(h.groupby("region")[COLS].mean().round(1))
