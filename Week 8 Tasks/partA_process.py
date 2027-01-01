"""Task A: raw files -> audit -> clean/. Run first:  python partA_process.py"""
import io, sys
from contextlib import redirect_stdout
from pathlib import Path
import numpy as np
import pandas as pd
import edalib, geolib

HERE = Path(__file__).resolve().parent
DATA, CLEAN = HERE / "data", HERE / "clean"
CLEAN.mkdir(exist_ok=True)
DECISIONS = []

def decide(what, how, rule, n):
    DECISIONS.append((what, how, rule, n))

def load():
    panel = pd.read_csv(DATA / "screening_panel.csv")
    labs = pd.read_csv(DATA / "lab_batches.csv")
    reg = pd.read_csv(DATA / "district_health.csv")
    geo = geolib.read_geojson(DATA / "regions.geojson")
    return panel, labs, reg, geo

def audit(panel, labs, reg):
    for name, df, key in [("screening_panel", panel, "patient_id"),
                          ("lab_batches", labs, "batch_id"), ("district_health", reg, "code")]:
        print(f"\n{'='*70}\n{name}: {df.shape[0]} rows x {df.shape[1]} columns")
        print("\n-- dtypes, blanks, ranges, flags\n", edalib.audit_frame(df, key).to_string())
        print("\n-- duplicates / key\n", edalib.duplicate_report(df, key))
        print("\n-- operator codes\n", edalib.code_scan(df).to_string())
        print("\n-- near-constant\n", edalib.constant_columns(df).to_string())
    print("\n-- missingness mechanism\n", edalib.missingness_report(panel).to_string(),
          "\n(d compares raw blanks only; operator codes are removed later, see Part B)")
    print("\n-- twin / derived columns\n", edalib.twin_columns(panel))
    for c in ["sex", "smoking", "diet_quality", "district_code", "district_name"]:
        print(f"\n-- {c}: {panel[c].nunique()} spellings\n", panel[c].value_counts().to_string())
    print("\n-- machine labels\n", labs.machine.value_counts().to_string())

def code_of(s):
    return s.str.replace(r"\s+", "", regex=True).str.upper()

def name_of(s):
    return s.str.replace("-", " ").str.split().str.join(" ").str.title()

def clean_register(reg):
    reg = reg.copy()
    n = int((reg.code != code_of(reg.code)).sum())
    reg["code"] = code_of(reg.code)
    decide("Register codes mis-typed (d13, D 20)", "value_counts / join misses", "strip spaces, upper-case", n)
    extra = ~reg.code.isin([f"D{i:02d}" for i in range(1, 25)])
    decide("Register row that is not a district (D00, capital territory)", "read the 25 rows; 24 polygons",
           "drop: no polygon, not one of D01-D24", int(extra.sum()))
    return reg[~extra].sort_values("code").reset_index(drop=True)

def clean_labs(labs, last_visit):
    labs = labs.copy()
    n = int(labs.duplicated().sum())
    labs = labs.drop_duplicates().reset_index(drop=True)
    decide("Batch filed twice (B008)", "duplicate_report", "drop byte-identical copy", n)
    key = labs.machine.str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
    canon = {"cobasc501": "Cobas-c501", "cobasc702": "Cobas-c702",
             "alinityci": "Alinity-ci", "architectci4100": "Architect-ci4100"}
    n = int((labs.machine != key.map(canon)).sum())
    labs["machine"] = key.map(canon)
    assert labs.machine.notna().all(), "unmapped machine label"
    decide("Machine label variants", "value_counts (6 labels, 4 machines)", "normalise case/punctuation", n)
    cal = pd.to_datetime(labs.calibration_date, format="%Y-%m-%d")
    future = cal > last_visit
    labs["calibration_date"] = cal.mask(future)
    decide("Calibration date after the last visit", "compared with max visit_date",
           "set date blank (it cannot have calibrated anything)", int(future.sum()))
    return labs

