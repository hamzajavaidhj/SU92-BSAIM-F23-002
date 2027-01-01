# Task D1: PCA by hand on five patients

Data (pca_five.csv), in file order. BMI deviations from mean 28 are -4, -2, 0, 2, 4.
SBP deviations from mean 126 are -8, 0, -4, 4, 8.

**Step 1: centre and spread.**
mean(bmi) = 28, sum of squared deviations = 16+4+0+4+16 = 40, var = 40/4 = 10, sd = √10 = 3.162278.
mean(sbp) = 126, sum = 64+0+16+16+64 = 160, var = 160/4 = 40, sd = √40 = 6.324555.

**Step 2: standardise, z = (x - mean)/sd.**
z(bmi) = -1.26491, -0.63246, 0, 0.63246, 1.26491
z(sbp) = -1.26491, 0, -0.63246, 0.63246, 1.26491

**Step 3: covariance matrix S = Z'Z/(n-1).**
var(z) = 1 for both. Σ(d_bmi × d_sbp) = 32+0+0+8+32 = 72, cov = (72/4)/(√10·√40) = 18/20 = 0.9.
S = [[1, 0.9], [0.9, 1]]

**Step 4: characteristic equation.** det(S - λI) = (1-λ)² - 0.81 = 0

**Step 5: expand.** λ² - 2λ + 0.19 = 0

**Step 6: solve.** λ = (2 ± √(4 - 0.76))/2 = (2 ± 1.8)/2, so λ1 = 1.9 and λ2 = 0.1.

**Step 7: eigenvectors.**
λ1: (1-1.9)a + 0.9b = 0 gives a = b, so w1 = (0.707107, 0.707107).
λ2: (1-0.1)a + 0.9b = 0 gives a = -b, so w2 = (-0.707107, 0.707107).

**Step 8: perpendicular?** w1·w2 = -0.5 + 0.5 = 0. It had to be: S is symmetric, and eigenvectors of
a symmetric matrix with different eigenvalues are orthogonal.

**Step 9: scores.** PC1 = (z_bmi + z_sbp)/√2, PC2 = (z_sbp - z_bmi)/√2
PC1 = -1.78885, -0.44721, -0.44721, 0.89443, 1.78885
PC2 = 0, 0.44721, -0.44721, 0, 0

**Step 10: explained variance.** 1.9/2 = 0.95 and 0.1/2 = 0.05.
Check: var(PC1) = (3.2+0.2+0.2+0.8+3.2)/4 = 1.9. var(PC2) = (0+0.2+0.2+0+0)/4 = 0.1.

**Why λ1 + λ2 = 2:** the sum of eigenvalues equals the trace of S. Each standardised column has
variance 1, so the trace equals the number of columns.

**Covariance and correlation:** they are the same matrix when every column has sd 1 (with the same ddof).
Without step 2, S = [[10, 18], [18, 40]], and SBP would dominate PC1 because its variance is larger.
