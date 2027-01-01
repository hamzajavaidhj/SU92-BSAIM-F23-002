"""Task D: check the hand work, reproduce the memo's 99.997%, then PCA properly."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
import edalib, vizlib
from common import HERE, NUM, CORE, load, filled

BLUE, ORANGE, _ = vizlib.PALETTE["series"]

# D1: hand values vs edalib vs scikit-learn
five = pd.read_csv(HERE / "data" / "pca_five.csv")
X5 = five[["bmi", "sbp_mmhg"]].to_numpy(float)
Z = (X5 - X5.mean(0)) / X5.std(0, ddof=1)
vals, vecs = np.linalg.eigh(np.cov(Z, rowvar=False))
hand = np.array([-1.78885, -0.44721, -0.44721, 0.89443, 1.78885])
mine = edalib.pca_fit(X5)
sk = PCA().fit(Z)
assert np.allclose(vals[::-1], [1.9, 0.1])
assert np.allclose(mine[2], [.95, .05]) and np.allclose(sk.explained_variance_ratio_, [.95, .05])
assert np.allclose(np.abs(mine[0][:, 0]), np.abs(hand), atol=1e-5)
assert np.allclose(np.abs(sk.transform(Z)[:, 0]), np.abs(hand), atol=1e-5)
print("D1: hand, edalib and sklearn agree")

df = load()
# D2: scaled vs unscaled
print("D2:", edalib.scale_sensitivity(filled(df, NUM), NUM))

# D3: 24 measured columns, median fill (descriptive only), standardised
scores, comp, evr, _, _ = edalib.pca_fit(filled(df, CORE).to_numpy(), standardise=True)
comp, scores = comp.copy(), scores.copy()
for i in range(4):  # fix arbitrary signs: largest loading positive
    if comp[i, np.argmax(np.abs(comp[i]))] < 0:
        comp[i] *= -1
        scores[:, i] *= -1
cum = np.cumsum(evr)
k80, k90, k95 = (int(np.searchsorted(cum, t) + 1) for t in (.8, .9, .95))
print("variance %:", (evr[:10] * 100).round(1), "cumulative:", (cum[:5] * 100).round(1), "k:", k80, k90, k95)
print("first differences:", (-np.diff(evr)[:6] * 100).round(1))
CHOSEN = 4

fig, ax = plt.subplots(figsize=(9, 5.5), layout="constrained")
xs = np.arange(1, 25)
ax.bar(xs, evr * 100, color=BLUE, label="per component")
ax.plot(xs, cum * 100, color=ORANGE, marker="o", label="cumulative")
ax.axvline(CHOSEN, color="black", ls="--")
ax.axvline(k95, color="grey", ls=":")
ax.text(CHOSEN + .3, 80, f"CHOSEN k = {CHOSEN} (elbow rule: drops flatten after PC4)\nkeeps {cum[CHOSEN-1]:.0%} of variance", fontsize=8)
ax.text(k95 - .3, 30, f"95% rule:\nk = {k95}", ha="right", fontsize=8)
ax.set(xlabel="component", ylabel="% of total variance", ylim=(0, 103))
ax.set_title("Four components stand out; the other twenty are each under 5%", loc="left")
ax.legend(frameon=False, loc="center right")
vizlib.save_fig(fig, HERE / "partD_scree.png", "Source: synthetic screening drive, n = 9,000; 24 measured columns, standardised, median-filled.")
plt.close(fig)

NAMES = {"PC1": "cardiometabolic risk: sugar, fat, weight", "PC2": "blood, vitamin and protein status",
         "PC3": "liver and kidney marker load", "PC4": "blood pressure, pulse and age"}
out = ["# Task D3: loadings (signs are arbitrary)", "",
       "| PC | % variance | Five largest loadings | Name |", "|---|---|---|---|"]
for i in range(4):
    top = np.argsort(-np.abs(comp[i]))[:5]
    out.append(f"| PC{i+1} | {evr[i]*100:.1f} | " + ", ".join(f"{CORE[j]} {comp[i, j]:+.2f}" for j in top)
               + f" | {NAMES[f'PC{i+1}']} |")
out += ["", "HDL loads opposite to the rest of PC1: higher HDL goes with a lower PC1 score.", "",
        f"**k = {CHOSEN}, by the elbow.** Drops between successive components are 4.0, 1.8, 3.6, 3.7, 0.6, 0.6 points; "
        f"the curve flattens after PC4. The 95% rule gives k = {k95} (80%: {k80}, 90%: {k90}), which removes only "
        f"{24-k95} columns. The cost of k = 4 is that {1-cum[3]:.0%} of variance is left out.", "",
        "The names are interpretations of the loadings, not discovered diseases."]
(HERE / "partD_loadings.md").write_text("\n".join(out) + "\n")

fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
for v, colour, marker, lab in [(0, BLUE, "o", "screen negative"), (1, ORANGE, "^", "screen positive")]:
    m = df.diagnosis.to_numpy() == v
    ax.scatter(scores[m, 0], scores[m, 1], s=7, alpha=.35, color=colour, marker=marker, label=lab)
ax.set(xlabel=f"PC1, cardiometabolic ({evr[0]:.1%})", ylabel=f"PC2, blood and vitamins ({evr[1]:.1%})")
ax.set_title("Positive screens sit higher on PC1, with much overlap", loc="left")
ax.legend(frameon=False, markerscale=2)
vizlib.save_fig(fig, HERE / "partD_scores.png",
                f"n = 9,000. These two axes hold only {cum[1]:.0%} of variance: do not read clusters or a diagnostic cut-off from them.\n"
                "Source: synthetic screening drive. Diagnosis was not used to fit the PCA.")
