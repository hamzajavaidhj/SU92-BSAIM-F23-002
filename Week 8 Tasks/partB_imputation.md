# Task B: the hole in hba1c_pct

## Missingness mechanism
| column | missing | missing_pct | depends_most_on | d | mechanism |
|---|---|---|---|---|---|
| hba1c_pct | 2555 | 28.3900 | glucose_mgdl | -0.8840 | not MCAR |
| activity_score | 430 | 4.7800 | crp_mgl | 0.1220 | consistent with MCAR |
| bmi | 253 | 2.8100 | hdl_mgdl | 0.2380 | not MCAR |
| albumin_gdl | 150 | 1.6700 | creatinine_mgdl | -0.2210 | not MCAR |
| vitd_ngml | 110 | 1.2200 | hb_gdl | -0.2190 | not MCAR |
| ferritin_ngml | 70 | 0.7800 | chol_total_mgdl | 0.2560 | not MCAR |
| sbp_mmhg | 60 | 0.6700 | hb_gdl | -0.3250 | not MCAR |
| age_years | 57 | 0.6300 | crp_mgl | 0.3060 | not MCAR |
| dbp_mmhg | 48 | 0.5300 | hb_gdl | -0.4090 | not MCAR |
| hdl_mgdl | 1 | 0.0100 |  | 0.0000 | consistent with MCAR |

For hba1c_pct the blanks depend strongly on glucose:

On the cleaned 9,000 patients (blank or -1 code):

| glucose_mgdl | rows | blank | share_blank |
|---|---|---|---|
| under 100 | 3959 | 1951 | 0.4928 |
| 100-125 | 3269 | 496 | 0.1517 |
| 126+ | 1772 | 108 | 0.0609 |

As filed (9,300 rows, true blanks only):

| glucose_mgdl | rows | blank | share_blank |
|---|---|---|---|
| under 100 | 4088 | 1896 | 0.4638 |
| 100-125 | 3385 | 428 | 0.1264 |
| 126+ | 1827 | 57 | 0.0312 |

Mean glucose is 110.1 mg/dL where HbA1c is present and 90.3 where it is blank.
Clinics ordered the test when glucose gave a reason to, so the untested patients are healthier
and the observed mean (6.65) is biased upward. The data cannot distinguish MAR from MNAR;
blanks explained by an observed column (glucose) are what makes regression filling defensible.

The other flags rest on 1 to 253 blanks (after impossible values were blanked) and mostly small d.
They are weak evidence, not proof of a mechanism. activity_score is consistent with MCAR,
which also does not prove it is MCAR.

## Imputation, priced
| strategy | n_used | mean | sd | r | sd_vs_complete | r_vs_complete |
|---|---|---|---|---|---|---|
| complete-case | 6445 | 6.6501 | 0.7964 | 0.9085 | 1.0000 | 1.0000 |
| mean | 9000 | 6.6501 | 0.6739 | 0.7576 | 0.8462 | 0.8339 |
| median | 9000 | 6.6529 | 0.6739 | 0.7552 | 0.8462 | 0.8313 |
| regression | 9000 | 6.4854 | 0.7864 | 0.9337 | 0.9874 | 1.0277 |

Audit: mean 6.48, sd 0.81.

**Choice: linear regression on glucose_mgdl.** It gives mean 6.485 and sd 0.786.
Mean and median filling leave the bias (6.65) and cut the sd by about 15%.
**Assumption and cost:** the HbA1c-glucose line among tested patients also holds for untested ones.
The higher r (0.934) is an artefact, because filled points lie exactly on the line.
The filled column must not be used as evidence that HbA1c and glucose agree.
Figures in Part C use the unfilled values. For prediction, the fill must be fitted on training folds only.
