"""Week 9: my own solvers and metrics. numpy only, no sklearn."""
from pathlib import Path
import numpy as np
import pandas as pd
import reglib

SEED = 9
HERE = Path(__file__).resolve().parent
NUMERIC = ["age_years", "bmi", "severity_index", "chronic_conditions", "visits_year",
           "days_inpatient", "distance_km", "insured", "income_household_pkr"]
CLINICAL = ["age_years", "bmi", "glucose_mgdl", "sbp_mmhg", "family_history",
            "smoker", "activity_hrs_week"]

def load(name):
    """Read data/<name>.csv. Assumes data/ sits beside this file."""
    return pd.read_csv(HERE / "data" / f"{name}.csv")

def split(n):
    """Published 70/30 split with SEED. Returns (train_index, test_index)."""
    perm = np.random.default_rng(SEED).permutation(n)
    k = int(0.70 * n)
    return perm[:k], perm[k:]

def cost_data(drop_first=True):
    """Honest cost matrix X, target y, column names (all rows)."""
    d = load("clinic_costs")
    X, names = reglib.design_matrix(d, NUMERIC, ["region"], True, drop_first)
    return X, d["annual_cost_pkr"].to_numpy(float), names

def screen_data(extra=()):
    """Screening matrix X, 0/1 target y, names. `extra` adds columns."""
    d = load("screening_outcomes")
    X, names = reglib.design_matrix(d, CLINICAL + list(extra), ["sex"], True, True)
    return X, d["diagnosis"].to_numpy(float), names

def audit_design(X, names):
    """Shape, rank, conditioning, constant and NaN columns. Non-finite cells are reported, not dropped."""
    n, p = X.shape
    nan = [names[j] for j in range(p) if not np.isfinite(X[:, j]).all()]
    const = [names[j] for j in range(p) if np.ptp(X[:, j]) == 0]
    out = dict(n=n, p=p, nan_columns=nan, constant_columns=const)
    if not nan:
        s = np.linalg.svd(X, compute_uv=False)
        rank = int(np.linalg.matrix_rank(X))
        cond = s[0] / s[-1] if s[-1] > 0 else np.inf
        out.update(rank=rank, deficiency=p - rank, cond_X=cond, cond_XtX=cond ** 2,
                   digits_lost_XtX=min(16.0, 2 * np.log10(cond)))
    return out

# ---------- linear solvers ----------
def ols_inv(X, y):
    """Normal equations with an explicit inverse. Demonstration only; assumes full rank."""
    return np.linalg.inv(X.T @ X) @ X.T @ y

def ols_solve(X, y):
    """Normal equations with a linear solve. Squares the condition number."""
    return np.linalg.solve(X.T @ X, X.T @ y)

def _forward(L, b):
    """Solve lower-triangular L z = b."""
    z = np.zeros_like(b, dtype=float)
    for i in range(len(b)):
        z[i] = (b[i] - L[i, :i] @ z[:i]) / L[i, i]
    return z

def _back(U, b):
    """Solve upper-triangular U z = b."""
    z = np.zeros_like(b, dtype=float)
    for i in range(len(b) - 1, -1, -1):
        z[i] = (b[i] - U[i, i + 1:] @ z[i + 1:]) / U[i, i]
    return z

def ols_cholesky(X, y):
    """X'X = LL', two triangular solves. Assumes X'X positive definite."""
    L = np.linalg.cholesky(X.T @ X)
    return _back(L.T, _forward(L, X.T @ y))

def ols_qr(X, y):
    """X = QR then R b = Q'y. Assumes full column rank."""
    Q, R = np.linalg.qr(X)
    return _back(R, Q.T @ y)

def ols_svd(X, y):
    """Pseudo-inverse via SVD: minimum-norm least squares, safe when rank deficient."""
    U, s, Vt = np.linalg.svd(X, full_matrices=False)
    keep = s > s[0] * max(X.shape) * np.finfo(float).eps
    return Vt[keep].T @ ((U[:, keep].T @ y) / s[keep])

SOLVERS = {"inv": ols_inv, "solve": ols_solve, "cholesky": ols_cholesky,
           "qr": ols_qr, "svd": ols_svd}

def ridge(X, y, lam):
    """(X'X + lam I)^-1 X'y computed through the SVD. Penalises every column, intercept included."""
    U, s, Vt = np.linalg.svd(X, full_matrices=False)
    return Vt.T @ (s / (s ** 2 + lam) * (U.T @ y))

def back_transform(bs, mu, sd):
    """Standardised coefficients to original units. Assumes column 0 is the intercept."""
    b = bs / sd
    b[0] = bs[0] - np.sum(bs[1:] * mu[1:] / sd[1:])
    return b

def cost_linear(X, y, b):
    """J = (1/2n) sum of squared residuals."""
    r = y - X @ b
    return float(r @ r) / (2 * len(y))

def sigmoid(z):
    """Logistic function, clipped to avoid overflow."""
    return 1 / (1 + np.exp(-np.clip(z, -500, 500)))

def log_loss(X, y, b):
    """Mean negative log-likelihood, computed without log(0)."""
    z = X @ b
    return float(np.mean(np.logaddexp(0, z) - y * z))

