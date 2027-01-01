"""Checks mylib against published checkpoints. Run: python3 test_mylib.py"""
import sys
import numpy as np
import mylib as m

bad = 0
def check(label, got, want, tol):
    global bad
    ok = np.allclose(got, want, rtol=0, atol=tol); bad += not ok
    print("PASS" if ok else "FAIL", label, got)

d = m.load("ols_six"); X = np.c_[np.ones(6), d.x1_staff_delta, d.x2_shift_delta]; y = d.y_throughput.to_numpy(float)
for name, fn in m.SOLVERS.items():
    check(f"ols_six {name}", fn(X, y), [50, 8, 3], 1e-9)
check("ols_six R2", m.r2(y, X @ m.ols_qr(X, y)), 155/161, 1e-12)
check("ols_six se", m.std_errors(X, y, m.ols_qr(X, y)), [0.816497, 1, 0.816497], 1e-6)
X, y, n = m.cost_data(); tr, te = m.split(len(y))
check("split", [len(tr), len(te)], [979, 421], 0)
b = m.ols_qr(X[tr], y[tr])
check("honest train/test R2", [m.r2(y[tr], X[tr] @ b), m.r2(y[te], X[te] @ b)], [0.827416, 0.835934], 1e-6)
check("honest test RMSE", m.rmse(y[te], X[te] @ b), 2535.87, 0.01)
X, y, n = m.screen_data(); tr, te = m.split(len(y))
b, _ = m.irls(X[tr], y[tr]); p = m.sigmoid(X[te] @ b)
check("log-loss", m.log_loss(X[tr], y[tr], b), 0.28036271, 1e-8)
check("confusion", m.confusion(y[te], p), [1, 54, 5, 660], 0)
f, t, _ = m.roc_curve(y[te], p)
c, k = m.concordant(y[te], p)
check("AUC trapezoid, pairs", [m.auc_trapezoid(f, t), c / k], [0.73834586] * 2, 1e-8)
print("failures:", bad); sys.exit(bool(bad))
