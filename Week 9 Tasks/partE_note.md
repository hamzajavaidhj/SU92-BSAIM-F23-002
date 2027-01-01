# Task E

Test prevalence 0.076389. Predicting "clear" for everyone is 0.923611 accurate.
At t=0.50: TP/FN/FP/TN = 1/54/5/660, accuracy 0.918056,
precision 0.166667, recall 0.018182, F1 0.032787, specificity 0.992481.

The memo's 91.8% mostly described how rare diagnosis is. Doing nothing scores 92.4%.
0.50 was a default choice, not a justified one.

## Threshold sweep (test)
```
   t  TP  FN  FP  TN  precision   recall       f1  specificity  accuracy  cost_pkr
0.02  54   1 580  85   0.085174 0.981818 0.156749     0.127820  0.193056   2500000
0.05  50   5 392 273   0.113122 0.909091 0.201207     0.410526  0.448611   2468000
0.10  37  18 195 470   0.159483 0.672727 0.257840     0.706767  0.704167   4020000
0.15  22  33 115 550   0.160584 0.400000 0.229167     0.827068  0.794444   6400000
0.20  14  41  65 600   0.177215 0.254545 0.208955     0.902256  0.852778   7640000
0.30   8  47  22 643   0.266667 0.145455 0.188235     0.966917  0.904167   8548000
0.50   1  54   5 660   0.166667 0.018182 0.032787     0.992481  0.918056   9740000
0.70   0  55   0 665   0.000000 0.000000 0.000000     1.000000  0.923611   9900000
0.90   0  55   0 665   0.000000 0.000000 0.000000     1.000000  0.923611   9900000
```

## ROC and AUC
Hand check: 16 of 25 pairs, AUC 0.64. All rows: trapezoid 0.73834586, pairs 0.73834586,
sklearn 0.73834586. Each ROC step adds width (a share of negatives) times height (share of positives ranked
above them), so summing the areas is counting concordant pairs; ties give the half-areas.
Calibration shows whether a predicted 0.2 happens about 20% of the time; ROC only shows ranking.

## Threshold from costs
Chosen on training rows: t=0.015 (FP PKR 4,000, FN PKR 180,000). On test: recall 1.000,
precision 0.082 (prevalence 0.0764), cost PKR 2,472,000 against PKR 9,740,000 at 0.50.
A miss costs 45 times a confirmatory test, so a low threshold is justified; check that the clinic can handle
673 follow-ups per 720 screened.

## The leak
With meds_dispensed: accuracy 0.966667, F1 0.796610, AUC 0.968530 (prevalence 0.0764),
beta +6.42007, odds ratio 614.05. Without the dictionary I would ask when the value is recorded and
question its implausibly large coefficient. Deployed, the model would need a value that does not exist yet.
