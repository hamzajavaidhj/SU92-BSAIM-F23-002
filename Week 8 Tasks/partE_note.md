# Task E note

Majority-class baseline for diagnosis: **0.7410**. 5-fold stratified CV, seed 0.

| Model | Accuracy | AUC |
|---|---|---|
| meds_dispensed alone (LEAK) | 0.9686 | 0.9689 |
| 24 core + meds_dispensed (LEAK) | 0.9753 | 0.9938 |
| 24 core columns | 0.8706 | 0.9260 |
| SelectKBest k=10 | 0.8709 | 0.9264 |
| LDA, 1 component | 0.8703 | 0.9242 |
| PCA k=2 | 0.8363 | 0.8855 |
| PCA k=4 | 0.8539 | 0.9053 |
| PCA k=6 | 0.8613 | 0.9178 |
| PCA k=10 | 0.8657 | 0.9183 |
| PCA k=19 | 0.8684 | 0.9226 |
| PCA k=24 | 0.8708 | 0.9260 |

## E1. The column that must not be there
`meds_dispensed` is recorded after the clinician's decision, so it restates the answer. Alone it scores
0.9686, above the whole 24-column panel (0.8706). It is removed from every real model.
A screening model has to work before anyone is prescribed anything. The high AUC with this column
is dangerous because it looks like success and would fail at the point of screening.

## E2. Selection against extraction
- VarianceThreshold(0.01) drops 0 standardised columns and ['consent_flag'] on raw data. It depends on units.
- Correlation filter |r| > 0.95 flags: glucose_mgdl, glucose_mmol, chol_total_mgdl, ldl_calc_mgdl.
- SelectKBest(k=10) on all rows (inspection only) keeps: age_years, bmi, sbp_mmhg, dbp_mmhg, glucose_mgdl, glucose_mmol, hba1c_pct, hdl_mgdl, trig_mgdl, crp_mgl. It keeps both glucose copies,
  because it scores one column at a time. The model scores above use the 24 core columns, with selection inside each fold.

**Recommendation:** use 10 selected measured columns (on the 24 core, all rows: age_years, bmi, sbp_mmhg, dbp_mmhg, glucose_mgdl, hba1c_pct, hdl_mgdl, trig_mgdl, alt_u, crp_mgl). They score as well as all 24 and a clinician can act on them.
PCA with k=4 (elbow) is a good summary for exploring but loses some accuracy. LDA does it in one component because
it uses the labels to find the separating direction. Extraction would be preferable if the signal were spread
thinly over many correlated columns, so that no small subset held it.
No t-SNE plot is submitted, so no cluster or distance claim rests on one.

## E3. The 66% claim
Pilot (n=200): honest **0.5285**, leaked **0.6595**,
gap **+0.1310**, chance 0.5250.
Without interactions (k=8): honest 0.4855, leaked 0.5565, gap +0.0710.
Full data (n=9000): honest 0.4951, leaked 0.5238, gap +0.0286.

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
