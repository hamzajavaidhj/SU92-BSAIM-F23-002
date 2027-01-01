"""Task A: audit the design matrix before solving."""
import edalib, reglib, mylib as m

out = []
def say(*a):
    out.append(" ".join(str(x) for x in a)); print(out[-1])

d = m.load("clinic_costs")
y = d.annual_cost_pkr.to_numpy(float)
comp = ["cost_outpatient_pkr", "cost_inpatient_pkr", "cost_pharmacy_pkr"]
X1, _, n1 = m.cost_data(True)
X2, _, n2 = m.cost_data(False)
X3, n3 = reglib.design_matrix(d, comp, [], True, True)
for title, X, names in [("Matrix 1 honest", X1, n1), ("Matrix 2 all dummies", X2, n2), ("Matrix 3 components", X3, n3)]:
    say(title, m.audit_design(X, names))
say("Matrix 3 R2 =", f"{m.r2(y, X3 @ m.ols_qr(X3, y)):.10f}")
say("Dependent set:", reglib.dependent_sets(X2, n2))
say("edalib.twin_columns on the dummies:", edalib.twin_columns(
    d.assign(**{f"r_{r}": (d.region == r).astype(int) for r in ["East", "North", "South", "West"]}),
    cols=["r_East", "r_North", "r_South", "r_West"]))
b = m.ols_inv(X2, y)
say("inv(X'X) on Matrix 2 raises nothing; max|beta| =", f"{abs(b).max():.4g}", "R2 =", f"{m.r2(y, X2 @ b):.6f}")
sd = d[m.NUMERIC].std(ddof=0)
sd1 = d[m.NUMERIC].std()
say(f"income/bmi sd ratio (the brief's figure) {sd1.income_household_pkr/sd1.bmi:,.0f}x")
say(f"sd income {sd1.income_household_pkr:,.2f}  sd bmi {sd1.bmi:.4f}  widest/narrowest {sd1.max()/sd1.min():,.0f}x ({sd1.idxmax()} / {sd1.idxmin()})")
(m.HERE / "partA_audit.txt").write_text("\n".join(out) + "\n")
(m.HERE / "partA_rules.md").write_text("""# Task A: notes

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
""")
