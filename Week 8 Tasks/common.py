"""Shared by Parts B-F: load the cleaned panel and name the column sets."""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
NUM = """age_years activity_score income_household_pkr bmi sbp_mmhg dbp_mmhg pulse_bpm
glucose_mgdl glucose_mmol hba1c_pct chol_total_mgdl hdl_mgdl trig_mgdl ldl_calc_mgdl
creatinine_mgdl egfr hb_gdl wbc_k platelets_k alt_u ast_u tsh_miu crp_mgl vitd_ngml
ferritin_ngml albumin_gdl sodium_mmol potassium_mmol plate_well_noise
machine_drift_units assay_counts_raw""".split()
DERIVED = ["glucose_mmol", "ldl_calc_mgdl", "egfr"]
NUISANCE = ["income_household_pkr", "plate_well_noise", "machine_drift_units", "assay_counts_raw"]
CORE = [c for c in NUM if c not in DERIVED + NUISANCE]
assert len(NUM) == 31 and len(CORE) == 24

def load():
    path = HERE / "clean" / "screening_panel.csv"
    if not path.exists():
        raise SystemExit("Run partA_process.py first.")
    return pd.read_csv(path)

def filled(df, cols):
    """Median fill: for DESCRIPTIVE use only, never before cross-validation."""
    return df[cols].fillna(df[cols].median())
