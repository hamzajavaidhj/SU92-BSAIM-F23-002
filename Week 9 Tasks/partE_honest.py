"""Task E: classification metrics, ROC/AUC, cost threshold, the leaked column."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import reglib, vizlib, mylib as m

NOTE = "Synthetic screening_outcomes.csv; 720 test rows (seed 9); prevalence 0.0764."
X, y, names = m.screen_data(); tr, te = m.split(len(y))
b, _ = m.irls(X[tr], y[tr])
p, yt, ptr = m.sigmoid(X[te] @ b), y[te], m.sigmoid(X[tr] @ b)

def row(yy, pp, t):
    c = m.confusion(yy, pp, t)
    return dict(t=t, TP=c[0], FN=c[1], FP=c[2], TN=c[3], precision=m.precision(*c), recall=m.recall(*c),
                f1=m.f1(*c), specificity=m.specificity(*c), accuracy=m.accuracy(*c),
                cost_pkr=4000 * c[2] + 180000 * c[1])

base = 1 - yt.mean()
r50 = row(yt, p, .5); print("prevalence", yt.mean(), "do-nothing", base, "\n", r50)
table = pd.DataFrame([row(yt, p, t) for t in [.02, .05, .10, .15, .20, .30, .50, .70, .90]]); print(table.to_string())

# E2 hand check
d = m.load("screening_outcomes")
ids = "Q00005 Q01578 Q00204 Q00841 Q00444 Q00678 Q00484 Q00250 Q00641 Q01644".split()
idx = [int(np.flatnonzero(d.patient_id == i)[0]) for i in ids]
conc10, n10 = m.concordant(y[idx], m.sigmoid(X[idx] @ b))
fpr, tpr, ts = m.roc_curve(yt, p)
conc, pairs = m.concordant(yt, p)
auc = m.auc_trapezoid(fpr, tpr)
from sklearn.metrics import roc_auc_score  # comparison only, as Task E2 requests
sk = roc_auc_score(yt, p)
print(f"hand {conc10:g}/{n10}; thresholds {len(ts)}; AUC {auc:.8f} {conc/pairs:.8f} {sk:.8f}")

# E3: threshold chosen on TRAIN, then reported on test
grid = np.arange(0.005, 0.901, 0.005)
best = float(grid[np.argmin([row(y[tr], ptr, t)["cost_pkr"] for t in grid])])
rb = row(yt, p, best)
sweep = [row(yt, p, t) for t in grid]
best_f1 = max(sweep, key=lambda r: r["f1"])
print("chosen", best, rb, "\nbest test F1", best_f1["t"], best_f1["f1"])

# leak
XL, _, nl = m.screen_data(["meds_dispensed"])
bl, _ = m.irls(XL[tr], y[tr]); pl = m.sigmoid(XL[te] @ bl)
rl = row(yt, pl, .5); f2, t2, _ = m.roc_curve(yt, pl); aucl = m.auc_trapezoid(f2, t2)
bm = bl[nl.index("meds_dispensed")]
print("leak", rl["accuracy"], rl["f1"], aucl, bm, np.exp(bm))

fig, ax = plt.subplots(figsize=(5, 4.5)); reglib.confusion_plot(ax, r50["TP"], r50["FN"], r50["FP"], r50["TN"])
vizlib.save_fig(fig, m.HERE / "partE_confusion.png", "Actual on rows (positive on top), predicted on columns; t=0.50.\n" + NOTE)
fig, ax = plt.subplots(figsize=(6, 5)); reglib.roc_plot(ax, fpr, tpr, auc, points=False)
vizlib.save_fig(fig, m.HERE / "partE_roc.png", NOTE)
prec = [m.precision(*m.confusion(yt, p, t)) for t in ts[1:]]
fig, ax = plt.subplots(figsize=(6, 5)); reglib.pr_plot(ax, tpr[1:], prec, baseline=yt.mean())
vizlib.save_fig(fig, m.HERE / "partE_pr.png", NOTE)
fig, ax = plt.subplots(figsize=(6, 5)); reglib.calibration_plot(ax, p, yt, bins=10)
vizlib.save_fig(fig, m.HERE / "partE_calibration.png", "10 equal-count bins. " + NOTE)
fig, ax = plt.subplots(figsize=(8, 5))
reglib.threshold_plot(ax, grid, {k: [r[k] for r in sweep] for k in ["precision", "recall", "f1", "accuracy"]}, chosen=best)
vizlib.save_fig(fig, m.HERE / "partE_threshold.png", f"Marked t={best:.3f}: lowest PKR cost on training rows. " + NOTE)

(m.HERE / "partE_note.md").write_text(f"""# Task E

Test prevalence {yt.mean():.6f}. Predicting "clear" for everyone is {base:.6f} accurate.
At t=0.50: TP/FN/FP/TN = {r50['TP']}/{r50['FN']}/{r50['FP']}/{r50['TN']}, accuracy {r50['accuracy']:.6f},
precision {r50['precision']:.6f}, recall {r50['recall']:.6f}, F1 {r50['f1']:.6f}, specificity {r50['specificity']:.6f}.

The memo's 91.8% mostly described how rare diagnosis is. Doing nothing scores {base:.1%}.
0.50 was a default choice, not a justified one.

## Threshold sweep (test)
```
{table.to_string(index=False)}
```

## ROC and AUC
Hand check: {conc10:g} of {n10} pairs, AUC {conc10/n10:.2f}. All rows: trapezoid {auc:.8f}, pairs {conc/pairs:.8f},
sklearn {sk:.8f}. Each ROC step adds width (a share of negatives) times height (share of positives ranked
above them), so summing the areas is counting concordant pairs; ties give the half-areas.
Calibration shows whether a predicted 0.2 happens about 20% of the time; ROC only shows ranking.

## Threshold from costs
Chosen on training rows: t={best:.3f} (FP PKR 4,000, FN PKR 180,000). On test: recall {rb['recall']:.3f},
precision {rb['precision']:.3f} (prevalence {yt.mean():.4f}), cost PKR {rb['cost_pkr']:,} against PKR {r50['cost_pkr']:,} at 0.50.
A miss costs 45 times a confirmatory test, so a low threshold is justified; check that the clinic can handle
{rb['TP'] + rb['FP']} follow-ups per 720 screened.

## The leak
With meds_dispensed: accuracy {rl['accuracy']:.6f}, F1 {rl['f1']:.6f}, AUC {aucl:.6f} (prevalence {yt.mean():.4f}),
beta {bm:+.5f}, odds ratio {np.exp(bm):.2f}. Without the dictionary I would ask when the value is recorded and
question its implausibly large coefficient. Deployed, the model would need a value that does not exist yet.
""")
