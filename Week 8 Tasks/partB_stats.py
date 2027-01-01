"""Task B: statistics table, missingness mechanism, priced imputation."""
import pandas as pd
import edalib
from common import HERE, NUM, DERIVED, load

df = load()
cols = [c for c in NUM if c not in DERIVED + ["plate_well_noise", "machine_drift_units", "assay_counts_raw"]]

# Step 1: one line per column, with the average to quote
table = edalib.stat_table(df, cols)
table["advice"] = [edalib.centre_advice(df[c], c) for c in table.index]
# Judgement calls where the mechanical rule is not enough
notes = {
    "age_years": "Mode is 18 (the youngest eligible age), so do not quote the mode.",
    "glucose_mgdl": "Mode 55 looks like the analyser floor, not a typical patient; quote the mean.",
    "hba1c_pct": "Rule says mean, but only measured patients are in it: quote the audited 6.48, not 6.65.",
    "income_household_pkr": "Quote the median; the mean is 1.33 times larger.",
}
table["judgement"] = [notes.get(c, "Agree with the rule.") for c in table.index]
table.to_csv(HERE / "partB_stats.csv")
print(table.drop(columns=["advice", "judgement"]).to_string())

# Step 2: are the blanks random?
miss = edalib.missingness_report(df, against=NUM)
print(miss.to_string())
g = pd.cut(df.glucose_mgdl, [-1, 99.999, 125.999, 1e9], labels=["under 100", "100-125", "126+"])
by_g = df.hba1c_pct.isna().groupby(g, observed=True).agg(["size", "sum", "mean"])
by_g.columns = ["rows", "blank", "share_blank"]
print(by_g)
means = df.groupby(df.hba1c_pct.isna()).glucose_mgdl.mean()

# Same split on the file as filed (the TASKS.md checkpoint, true blanks only)
raw = pd.read_csv(HERE / "data" / "screening_panel.csv")
rg = pd.cut(raw.glucose_mgdl, [-1, 99.999, 125.999, 1e9], labels=["under 100", "100-125", "126+"])
raw_by_g = raw.hba1c_pct.isna().groupby(rg, observed=True).agg(["size", "sum", "mean"])
raw_by_g.columns = ["rows", "blank", "share_blank"]
print(raw_by_g)

# Step 3: price the fills
imp = edalib.imputation_effect(df, "hba1c_pct", "glucose_mgdl")
print(imp)

def md(t):
    t = t.reset_index()
    out = ["| " + " | ".join(map(str, t.columns)) + " |", "|" + "---|" * len(t.columns)]
    for row in t.itertuples(index=False):
        out.append("| " + " | ".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in row) + " |")
    return "\n".join(out)

reg = imp.loc["regression"]
text = f"""# Task B: the hole in hba1c_pct

## Missingness mechanism
{md(miss.set_index('column'))}

For hba1c_pct the blanks depend strongly on glucose:

On the cleaned 9,000 patients (blank or -1 code):

{md(by_g)}

As filed (9,300 rows, true blanks only):

{md(raw_by_g)}

Mean glucose is {means[False]:.1f} mg/dL where HbA1c is present and {means[True]:.1f} where it is blank.
Clinics ordered the test when glucose gave a reason to, so the untested patients are healthier
and the observed mean (6.65) is biased upward. The data cannot distinguish MAR from MNAR;
blanks explained by an observed column (glucose) are what makes regression filling defensible.

The other flags rest on 1 to 253 blanks (after impossible values were blanked) and mostly small d.
They are weak evidence, not proof of a mechanism. activity_score is consistent with MCAR,
which also does not prove it is MCAR.

## Imputation, priced
{md(imp)}

Audit: mean 6.48, sd 0.81.

**Choice: linear regression on glucose_mgdl.** It gives mean {reg['mean']:.3f} and sd {reg['sd']:.3f}.
Mean and median filling leave the bias (6.65) and cut the sd by about 15%.
**Assumption and cost:** the HbA1c-glucose line among tested patients also holds for untested ones.
The higher r ({reg['r']:.3f}) is an artefact, because filled points lie exactly on the line.
The filled column must not be used as evidence that HbA1c and glucose agree.
Figures in Part C use the unfilled values. For prediction, the fill must be fitted on training folds only.
"""
(HERE / "partB_imputation.md").write_text(text)
