# Task A: notes

## Dummy trap
intercept - region=East - region=North - region=South - region=West = 0

`np.linalg.inv(X.T @ X)` does not raise. Floating-point rounding leaves the smallest pivot tiny
but not exactly zero, so LAPACK sees a matrix it can factor and returns huge, meaningless entries.
A pairwise correlation check misses this because no two dummies are strongly correlated. The SVD
null space finds it. (In this run `twin_columns` found no pairs, but its separate `dependent` check did
flag the four dummies.) The exact inv() garbage values depend on the machine's linear algebra library. Fix used: drop one dummy (East becomes the reference level).

## What may enter X
1. No column that is a part of the target (the three cost components).
2. No column that is an exact or near-exact combination of other columns in X; check rank first.
3. No column recorded after the target (`meds_dispensed`).
4. If `kind` is not documented, ask when and how the value is recorded. It enters only if it exists
   at the moment of prediction; an implausibly strong fit is a reason to investigate, not to celebrate.
