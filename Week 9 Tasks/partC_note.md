# Task C

R2 cannot fall when a column is added to a least-squares fit on the same rows; adjusted R2 charges for each column.

The memo's model contains cost_outpatient_pkr, which is part of annual cost. It needs the bill to
predict the bill, so it cannot tell the Ministry what is associated with cost beforehand.

So "R2 went up when we added a feature" is not evidence that the feature is useful: pure noise does it too.
(The noise columns here are my own seeded draw, so values for 1-5 columns differ slightly from the brief's.)

Sign flip: simple +1,711.87 (R2 0.484902); with severity -572.65 (R2 0.803884);
severity +2,837.24; r = +0.854553. Ministry: the pooled slope mostly reflects that sicker patients
visit more. At similar severity, more visits go with lower cost. This is observational, so it does not show
what cutting visits would do; acting on the memo risked removing care from the sickest patients.

Bands cover severity 1-10; 15 patients below 1 are outside them (all stay in the deciles).

Residuals (partC_residuals.png): no clear curvature or funnel, and the QQ plot is close to a straight line. That supports the linear form but does not make the coefficients causal.

Columns with |t| < 1: chronic_conditions, region=North, region=South, region=West. I would drop the region dummies as a group (three columns),
since none is distinguishable from the reference region. |t| < 1 for chronic_conditions does not prove
it is clinically irrelevant: its information overlaps with severity and the data cannot separate them well.
Coefficients above are from the 979 training rows.