def clean_panel(p, reg, labs):
    p = p.copy()
    # 1. dates: two explicit formats, never let pandas guess
    iso = pd.to_datetime(p.visit_date, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(p.visit_date, format="%d/%m/%Y", errors="coerce")
    p["visit_date"] = iso.fillna(dmy)
    assert p.visit_date.notna().all()
    decide("Two date formats", f"{iso.notna().sum()} ISO, {dmy.notna().sum()} with slashes",
           "parse yyyy-mm-dd, then dd/mm/yyyy; no month-first guessing", int(dmy.notna().sum()))
    # 1b. a number exported as text ("22,169")
    n = int(p.assay_counts_raw.astype(str).str.contains(",").sum())
    p["assay_counts_raw"] = pd.to_numeric(p.assay_counts_raw.astype(str).str.replace(",", ""), errors="raise")
    decide("assay_counts_raw stored as text", "read_csv dtype is text", "remove thousands separator, convert", n)
    # 2. exact duplicates, then conflicting keys
    n = int(p.duplicated().sum())
    p = p.drop_duplicates()
    decide("Byte-identical re-submissions", "DataFrame.duplicated", "keep one copy", n)
    n = int(p.patient_id.duplicated().sum())
    p = (p.sort_values(["patient_id", "visit_date"], kind="stable")
           .drop_duplicates("patient_id", keep="last").reset_index(drop=True))
    decide("Same patient_id, rows disagree", "duplicate_report",
           "keep latest visit_date; older values are discarded", n)
    # 3. category spellings
    maps = {"sex": {"f": "F", "female": "F", "m": "M", "male": "M"},
            "smoking": {"never": "never", "non-smoker": "never", "current": "current",
                        "smoker": "current", "former": "former", "ex-smoker": "former"},
            "diet_quality": {"poor": "poor", "fair": "fair", "good": "good"}}
    for c, m in maps.items():
        new = p[c].str.strip().str.lower().map(m)
        assert new.notna().all(), f"unmapped {c}"
        decide(f"{c} spellings", "value_counts", "strip, lower-case, map synonyms", int((new != p[c]).sum()))
        p[c] = new
    new = code_of(p.district_code)
    decide("district_code variants", "26 codes for 24 districts", "strip spaces, upper-case", int((new != p.district_code).sum()))
    p["district_code"] = new
    new = p.district_code.map(reg.set_index("code").district)
    assert new.notna().all()
    n_other = int((name_of(p.district_name) != new).sum())
    decide("district_name variants", f"62 spellings; {n_other} still differ after trimming/title-case",
           "take the name from the register via the code", int((new != p.district_name).sum()))
    p["district_name"] = new
    # 4. insurance: the file literally says N/A
    n = int(p.insurance.isna().sum())
    p["insurance"] = p.insurance.fillna("unknown")
    decide("insurance 'N/A' read as blank", "keep_default_na=False", "own category 'unknown' (not 'none')", n)
    # 5. codes and impossible values -> blank
    def blank(col, mask, what, how):
        decide(what, how, f"{col} set blank, row kept", int(mask.sum()))
        p.loc[mask, col] = np.nan
    for col, code in [("hba1c_pct", -1), ("vitd_ngml", 9999), ("ferritin_ngml", -9),
                      ("age_years", 999), ("age_years", 0), ("sbp_mmhg", 0)]:
        blank(col, p[col] == code, f"{col} code {code}", "code_scan")
    blank("vitd_ngml", p.vitd_ngml < 0, "Negative vitamin D", "range check")
    blank("hdl_mgdl", p.hdl_mgdl <= 0, "HDL at or below zero", "range check")
    bad_bp = p.dbp_mmhg >= p.sbp_mmhg
    p["flag_bp"] = bad_bp.astype(int)
    decide("Diastolic >= systolic", "cross-column check", "blank both: cannot tell which is wrong", int(bad_bp.sum()))
    p.loc[bad_bp, ["sbp_mmhg", "dbp_mmhg"]] = np.nan
    blank("bmi", p.bmi.notna() & ~p.bmi.between(12, 70), "BMI outside 12-70", "range check")
    # LDL is derived: kept as filed (it follows its formula), but note where the formula is invalid
    decide("Friedewald LDL unreliable (<=0 or TG>400)", "derived-column check",
           "keep as filed; LDL is excluded from heatmap, PCA core and models",
           int(((p.ldl_calc_mgdl <= 0) | (p.trig_mgdl > 400)).sum()))
    # 6. age_band is derived from age
    band = pd.cut(p.age_years, [17, 29, 44, 59, np.inf], labels=["18-29", "30-44", "45-59", "60+"]).astype(object)
    diff = band.notna() & (band != p.age_band)
    p.loc[diff, "age_band"] = band[diff]
    decide("age_band disagrees with age_years", "recomputed band", "recompute; keep filed band if age unusable", int(diff.sum()))
    DECISIONS.append(("Effect of recomputing age_band", "compared prevalence by band",
                      "TASKS.md prevalence table matches the FILED bands; recomputed bands differ slightly (e.g. 18-29: 1509 not 1530)",
                      int(diff.sum())))
    # 7. joins and near-constant columns
    unknown = ~p.batch_id.isin(labs.batch_id)
    p["flag_unknown_batch"] = unknown.astype(int)
    decide(f"batch_id not in lab register ({p.batch_id[unknown].nunique()} ids)", "anti-join",
           "keep row, flag it; lab fields stay blank", int(unknown.sum()))
    decide("panel_version has one value", "constant_columns", "drop column: carries no information", 1)
    p = p.drop(columns="panel_version")
    decide("consent_flag = 0 (near-constant: 6 filed rows)", "one value > 99.5%",
           "keep rows for service audit; exclude from any research release; never a predictor",
           int((p.consent_flag == 0).sum()))
    decide("Derived columns glucose_mmol, ldl_calc_mgdl, egfr", "twin_columns + dictionary",
           "keep in clean file; exclude from heatmap, PCA core and models", 3)
    decide("meds_dispensed recorded after the outcome", "dictionary; r=0.92 with diagnosis",
           "keep for audit; never a predictor", 1)
    assert len(p) == p.patient_id.nunique()
    return p

def main():
    panel, labs, reg, geo = load()
    buf = io.StringIO()
    with redirect_stdout(buf):
        audit(panel, labs, reg)
        reg_c = clean_register(reg)
        last = pd.concat([pd.to_datetime(panel.visit_date, format=f, errors="coerce")
                          for f in ("%Y-%m-%d", "%d/%m/%Y")]).max()
        labs_c = clean_labs(labs, last)
        p = clean_panel(panel, reg_c, labs_c)
        before = code_of(panel.district_code).isin(reg_c.code).sum()
        print(f"\n-- joins\ncodes as filed matching register as filed: {panel.district_code.isin(reg.code).sum()}"
              f"\nafter repair: {before} of {len(panel)}; clean: {p.district_code.isin(reg_c.code).sum()} of {len(p)}")
        codes = {f["code"] for f in geo}
        print("register codes equal GeoJSON codes:", codes == set(reg_c.code))
        print("\n-- denominators (range before dividing)\n", reg_c[["population", "screened", "diagnosed"]].agg(["min", "max", "sum"]))
        print("pooled rate:", round(reg_c.diagnosed.sum() / reg_c.screened.sum(), 4))
        print("prevalence as filed / clean:", round(panel.diagnosis.mean(), 4), round(p.diagnosis.mean(), 4))
    (HERE / "partA_audit.txt").write_text(buf.getvalue())
    p.to_csv(CLEAN / "screening_panel.csv", index=False)
    labs_c.to_csv(CLEAN / "lab_batches.csv", index=False)
    reg_c.to_csv(CLEAN / "district_health.csv", index=False)
    rows = ["| What | How detected | Rule applied | Rows/columns |", "|---|---|---|---|"]
    rows += ["| " + " | ".join(str(x).replace("|", "/") for x in d) + " |" for d in DECISIONS]
    (HERE / "partA_decisions.md").write_text("# Task A decisions\n\n" + "\n".join(rows) + "\n")
    print(buf.getvalue()[-900:]); print("\n".join(rows))
    print(p.shape, p.sex.value_counts().to_dict(), p.smoking.value_counts().to_dict())

if __name__ == "__main__":
    main()