def gradient_descent(X, y, eta, kind="linear", tol=1e-12, norm=np.inf,
                     max_iter=20000, path=False):
    """
    Batch gradient descent from zero. Stops when norm(step) < tol ("converged"),
    when J is not finite or > 1e30 ("DIVERGED"), or at max_iter ("stalled").
    Returns (beta, history, n_iter, verdict[, betas]).
    """
    cost = cost_linear if kind == "linear" else log_loss
    b = np.zeros(X.shape[1])
    hist, betas, verdict = [cost(X, y, b)], [b.copy()], "stalled"
    for k in range(1, max_iter + 1):
        pred = X @ b if kind == "linear" else sigmoid(X @ b)
        step = eta * (X.T @ (y - pred)) / len(y)
        b = b + step
        hist.append(cost(X, y, b))
        if path:
            betas.append(b.copy())
        if not np.isfinite(hist[-1]) or hist[-1] > 1e30:
            verdict = "DIVERGED"
            break
        if np.linalg.norm(step, norm) < tol:
            verdict = "converged"
            break
    return (b, hist, k, verdict, np.array(betas)) if path else (b, hist, k, verdict)

def irls(X, y, tol=1e-14, max_iter=100):
    """
    Newton-Raphson for logistic regression using solve(). Stops when
    max|step| < tol. On separable data there is no MLE and this runs to max_iter.
    """
    b = np.zeros(X.shape[1])
    for k in range(1, max_iter + 1):
        p = sigmoid(X @ b)
        H = X.T @ (X * (p * (1 - p))[:, None])
        try:
            step = np.linalg.solve(H, X.T @ (y - p))
        except np.linalg.LinAlgError:
            break
        b = b + step
        if np.max(np.abs(step)) < tol:
            break
    return b, k

# ---------- regression metrics ----------
def r2(y, yhat):
    """1 - SSE/SST. Negative means worse than predicting the mean."""
    return 1 - np.sum((y - yhat) ** 2) / np.sum((y - np.mean(y)) ** 2)

def adj_r2(y, yhat, p):
    """Adjusted R2; p counts all columns including the intercept."""
    n = len(y)
    return 1 - (1 - r2(y, yhat)) * (n - 1) / (n - p)

def rmse(y, yhat):
    """Root mean squared error."""
    return float(np.sqrt(np.mean((y - yhat) ** 2)))

def mae(y, yhat):
    """Mean absolute error."""
    return float(np.mean(np.abs(y - yhat)))

def mape(y, yhat):
    """Mean absolute percentage error in percent. Assumes no zero targets."""
    return float(np.mean(np.abs((y - yhat) / y)) * 100)

def rse(y, yhat, p):
    """Residual standard error sqrt(SSE/(n-p))."""
    return float(np.sqrt(np.sum((y - yhat) ** 2) / (len(y) - p)))

def std_errors(X, y, b):
    """sqrt(diag(sigma2 (X'X)^-1)) via QR. Assumes full rank."""
    R = np.linalg.qr(X, mode="r")
    Ri = np.linalg.solve(R, np.eye(len(b)))
    return rse(y, X @ b, len(b)) * np.sqrt(np.sum(Ri ** 2, axis=1))

# ---------- classification metrics ----------
def confusion(y, p, t=0.5):
    """(TP, FN, FP, TN); positive when p >= t."""
    h, y = p >= t, y == 1
    return (int(np.sum(h & y)), int(np.sum(~h & y)),
            int(np.sum(h & ~y)), int(np.sum(~h & ~y)))

def _div(a, b):
    """a/b, defined as 0 when b is 0."""
    return a / b if b else 0.0

def accuracy(tp, fn, fp, tn):
    """Share of all rows classed correctly."""
    return _div(tp + tn, tp + fn + fp + tn)

def precision(tp, fn, fp, tn):
    """TP over predicted positives."""
    return _div(tp, tp + fp)

def recall(tp, fn, fp, tn):
    """TP over actual positives."""
    return _div(tp, tp + fn)

def specificity(tp, fn, fp, tn):
    """TN over actual negatives."""
    return _div(tn, tn + fp)

def f1(tp, fn, fp, tn):
    """Harmonic mean of precision and recall."""
    return _div(2 * tp, 2 * tp + fp + fn)

def roc_curve(y, p):
    """(fpr, tpr, thresholds) over every distinct score plus infinity."""
    ts = np.r_[np.inf, np.unique(p)[::-1]]
    c = np.array([confusion(y, p, t) for t in ts])
    return c[:, 2] / np.sum(y == 0), c[:, 0] / np.sum(y == 1), ts

def auc_trapezoid(fpr, tpr):
    """Area under the ROC points by the trapezoid rule."""
    return float(np.sum(np.diff(fpr) * (tpr[1:] + tpr[:-1]) / 2))

def concordant(y, p):
    """(concordant pairs, total pairs); a tie counts one half."""
    d = p[y == 1][:, None] - p[y == 0][None, :]
    return float(np.sum(d > 0) + 0.5 * np.sum(d == 0)), d.size
