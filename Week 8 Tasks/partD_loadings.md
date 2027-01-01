# Task D3: loadings (signs are arbitrary)

| PC | % variance | Five largest loadings | Name |
|---|---|---|---|
| PC1 | 17.9 | glucose_mgdl +0.41, bmi +0.38, trig_mgdl +0.36, hdl_mgdl -0.35, hba1c_pct +0.35 | cardiometabolic risk: sugar, fat, weight |
| PC2 | 14.0 | vitd_ngml +0.43, hb_gdl +0.43, platelets_k +0.42, ferritin_ngml +0.42, albumin_gdl +0.37 | blood, vitamin and protein status |
| PC3 | 12.2 | creatinine_mgdl +0.47, ast_u +0.46, alt_u +0.38, potassium_mmol +0.27, wbc_k +0.27 | liver and kidney marker load |
| PC4 | 8.6 | dbp_mmhg +0.59, sbp_mmhg +0.56, pulse_bpm +0.40, age_years +0.24, trig_mgdl -0.15 | blood pressure, pulse and age |

HDL loads opposite to the rest of PC1: higher HDL goes with a lower PC1 score.

**k = 4, by the elbow.** Drops between successive components are 4.0, 1.8, 3.6, 3.7, 0.6, 0.6 points; the curve flattens after PC4. The 95% rule gives k = 19 (80%: 12, 90%: 17), which removes only 5 columns. The cost of k = 4 is that 47% of variance is left out.

The names are interpretations of the loadings, not discovered diseases.
