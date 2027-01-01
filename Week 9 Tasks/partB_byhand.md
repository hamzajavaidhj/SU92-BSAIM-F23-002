# B1 by hand (ols_six)

Sums: n=6, sum x1=0, sum x2=0, sum x1^2=4, sum x2^2=6, sum x1x2=0, so X'X = diag(6,4,6).
X'y = (sum y, sum x1*y, sum x2*y) = (300, 32, 18).
(X'X)^-1 = diag(1/6, 1/4, 1/6), so beta = (300/6, 32/4, 18/6) = (50, 8, 3).
Residuals e = [1.0, -1.0, -2.0, 2.0, 1.0, -1.0].
Sum e, sum x1*e, sum x2*e = [0.0, 0.0, 0.0]: they must be zero because the
normal equations are X'(y - Xb) = 0, one equation per column.
SSE=12, SST=322, SSR=310; R2 = 310/322 = 155/161 = 0.9627329193.
sigma^2 = 12/(6-3) = 4, sigma = 2.
se = sigma*sqrt(diag) = [0.816497, 1.0, 0.816497]; se(b1) = 2*sqrt(1/4) = 1; t(b1) = 8/1 = 8.000000.

X'X is diagonal, so x1 and x2 are orthogonal; y on x1 alone gives slope 8.000000.
On clinic_costs the predictors are correlated, so coefficients will change when columns are added.

## ols_five
Sxx=10, Sxy=100, so b1=10, b0=50-10*3=20. beta=[20.0, 10.0],
R2=0.9090909091, RMSE=4.472136, MAE=4.000000.

## B2 to B6
All five agree on the honest matrix. QR is still preferred: forming X'X squares cond(X) (2.5e6 to about 6e12).
On the singular matrix (see partB_solvers.csv) solve, QR and pinv can reach the same fitted values
because the projection of y onto the column space is unique even when beta is not. inv(X'X) does not
give a usable projection, so its R2 is negative (worse than predicting the mean). pinv returns the
minimum-norm solution, which is the defensible choice. Fix used: drop one dummy.

| eta (raw) | verdict | final J | max diff from QR |
|---|---|---|---|
| 0.1 | DIVERGED after 2 steps | 1.665e+48 | 5.495e+18 |
| 1e-06 | DIVERGED after 3 steps | 2.025e+38 | 6.06e+13 |
| 1e-12 | stalled after 20000 steps | 1.592e+08 | 8375 |
| 1e-14 | stalled after 20000 steps | 1.592e+08 | 8375 |

standardised eta=0.5: converged in 623 steps, J=3148538.29743937, QR J=3148538.29743937, max diff=1.09e-11
Stopping rule: max|step| < 1e-12. The brief quotes 617 steps; this rule stops at 623.
Back-transform: x~ = (x-mu)/sd, so b0~ + sum bj~ (xj-muj)/sdj gives bj = bj~/sdj and b0 = b0~ - sum bj~ muj/sdj.
What was unsuitable was the column scaling, not the data (the Week 8 lesson: scale before anything sensitive to variance).
Path: it shows the direction of travel and the shape of the cost bowl, which a loss curve hides.
sklearn comparison: max difference 3.7e-10.
