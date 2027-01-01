"""Bonus F1: ridge from scratch on the singular matrix."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import vizlib, mylib as m

X, y, names = m.cost_data(False)
tr, te = m.split(len(y))
lams = np.logspace(-8, 6, 57)
pinv = m.ols_svd(X[tr], y[tr])
folds = np.array_split(tr, 5)  # tr is already shuffled with the seed
cv = []
for lam in lams:
    err = []
    for i, val in enumerate(folds):
        fit = np.concatenate([f for j, f in enumerate(folds) if j != i])
        err.append(m.rmse(y[val], X[val] @ m.ridge(X[fit], y[fit], lam)))
    cv.append(np.mean(err))
best = lams[int(np.argmin(cv))]
path = np.array([m.ridge(X[tr], y[tr], l) for l in lams])
gap = np.abs(path[0] - pinv).max()
test = m.rmse(y[te], X[te] @ m.ridge(X[tr], y[tr], best))
fig, ax = plt.subplots(figsize=(9, 5.5))
for j, n in enumerate(names):
    ax.semilogx(lams, path[:, j], lw=1.5)
    ax.annotate(n, (lams[0], path[0, j]), fontsize=6, ha="right")
ax.axvline(best, ls="--", color=vizlib.PALETTE["ink"])
ax.set(xlim=(1e-12, 1e6), xlabel="lambda", ylabel="coefficient (original units)", title="Ridge path, all four region dummies")
vizlib.save_fig(fig, m.HERE / "partF_ridge_path.png", f"Synthetic clinic_costs.csv, 979 training rows. Dashed: 5-fold CV lambda={best:.3g}.")
text = f"""# Bonus F1: ridge
For any lambda > 0, X'X + lambda I is positive definite, so the solution is unique.
As lambda goes to 0, ridge tends to the minimum-norm solution, which is what pinv returns
(max difference at lambda=1e-8: {gap:.3g}).
Every column including the intercept is penalised, following the formula in the brief; columns are not
standardised, so the penalty depends on units.
5-fold CV on training rows chose lambda={best:.3g}; test RMSE {test:,.2f}. That is the smallest value tried,
so regularisation gives no predictive gain here; its benefit is a unique, stable solution.
"""
(m.HERE / "partF_ridge.md").write_text(text); print(text)
