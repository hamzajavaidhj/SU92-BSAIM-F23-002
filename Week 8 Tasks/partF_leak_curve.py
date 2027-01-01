"""Bonus F3: honest and leaked accuracy against sample size. Takes a few minutes."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.model_selection import train_test_split
import edalib, vizlib
from common import HERE, NUM, load, filled

SEED = 0
df = load()
sizes = [100, 200, 400, 800, 1600, 3200, 9000]
rows = []
for target in ["questionnaire_arm", "diagnosis"]:
    for n in sizes:
        s = df if n == len(df) else train_test_split(df, train_size=n, stratify=df[target], random_state=SEED)[0]
        r = edalib.honest_vs_leaked(filled(s, NUM).to_numpy(), s[target].to_numpy(), k=10, interactions=True)
        rows.append({"target": target, "n": n, "honest": r["honest_mean"], "leaked": r["leaked_mean"],
                     "gap": r["gap"], "chance": r["chance"]})
        print(rows[-1], flush=True)
res = pd.DataFrame(rows)
res.to_csv(HERE / "partF_results.csv", index=False)

BLUE, ORANGE, _ = vizlib.PALETTE["series"]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True, layout="constrained")
for ax, (target, g) in zip(axes, res.groupby("target", sort=False)):
    ax.plot(g.n, g.honest, "o-", color=BLUE, label="honest (pipeline)")
    ax.plot(g.n, g.leaked, "^--", color=ORANGE, label="leaked")
    ax.fill_between(g.n, g.honest, g.leaked, color=ORANGE, alpha=.15, label="gap")
    ax.plot(g.n, g.chance, ":", color="black", label="chance")
    ax.set_xscale("log")
    ax.set_xticks(sizes, [f"{s:,}" for s in sizes], rotation=45)
    ax.set_title(target)
    ax.set_xlabel("rows (log scale)")
axes[0].set_ylabel("5-fold CV accuracy")
axes[1].legend(frameon=False, loc="center right")
fig.suptitle("Leakage flatters small noise problems most")
vizlib.save_fig(fig, HERE / "partF_leak_curve.png",
                "Synthetic screening drive; 31 columns plus pairwise products, k = 10, seeds 0-9; one stratified subsample per n.")
