# D1 by hand
p = [0.5, 0.5, 0.5, 0.5]; J = ln 2 = 0.6931471806
dJ/db = mean(p - y) = (0.5+0.5-0.5-0.5)/4 = 0 (classes are balanced)
dJ/dw = mean((p - y) x) = (0.5+1.0-1.5-2.0)/4 = -0.5
One step, eta=1: b=0, w=0.5; p = [0.622459, 0.731059, 0.817574, 0.880797]; J = 0.6539199902

| run | b | w | boundary -b/w | log-loss |
|---|---|---|---|---|
| GD 10 | -1.2394 | 0.6932 | 1.7878634 | 0.445 |
| GD 40 | -3.4839 | 1.5347 | 2.2700332 | 0.248 |
| GD 100 | -5.7191 | 2.3955 | 2.3874209 | 0.149 |
| GD 1000 | -14.3162 | 5.8005 | 2.4681045 | 0.0273 |
| IRLS 39 | -186.68 | 74.67 | 2.5000000 | 1.52e-17 |

The classes are perfectly separable, so making the weights larger always lowers the loss and no finite
maximum-likelihood estimate exists. The boundary -b/w is the stable quantity, so it is what to report.

## D2, D3
| raw eta | verdict (steps) | log-loss | max diff |
|---|---|---|---|
| 0.1 | stalled (30000) | 85.16440440 | 30.71 |
| 0.0001 | stalled (30000) | 0.32231559 | 10.84 |
| 1e-06 | stalled (30000) | 0.33158305 | 10.86 |

standardised eta=0.5: converged in 1059 steps, log-loss 0.28036271, max diff from IRLS 3.22e-08
IRLS: 9 iterations, log-loss 0.28036271.
Stopping rule for GD: length of the step < 1e-10. The brief quotes 1,055 steps; this rule stops at 1059.
Newton multiplies the gradient by the inverse curvature (X'WX), which rescales every direction, so column
units do not matter. The price is building and solving a p by p system each step (about n p^2 + p^3).
Gradient descent is preferable when p or n is very large.

## D4 odds ratios
- age_years: holding the other columns fixed, one unit higher goes with odds multiplied by 1.03717.
- bmi: holding the other columns fixed, one unit higher goes with odds multiplied by 1.07216.
- glucose_mgdl: holding the other columns fixed, one unit higher goes with odds multiplied by 1.03238.
- sbp_mmhg: holding the other columns fixed, one unit higher goes with odds multiplied by 1.01427.
- family_history: holding the other columns fixed, one unit higher goes with odds multiplied by 2.15976.
- smoker: holding the other columns fixed, one unit higher goes with odds multiplied by 1.57125.
- activity_hrs_week: holding the other columns fixed, one unit higher goes with odds multiplied by 0.84084.
- sex=M: holding the other columns fixed, one unit higher goes with odds multiplied by 1.26872.

Family history (OR 2.15976): p=0.05 becomes 0.1021; p=0.40 becomes 0.5901.
The same odds ratio moves the two probabilities by different amounts.

## D5
max difference 1.7e-05. sklearn adds an L2 penalty of strength 1/C, so C must be huge to switch it off.
