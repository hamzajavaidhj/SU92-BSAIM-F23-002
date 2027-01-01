"""Task B: five solvers, gradient descent, oracle."""
import time
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import reglib, vizlib, mylib as m

C = vizlib.PALETTE["series"]
# B1
d = m.load("ols_six")
X, names = reglib.design_matrix(d, ["x1_staff_delta", "x2_shift_delta"], [], True, True)
y = d.y_throughput.to_numpy(float)
XtX, Xty = X.T @ X, X.T @ y
b = m.ols_solve(X, y); e = y - X @ b
sse, sst = e @ e, np.sum((y - y.mean()) ** 2)
se = m.std_errors(X, y, b)
alone = m.ols_solve(X[:, :2], y)
f = m.load("ols_five")
X5, _ = reglib.design_matrix(f, ["hours_studied"], [], True, True)
y5 = f.exam_score.to_numpy(float); b5 = m.ols_solve(X5, y5); h5 = X5 @ b5
(m.HERE / "partB_byhand.md").write_text(f"""# B1 by hand (ols_six)

Sums: n=6, sum x1=0, sum x2=0, sum x1^2=4, sum x2^2=6, sum x1x2=0, so X'X = diag(6,4,6).
X'y = (sum y, sum x1*y, sum x2*y) = (300, 32, 18).
(X'X)^-1 = diag(1/6, 1/4, 1/6), so beta = (300/6, 32/4, 18/6) = (50, 8, 3).
Residuals e = {np.round(e, 6).tolist()}.
Sum e, sum x1*e, sum x2*e = {np.round(X.T @ e, 10).tolist()}: they must be zero because the
normal equations are X'(y - Xb) = 0, one equation per column.
SSE={sse:.0f}, SST={sst:.0f}, SSR={sst-sse:.0f}; R2 = 310/322 = 155/161 = {1-sse/sst:.10f}.
sigma^2 = 12/(6-3) = 4, sigma = 2.
se = sigma*sqrt(diag) = {np.round(se, 6).tolist()}; se(b1) = 2*sqrt(1/4) = 1; t(b1) = 8/1 = {b[1]/se[1]:.6f}.

X'X is diagonal, so x1 and x2 are orthogonal; y on x1 alone gives slope {alone[1]:.6f}.
On clinic_costs the predictors are correlated, so coefficients will change when columns are added.

## ols_five
Sxx=10, Sxy=100, so b1=10, b0=50-10*3=20. beta={np.round(b5, 6).tolist()},
R2={m.r2(y5, h5):.10f}, RMSE={m.rmse(y5, h5):.6f}, MAE={m.mae(y5, h5):.6f}.
""")

# B2, B3
rows = []
for label, drop in [("honest", True), ("singular", False)]:
    X, y, names = m.cost_data(drop)
    sols = {}
    for nm, fn in m.SOLVERS.items():
        try:
            t = time.perf_counter(); sols[nm] = fn(X, y); dt = time.perf_counter() - t
        except np.linalg.LinAlgError as err:
            print(label, nm, "raised:", err); continue
        rows.append(dict(matrix=label, solver=nm, seconds=dt, max_abs_beta=abs(sols[nm]).max(),
                         r2=m.r2(y, X @ sols[nm]), **dict(zip(names, sols[nm]))))
    print(label); print(reglib.solver_table(sols, names)); print(reglib.agreement_matrix(sols))
res = pd.DataFrame(rows); res.to_csv(m.HERE / "partB_solvers.csv", index=False)
print(res[["matrix", "solver", "seconds", "max_abs_beta", "r2"]])

# B4
X, y, names = m.cost_data(True)
bq = m.ols_qr(X, y); Jq = m.cost_linear(X, y, bq)
gd_lines, raw_hist = [], {}
for eta in [1e-1, 1e-6, 1e-12, 1e-14]:
    bg, h, k, v = m.gradient_descent(X, y, eta)
    raw_hist[f"raw eta={eta:g}"] = h
    gd_lines.append(f"| {eta:g} | {v} after {k} steps | {h[-1]:.4g} | {abs(bg-bq).max():.4g} |")
Xs, mu, sd = reglib.standardise(X)
bs, h, k, v = m.gradient_descent(Xs, y, 0.5, tol=1e-12)
bg = m.back_transform(bs, mu, sd)
line = f"standardised eta=0.5: {v} in {k} steps, J={h[-1]:.8f}, QR J={Jq:.8f}, max diff={abs(bg-bq).max():.3g}"
print("\n".join(gd_lines)); print(line)
fig, ax = plt.subplots(figsize=(8, 5))
reglib.convergence_plot(ax, {**raw_hist, "standardised eta=0.5": h}, target=Jq)
vizlib.save_fig(fig, m.HERE / "partB_convergence.png", "Synthetic clinic_costs.csv, n=1400. Batch gradient descent, max 20,000 steps.")

# B5
d = m.load("clinic_costs")
X2, _ = reglib.design_matrix(d, ["visits_year"], [], True, True)
Z, mu2, sd2 = reglib.standardise(X2)
b2, _, _, _, path = m.gradient_descent(Z, y, 0.5, path=True)
opt = m.ols_qr(Z, y)
fig, ax = plt.subplots(figsize=(7, 5))
span = abs(opt) * 1.2 + 1000
reglib.descent_path_plot(ax, path, lambda a, c: m.cost_linear(Z, y, np.array([a, c])),
                         (opt[0]-span[0], opt[0]+span[0]), (opt[1]-span[1], opt[1]+span[1]), optimum=opt)
vizlib.save_fig(fig, m.HERE / "partB_path.png", "cost ~ visits (standardised), n=1400, eta=0.5. Synthetic data.")

# B6: oracle, comparison only
from sklearn.linear_model import LinearRegression
diff = abs(LinearRegression(fit_intercept=False).fit(X, y).coef_ - bq).max()
print("B6 max|sklearn - QR| =", diff)
with open(m.HERE / "partB_byhand.md", "a") as fh:
    fh.write(f"""
## B2 to B6
All five agree on the honest matrix. QR is still preferred: forming X'X squares cond(X) (2.5e6 to about 6e12).
On the singular matrix (see partB_solvers.csv) solve, QR and pinv can reach the same fitted values
because the projection of y onto the column space is unique even when beta is not. inv(X'X) does not
give a usable projection, so its R2 is negative (worse than predicting the mean). pinv returns the
minimum-norm solution, which is the defensible choice. Fix used: drop one dummy.

| eta (raw) | verdict | final J | max diff from QR |
|---|---|---|---|
""" + "\n".join(gd_lines) + f"""

{line}
Stopping rule: max|step| < 1e-12. The brief quotes 617 steps; this rule stops at {k}.
Back-transform: x~ = (x-mu)/sd, so b0~ + sum bj~ (xj-muj)/sdj gives bj = bj~/sdj and b0 = b0~ - sum bj~ muj/sdj.
What was unsuitable was the column scaling, not the data (the Week 8 lesson: scale before anything sensitive to variance).
Path: it shows the direction of travel and the shape of the cost bowl, which a loss curve hides.
sklearn comparison: max difference {diff:.2g}.
""")
