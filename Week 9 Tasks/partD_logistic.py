"""Task D: logistic regression by gradient descent and IRLS."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import reglib, vizlib, mylib as m

# D1
d = m.load("logit_four")
x = np.c_[np.ones(4), d.hours_studied]; t = d.passed.to_numpy(float)
b0 = np.zeros(2); p0 = m.sigmoid(x @ b0); g = x.T @ (p0 - t) / 4
b1 = b0 - 1.0 * g; p1 = m.sigmoid(x @ b1)
sep = []
for k in [10, 40, 100, 1000]:
    # GD reaches any iteration count; Newton's Hessian becomes numerically singular first
    bg, h, _, _ = m.gradient_descent(x, t, 1.0, kind="logistic", tol=0, max_iter=k)
    sep.append(f"| GD {k} | {bg[0]:.4f} | {bg[1]:.4f} | {-bg[0]/bg[1]:.7f} | {h[-1]:.3g} |")
bi, ki = m.irls(x, t, tol=0, max_iter=40)
sep.append(f"| IRLS {ki} | {bi[0]:.2f} | {bi[1]:.2f} | {-bi[0]/bi[1]:.7f} | {m.log_loss(x, t, bi):.3g} |")
(m.HERE / "partD_byhand.md").write_text(f"""# D1 by hand
p = {p0.tolist()}; J = ln 2 = {m.log_loss(x, t, b0):.10f}
dJ/db = mean(p - y) = (0.5+0.5-0.5-0.5)/4 = {g[0]:g} (classes are balanced)
dJ/dw = mean((p - y) x) = (0.5+1.0-1.5-2.0)/4 = {g[1]:g}
One step, eta=1: b={b1[0]:g}, w={b1[1]:g}; p = {np.round(p1, 6).tolist()}; J = {m.log_loss(x, t, b1):.10f}

| run | b | w | boundary -b/w | log-loss |
|---|---|---|---|---|
""" + "\n".join(sep) + """

The classes are perfectly separable, so making the weights larger always lowers the loss and no finite
maximum-likelihood estimate exists. The boundary -b/w is the stable quantity, so it is what to report.
""")
print((m.HERE / "partD_byhand.md").read_text())

# D2, D3
X, y, names = m.screen_data(); tr, te = m.split(len(y))
A, ya = X[tr], y[tr]
bn, it = m.irls(A, ya); target = m.log_loss(A, ya, bn)
print("IRLS", it, target); print(dict(zip(names, np.round(bn, 6))))
hist, lines = {}, []
for eta in [1e-1, 1e-4, 1e-6]:
    b, h, k, v = m.gradient_descent(A, ya, eta, kind="logistic", max_iter=30000)
    hist[f"raw eta={eta:g}"] = h
    lines.append(f"| {eta:g} | {v} ({k}) | {h[-1]:.8f} | {np.abs(b-bn).max():.4g} |")
Z, mu, sd = reglib.standardise(A)
bs, h, k, v = m.gradient_descent(Z, ya, 0.5, kind="logistic", tol=1e-10, norm=2)
bg = m.back_transform(bs, mu, sd)
line = f"standardised eta=0.5: {v} in {k} steps, log-loss {h[-1]:.8f}, max diff from IRLS {np.abs(bg-bn).max():.3g}"
print("\n".join(lines)); print(line)
hist["standardised eta=0.5"] = h
fig, ax = plt.subplots(figsize=(8, 5))
reglib.convergence_plot(ax, hist, target=target, ylabel="log-loss")
vizlib.save_fig(fig, m.HERE / "partD_convergence.png", "Synthetic screening_outcomes.csv, 1680 training rows (seed 9).")

# D4
OR = np.exp(bn)
pd.DataFrame(dict(column=names, beta=bn, odds_ratio=OR)).to_csv(m.HERE / "partD_coefficients.csv", index=False)
fam = OR[names.index("family_history")]
move = lambda p: fam * p / (1 - p) / (1 + fam * p / (1 - p))
sentences = "\n".join(f"- {n}: holding the other columns fixed, one unit higher goes with odds multiplied by {o:.5f}."
                      for n, o in zip(names[1:], OR[1:]))

# D5: oracle, comparison only
from sklearn.linear_model import LogisticRegression
sk = LogisticRegression(fit_intercept=False, C=1e12, max_iter=5000, tol=1e-10).fit(A, ya)
diff = np.abs(sk.coef_[0] - bn).max(); print("D5 max|sklearn - IRLS| =", diff)
with open(m.HERE / "partD_byhand.md", "a") as fh:
    fh.write(f"""
## D2, D3
| raw eta | verdict (steps) | log-loss | max diff |
|---|---|---|---|
""" + "\n".join(lines) + f"""

{line}
IRLS: {it} iterations, log-loss {target:.8f}.
Stopping rule for GD: length of the step < 1e-10. The brief quotes 1,055 steps; this rule stops at {k}.
Newton multiplies the gradient by the inverse curvature (X'WX), which rescales every direction, so column
units do not matter. The price is building and solving a p by p system each step (about n p^2 + p^3).
Gradient descent is preferable when p or n is very large.

## D4 odds ratios
{sentences}

Family history (OR {fam:.5f}): p=0.05 becomes {move(.05):.4f}; p=0.40 becomes {move(.40):.4f}.
The same odds ratio moves the two probabilities by different amounts.

## D5
max difference {diff:.2g}. sklearn adds an L2 penalty of strength 1/C, so C must be huge to switch it off.
""")
