# Bonus F1: ridge
For any lambda > 0, X'X + lambda I is positive definite, so the solution is unique.
As lambda goes to 0, ridge tends to the minimum-norm solution, which is what pinv returns
(max difference at lambda=1e-8: 0.00239).
Every column including the intercept is penalised, following the formula in the brief; columns are not
standardised, so the penalty depends on units.
5-fold CV on training rows chose lambda=1e-08; test RMSE 2,535.87. That is the smallest value tried,
so regularisation gives no predictive gain here; its benefit is a unique, stable solution.
