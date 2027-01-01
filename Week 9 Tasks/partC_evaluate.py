"""Task C: metrics, the memo's R2, the sign flip, residuals."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import reglib, vizlib, mylib as m

C = vizlib.PALETTE["series"]
d = m.load("clinic_costs")
X, y, names = m.cost_data(True)
tr, te = m.split(len(y))

# C1 check on the five students
f = m.load("ols_five"); x5 = np.c_[np.ones(5), f.hours_studied]; y5 = f.exam_score.to_numpy(float)
h5 = x5 @ m.ols_qr(x5, y5)
print("C1", m.r2(y5, h5), m.adj_r2(y5, h5, 2), m.rmse(y5, h5), m.mae(y5, h5), m.mape(y5, h5), m.rse(y5, h5, 2))

# C2
rows = []
for label, A in [("memo_with_outpatient", np.c_[X, d.cost_outpatient_pkr]), ("honest", X)]:
    b = m.ols_qr(A[tr], y[tr]); a, c = A[tr] @ b, A[te] @ b
    rows.append(dict(model=label, train_r2=m.r2(y[tr], a), test_r2=m.r2(y[te], c),
                     adj_r2=m.adj_r2(y[tr], a, A.shape[1]), test_rmse=m.rmse(y[te], c),
                     test_mae=m.mae(y[te], c), test_mape=m.mape(y[te], c), rse=m.rse(y[tr], a, A.shape[1])))
noise = np.random.default_rng(m.SEED).standard_normal((len(y), 5))
for k in range(6):
    A = np.c_[X, noise[:, :k]]; h = A @ m.ols_qr(A, y)
    rows.append(dict(model=f"all_rows_plus_{k}_noise", train_r2=m.r2(y, h), adj_r2=m.adj_r2(y, h, A.shape[1])))
met = pd.DataFrame(rows); met.to_csv(m.HERE / "partC_metrics.csv", index=False); print(met.to_string())
print("sd(y) =", d.annual_cost_pkr.std())

# C3
def fit(cols, idx=slice(None)):
    A = np.c_[np.ones(len(d)), d[cols]][idx]
    b = m.ols_qr(A, y[idx]); return b, m.r2(y[idx], A @ b)
simple, multi = fit(["visits_year"]), fit(["visits_year", "severity_index"])
r = np.corrcoef(d.visits_year, d.severity_index)[0, 1]
# bands cover severity 1 to 10; rows below 1 fall outside every band and are counted here
band = np.minimum(np.floor(d.severity_index.to_numpy()), 9).astype(int)
print("rows below severity 1, not in any band:", int((band < 1).sum()))
bands = [(k, int((band == k).sum()), fit(["visits_year"], band == k)[0]) for k in range(1, 10)]
order = np.argsort(d.severity_index.to_numpy(), kind="stable")
dec = [fit(["visits_year"], i)[0][1] for i in np.array_split(order, 10)]
print("simple", simple, "\nmultiple", multi, "\nr", r)
for k, n, b in bands: print(f"band {k}-{k+1}: n={n} slope={b[1]:.0f}")
print("deciles", np.round(dec), sum(v < 0 for v in dec), "negative")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
xs = np.array([d.visits_year.min(), d.visits_year.max()])
a1.scatter(d.visits_year, y, s=8, alpha=.3, color=C[0])
a1.plot(xs, simple[0][0] + simple[0][1]*xs, color=C[1], lw=2.5)
a1.set(title=f"Pooled slope {simple[0][1]:+,.0f}", xlabel="visits per year", ylabel="annual cost (PKR)")
cmap = plt.get_cmap("Blues")
for k, n, b in bands:
    s = band == k; col = cmap(.3 + .7*k/9)
    a2.scatter(d.visits_year[s], y[s], s=8, alpha=.4, color=col)
    xx = np.array([d.visits_year[s].min(), d.visits_year[s].max()])
    a2.plot(xx, b[0] + b[1]*xx, color=col, lw=2, label=f"severity {k}-{k+1}")
a2.set(title="Within one-point severity bands", xlabel="visits per year"); a2.legend(fontsize=7)
vizlib.save_fig(fig, m.HERE / "partC_signflip.png",
    "Synthetic clinic_costs.csv, n=1400. Pooled vs within-severity slopes: the Week 7 reversal and Week 8\npooled-vs-within correlation, now as a regression coefficient. Band colour: light = low severity.")

# C4
bh = m.ols_qr(X[tr], y[tr]); se = m.std_errors(X[tr], y[tr], bh)
table = pd.DataFrame(dict(column=names, beta=bh, se=se, t=bh/se)); print(table.to_string())
fig, axes = plt.subplots(2, 2, figsize=(11, 8))
reglib.residual_panel(axes.ravel(), y[tr], X[tr] @ bh)
fig.tight_layout()
vizlib.save_fig(fig, m.HERE / "partC_residuals.png", "Honest model, 979 training rows (seed 9). Synthetic data.")

low = table[(table.t.abs() < 1)].column.tolist()
(m.HERE / "partC_note.md").write_text(f"""# Task C

R2 cannot fall when a column is added to a least-squares fit on the same rows; adjusted R2 charges for each column.

The memo's model contains cost_outpatient_pkr, which is part of annual cost. It needs the bill to
predict the bill, so it cannot tell the Ministry what is associated with cost beforehand.

So "R2 went up when we added a feature" is not evidence that the feature is useful: pure noise does it too.
(The noise columns here are my own seeded draw, so values for 1-5 columns differ slightly from the brief's.)

Sign flip: simple {simple[0][1]:+,.2f} (R2 {simple[1]:.6f}); with severity {multi[0][1]:+,.2f} (R2 {multi[1]:.6f});
severity {multi[0][2]:+,.2f}; r = {r:+.6f}. Ministry: the pooled slope mostly reflects that sicker patients
visit more. At similar severity, more visits go with lower cost. This is observational, so it does not show
what cutting visits would do; acting on the memo risked removing care from the sickest patients.

Bands cover severity 1-10; {int((band < 1).sum())} patients below 1 are outside them (all stay in the deciles).

Residuals (partC_residuals.png): no clear curvature or funnel, and the QQ plot is close to a straight line. That supports the linear form but does not make the coefficients causal.

Columns with |t| < 1: {", ".join(low)}. I would drop the region dummies as a group (three columns),
since none is distinguishable from the reference region. |t| < 1 for chronic_conditions does not prove
it is clinically irrelevant: its information overlaps with severity and the data cannot separate them well.
Coefficients above are from the 979 training rows.
""")
