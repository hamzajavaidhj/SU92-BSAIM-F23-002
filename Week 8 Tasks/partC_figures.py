"""Task C: four figures, four question types, one decision each."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Polygon
import edalib, geolib, vizlib
from common import HERE, CORE, load

df = load()
reg = pd.read_csv(HERE / "clean" / "district_health.csv")
BLUE, ORANGE, GREEN = vizlib.PALETTE["series"]
INK = vizlib.PALETTE["ink"]
SRC = "Source: synthetic CDB601220 Week 8 screening drive, cleaned (n = 9,000 patients)."
vizlib.cvd_report([BLUE, ORANGE, GREEN], "deutan")
vizlib.cvd_report([BLUE, ORANGE, GREEN], "protan")

def finish(fig, name, note):
    vizlib.save_fig(fig, HERE / name, note)
    plt.close(fig)

# 1. Distribution: histogram (hides nothing about shape but depends on bins) + box plot
x = df.crp_mgl.dropna()
f = edalib.outlier_fences(x)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True, height_ratios=[4, 1], layout="constrained")
a1.hist(x, bins=np.arange(0, x.max() + .5, .5), color=BLUE)
for v, lab, ls, h in [(x.median(), f"median {x.median():.2f}", "-", .9), (x.mean(), f"mean {x.mean():.2f}", "--", .78),
                      (f["iqr_fence"][1], f"IQR fence: {f['iqr_flagged']} rows above", ":", .64),
                      (f["z_fence"][1], f"z = 3: {f['z_flagged']} rows above", "-.", .5)]:
    a1.axvline(v, color=INK, ls=ls, lw=1)
    a1.text(v + .25, a1.get_ylim()[1] * h, lab, fontsize=8)
a1.set_ylabel("patients (bin width 0.5 mg/L)")
a1.set_title(f"CRP is strongly right-skewed (skew {f['skew']:.2f}): quote the median", loc="left")
a2.boxplot(x, orientation="horizontal", widths=.6, flierprops={"markersize": 2})
a2.set_yticks([])
a2.set_xlabel("C-reactive protein (mg/L)")
finish(fig, "partC_1.png", SRC + " Histogram depends on bin width; box plot hides shape.\n"
       "Decision: report median and IQR; do not delete high CRP rows just because a fence flags them.")

# 2. Relationship and the reversal
d = df[["activity_score", "chol_total_mgdl", "urban_rural"]].dropna()
res = edalib.pooled_vs_within(df, "activity_score", "chol_total_mgdl", "urban_rural")
print(res["groups"], res["pooled_r"], res["within_r_weighted"], res["reversal"])
fig, ax = plt.subplots(figsize=(8, 5.5), layout="constrained")
for (g, c, m, ls) in [("Urban", BLUE, "o", "-"), ("Peri-urban", ORANGE, "^", "--"), ("Rural", GREEN, "s", "-.")]:
    s = d[d.urban_rural == g]
    ax.scatter(s.activity_score, s.chol_total_mgdl, s=5, alpha=.18, color=c, marker=m)
    xs = np.array([s.activity_score.min(), s.activity_score.max()])
    ax.plot(xs, np.polyval(np.polyfit(s.activity_score, s.chol_total_mgdl, 1), xs), color=c, ls=ls, lw=2.5,
            label=f"{g}: r = {s.activity_score.corr(s.chol_total_mgdl):+.2f} (n = {len(s):,})")
xs = np.array([0, 100])
ax.plot(xs, np.polyval(np.polyfit(d.activity_score, d.chol_total_mgdl, 1), xs), color=INK, ls=":", lw=3,
        label=f"All pooled: r = {res['pooled_r']:+.2f}")
ax.set(xlabel="physical activity score (0-100)", ylabel="total cholesterol (mg/dL)")
ax.set_title("Within every area type, more activity goes with LOWER cholesterol", loc="left")
ax.legend(fontsize=8, frameon=False)
finish(fig, "partC_2.png", SRC + f" Rows with activity score: {len(d):,} (430 blank excluded).\n"
       "Decision: do not change the exercise advice on the strength of the pooled correlation.")

# 3. Correlation structure: lower triangle, derived columns removed
corr = df[CORE].corr()
order = ["age_years", "activity_score", "bmi", "glucose_mgdl", "hba1c_pct", "trig_mgdl", "hdl_mgdl",
         "chol_total_mgdl", "sbp_mmhg", "dbp_mmhg", "pulse_bpm", "creatinine_mgdl", "ast_u", "alt_u",
         "potassium_mmol", "wbc_k", "sodium_mmol", "tsh_miu", "crp_mgl", "vitd_ngml", "hb_gdl",
         "platelets_k", "ferritin_ngml", "albumin_gdl"]
assert set(order) == set(CORE)
m = corr.loc[order, order].to_numpy()
fig, ax = plt.subplots(figsize=(10, 9), layout="constrained")
im = ax.imshow(np.ma.masked_where(np.triu(np.ones_like(m, bool)), m), cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(24), order, rotation=90, fontsize=8)
ax.set_yticks(range(24), order, fontsize=8)
for i in range(24):
    for j in range(i):
        if abs(m[i, j]) >= .5:
            ax.text(j, i, f"{m[i, j]:.1f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(m[i, j]) > .65 else INK)
ax.spines[["top", "right"]].set_visible(False)
fig.colorbar(im, ax=ax, shrink=.6, label="Pearson r (pairwise, not imputed)")
ax.set_title("The panel has a few related blocks, not one single factor", loc="left")
finish(fig, "partC_3.png", SRC + " Labels only where |r| >= 0.5.\nglucose_mmol, ldl_calc_mgdl, egfr omitted: "
       "derived from other columns. Decision: analyse several factors, not one.")

# 4. Map: positive rate = diagnosed / screened
reg["rate"] = 100 * reg.diagnosed / reg.screened
pooled = 100 * reg.diagnosed.sum() / reg.screened.sum()
top_rate, top_count = reg.nlargest(3, "rate"), reg.nlargest(3, "diagnosed")
r_cnt, r_rate = reg.diagnosed.corr(reg.population), reg.rate.corr(reg.population)
feats = geolib.read_geojson(HERE / "data" / "regions.geojson")
fig, ax = plt.subplots(figsize=(10, 7.5), layout="constrained")
edges = geolib.choropleth(ax, feats, dict(zip(reg.code, reg.rate)), cmap="Blues", k=5, fmt="{:.1f}%",
                          legend_title="Positive screens per\n100 people screened")
print("class breaks:", [round(e, 2) for e in edges])
lat_ts = geolib._collection_lat_ts(feats)
for f_ in feats:
    px, py = geolib._project_ring(list(f_["ring"]), "equal_area", lat_ts)
    code = f_["code"]
    tag = code
    if code in set(top_rate.code):
        tag += f"\nRATE TOP 3\n{reg.set_index('code').rate[code]:.1f}%"
    if code in set(top_count.code):
        tag += "\n(count top 3)"
    ax.text(np.mean(px), np.mean(py), tag, ha="center", va="center", fontsize=7,
            bbox={"fc": "white", "ec": "none", "alpha": .8, "pad": 1})
ax.set_title("Highest positive rates: " + ", ".join(top_rate.district) + f" (all districts {pooled:.1f}%)", loc="left")
finish(fig, "partC_4.png", "Source: district register, programme totals (24 districts). Denominator: people screened. "
       "Natural breaks, equal-area.\n"
       f"A count map would pick {', '.join(top_count.district)} (r with population {r_cnt:+.3f}; rate: {r_rate:+.3f}).\n"
       "Decision: place the six new clinics with priority to high-rate districts, then check capacity.")
print(top_count[["code", "district", "diagnosed"]], top_rate[["code", "district", "rate"]], r_cnt, r_rate, reg.rate.min(), reg.rate.max())
print(df.groupby("age_band").diagnosis.agg(["size", "mean"]))
print(df.diagnosis.corr(df.meds_dispensed), df.diagnosis.corr(df.questionnaire_arm), (df.diagnosis != df.meds_dispensed).sum())
