"""Shared loading and cleaning (used by Parts B, D, E). Every rule is counted."""
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tslib import PALETTE, style_defaults, audit_index

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

def load_sessions():
    df = pd.read_csv(DATA / "sessions_hourly.csv"); log = {"raw_rows": len(df)}
    iso = df.ts.str.match(r"^\d{4}-")
    log["iso_rows"], log["dmy_rows"] = int(iso.sum()), int((~iso).sum())
    t = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    t[iso] = pd.to_datetime(df.ts[iso], format="%Y-%m-%d %H:%M:%S")
    t[~iso] = pd.to_datetime(df.ts[~iso], format="%d/%m/%Y %H:%M")
    assert t.notna().all()
    log["device_labels_before"] = int(df.device.nunique())
    df["device"] = df.device.str.strip().str.title()
    log["device_labels_after"] = int(df.device.nunique())
    df = df.assign(ts=t)
    n = len(df); df = df.drop_duplicates(subset=["ts","sessions","orders","revenue_pkr","device"])
    log["duplicates_removed"] = n - len(df)
    h = df.set_index("ts").sort_index(); assert h.index.is_unique
    bad = h.sessions < 0
    log["sentinels"] = int(bad.sum())
    h["sessions"] = h.sessions.where(~bad)
    full = pd.date_range(h.index.min(), h.index.max(), freq="h")
    log["missing_hours"] = len(full.difference(h.index))
    log["audit"] = audit_index(h, "h")
    # daily: count hours on the HOURLY index first
    rows = h.sessions.resample("D").size()
    valid = h.sessions.resample("D").count()
    total = h.sessions.resample("D").sum(min_count=1)
    log["missing_days"] = int((rows == 0).sum())
    log["days_with_sentinel"] = int(((rows > 0) & (valid < 24)).sum())
    log["min_valid_hours"] = int(valid[rows > 0].min())
    # a day with -1 hours is scaled to 24h (mean of valid hours x 24); unrecorded days stay NaN
    daily = (total / valid * 24).where(valid > 0)
    log["sum_raw_valid"] = float(total.sum()); log["sum_scaled"] = float(daily.sum())
    return h, daily, log

def load_catalogue():
    r = pd.read_csv(DATA / "revenue_catalogue.csv"); log = {"raw_rows": len(r)}
    dup = r.sku.duplicated(keep="first")      # second copy sits under another parent
    log["dup_rows"] = r[r.sku.duplicated(keep=False)].copy()
    r = r[~dup]
    neg = r[r.net_revenue_pkr_m < 0]
    log["neg_n"], log["neg_value"] = len(neg), float(neg.net_revenue_pkr_m.sum())
    pos = r[r.net_revenue_pkr_m >= 0].copy()
    log["pos_total"] = float(pos.net_revenue_pkr_m.sum())
    return pos, log
