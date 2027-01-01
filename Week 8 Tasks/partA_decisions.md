# Task A decisions

| What | How detected | Rule applied | Rows/columns |
|---|---|---|---|
| Register codes mis-typed (d13, D 20) | value_counts / join misses | strip spaces, upper-case | 2 |
| Register row that is not a district (D00, capital territory) | read the 25 rows; 24 polygons | drop: no polygon, not one of D01-D24 | 1 |
| Batch filed twice (B008) | duplicate_report | drop byte-identical copy | 1 |
| Machine label variants | value_counts (6 labels, 4 machines) | normalise case/punctuation | 2 |
| Calibration date after the last visit | compared with max visit_date | set date blank (it cannot have calibrated anything) | 1 |
| Two date formats | 8767 ISO, 533 with slashes | parse yyyy-mm-dd, then dd/mm/yyyy; no month-first guessing | 533 |
| assay_counts_raw stored as text | read_csv dtype is text | remove thousands separator, convert | 9300 |
| Byte-identical re-submissions | DataFrame.duplicated | keep one copy | 240 |
| Same patient_id, rows disagree | duplicate_report | keep latest visit_date; older values are discarded | 60 |
| sex spellings | value_counts | strip, lower-case, map synonyms | 2050 |
| smoking spellings | value_counts | strip, lower-case, map synonyms | 1800 |
| diet_quality spellings | value_counts | strip, lower-case, map synonyms | 500 |
| district_code variants | 26 codes for 24 districts | strip spaces, upper-case | 627 |
| district_name variants | 62 spellings; 0 still differ after trimming/title-case | take the name from the register via the code | 1080 |
| insurance 'N/A' read as blank | keep_default_na=False | own category 'unknown' (not 'none') | 320 |
| hba1c_pct code -1 | code_scan | hba1c_pct set blank, row kept | 260 |
| vitd_ngml code 9999 | code_scan | vitd_ngml set blank, row kept | 95 |
| ferritin_ngml code -9 | code_scan | ferritin_ngml set blank, row kept | 70 |
| age_years code 999 | code_scan | age_years set blank, row kept | 42 |
| age_years code 0 | code_scan | age_years set blank, row kept | 15 |
| sbp_mmhg code 0 | code_scan | sbp_mmhg set blank, row kept | 12 |
| Negative vitamin D | range check | vitd_ngml set blank, row kept | 15 |
| HDL at or below zero | range check | hdl_mgdl set blank, row kept | 1 |
| Diastolic >= systolic | cross-column check | blank both: cannot tell which is wrong | 48 |
| BMI outside 12-70 | range check | bmi set blank, row kept | 43 |
| Friedewald LDL unreliable (<=0 or TG>400) | derived-column check | keep as filed; LDL is excluded from heatmap, PCA core and models | 40 |
| age_band disagrees with age_years | recomputed band | recompute; keep filed band if age unusable | 157 |
| Effect of recomputing age_band | compared prevalence by band | TASKS.md prevalence table matches the FILED bands; recomputed bands differ slightly (e.g. 18-29: 1509 not 1530) | 157 |
| batch_id not in lab register (7 ids) | anti-join | keep row, flag it; lab fields stay blank | 130 |
| panel_version has one value | constant_columns | drop column: carries no information | 1 |
| consent_flag = 0 (near-constant: 6 filed rows) | one value > 99.5% | keep rows for service audit; exclude from any research release; never a predictor | 6 |
| Derived columns glucose_mmol, ldl_calc_mgdl, egfr | twin_columns + dictionary | keep in clean file; exclude from heatmap, PCA core and models | 3 |
| meds_dispensed recorded after the outcome | dictionary; r=0.92 with diagnosis | keep for audit; never a predictor | 1 |
