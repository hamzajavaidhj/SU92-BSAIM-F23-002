"""Task E: the 'after' column, selection vs extraction, and the leakage demonstration."""
import numpy as np
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA
from sklearn.feature_selection import SelectKBest, VarianceThreshold, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import edalib
from common import HERE, NUM, CORE, load, filled

SEED = 0
df = load()
y = df.diagnosis.to_numpy()
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)

def score(cols, *steps):
    """Imputer, scaler and any reduction are all fitted inside each training fold."""
    pipe = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), *steps,
                         LogisticRegression(max_iter=5000))
    r = cross_validate(pipe, df[cols], y, cv=cv, scoring=["accuracy", "roc_auc"])
    return r["test_accuracy"].mean(), r["test_roc_auc"].mean()

base = max(y.mean(), 1 - y.mean())
rows = [("meds_dispensed alone (LEAK)", score(["meds_dispensed"])),
        ("24 core + meds_dispensed (LEAK)", score(CORE + ["meds_dispensed"])),
        ("24 core columns", score(CORE)),
        ("SelectKBest k=10", score(CORE, SelectKBest(f_classif, k=10))),
        ("LDA, 1 component", score(CORE, LDA(n_components=1)))]
rows += [(f"PCA k={k}", score(CORE, PCA(n_components=k))) for k in (2, 4, 6, 10, 19, 24)]
table = "| Model | Accuracy | AUC |\n|---|---|---|\n" + "".join(
    f"| {n} | {a:.4f} | {u:.4f} |\n" for n, (a, u) in rows)
print(f"baseline {base:.4f}\n{table}")

# Filters (descriptive look at what each rule does)
X = filled(df, NUM)
std_drop = int((~VarianceThreshold(.01).fit(StandardScaler().fit_transform(X)).get_support()).sum())
raw_drop = list(X.columns[~VarianceThreshold(.01).fit(df[NUM + ["consent_flag"]].fillna(X.median())).get_support()[:len(NUM)]])
vt = VarianceThreshold(.01).fit(df[NUM + ["consent_flag"]].fillna(X.median()))
raw_drop = [c for c, keep in zip(NUM + ["consent_flag"], vt.get_support()) if not keep]
corr = X.corr().abs()
partners = [c for c in NUM if (corr[c].drop(c) > .95).any()]
kept = [c for c, k in zip(NUM, SelectKBest(f_classif, k=10).fit(X, y).get_support()) if k]
print(std_drop, raw_drop, partners, kept)

# The memo's fourth claim: predicting a randomised column on 200 pilot rows
pilot = df[df.cohort == "pilot"]
arm = pilot.questionnaire_arm.to_numpy()
Xp = filled(pilot, NUM).to_numpy()
small = edalib.honest_vs_leaked(Xp, arm, k=10, interactions=True)
plain = edalib.honest_vs_leaked(Xp, arm, k=8, interactions=False)
full = edalib.honest_vs_leaked(filled(df, NUM).to_numpy(), df.questionnaire_arm.to_numpy(), k=10, interactions=True)
for r in (small, plain, full):
    print(r)

kept_core = [c for c, k in zip(CORE, SelectKBest(f_classif, k=10).fit(filled(df, CORE), y).get_support()) if k]

note = f"""# Task E note

Majority-class baseline for diagnosis: **{base:.4f}**. 5-fold stratified CV, seed {SEED}.

{table}
## E1. The column that must not be there
`meds_dispensed` is recorded after the clinician's decision, so it restates the answer. Alone it scores
{rows[0][1][0]:.4f}, above the whole 24-column panel ({rows[2][1][0]:.4f}). It is removed from every real model.
A screening model has to work before anyone is prescribed anything. The high AUC with this column
is dangerous because it looks like success and would fail at the point of screening.

## E2. Selection against extraction
- VarianceThreshold(0.01) drops {std_drop} standardised columns and {raw_drop} on raw data. It depends on units.
- Correlation filter |r| > 0.95 flags: {", ".join(partners)}.
- SelectKBest(k=10) on all rows (inspection only) keeps: {", ".join(kept)}. It keeps both glucose copies,
  because it scores one column at a time. The model scores above use the 24 core columns, with selection inside each fold.

**Recommendation:** use 10 selected measured columns (on the 24 core, all rows: {", ".join(kept_core)}). They score as well as all 24 and a clinician can act on them.
PCA with k=4 (elbow) is a good summary for exploring but loses some accuracy. LDA does it in one component because
it uses the labels to find the separating direction. Extraction would be preferable if the signal were spread
thinly over many correlated columns, so that no small subset held it.
No t-SNE plot is submitted, so no cluster or distance claim rests on one.

## E3. The 66% claim
Pilot (n={small['n']}): honest **{small['honest_mean']:.4f}**, leaked **{small['leaked_mean']:.4f}**,
gap **{small['gap']:+.4f}**, chance {small['chance']:.4f}.
Without interactions (k=8): honest {plain['honest_mean']:.4f}, leaked {plain['leaked_mean']:.4f}, gap {plain['gap']:+.4f}.
Full data (n={full['n']}): honest {full['honest_mean']:.4f}, leaked {full['leaked_mean']:.4f}, gap {full['gap']:+.4f}.

1. SelectKBest saw all 200 labels and picked the 10 of 496 columns that matched them best by luck. The rows later
   used for testing had already helped choose the columns, so the score is above chance by construction.
2. With more rows, chance correlations shrink (roughly as 1/√n), so the best noise columns are less convincing.
   Leakage is largest when the sample is small, which is when a good number is most tempting.
3. Look for any fit or fit_transform on the whole X or y before the CV split. The habit that prevents it:
   put every learned step in one Pipeline and pass the raw X to cross-validation.

The memo's conclusion is not supported: the honest score is at chance.

## My own Tasks A-D
All fills, scales, drops and PCA fits there used all 9,000 rows. For predicting diagnosis tomorrow, these must move
inside the pipeline: the HbA1c regression fill, median fills, standardisation, SelectKBest, PCA and LDA, and any
threshold learned from data. Fixed rules (spelling repair, code removal, range limits, date parsing) and the
de-duplication can stay outside. The statistics table, figures and descriptive PCA are fine as they are,
because they claim no out-of-sample performance. meds_dispensed is excluded for what it means, not by any fit.
"""
(HERE / "partE_note.md").write_text(note)
