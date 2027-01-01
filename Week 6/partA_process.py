"""Week 6, Task A: raw files -> audit -> decisions -> clean/.
Run: python partA_process.py      (raw files are only read, never changed)"""
from pathlib import Path
import contextlib, io, sys
import numpy as np
import pandas as pd
import geolib, tslib

HERE = Path(__file__).resolve().parent
DATA = next(p for p in (HERE / "data", HERE.parent / "data") if p.exists())
CLEAN = HERE / "clean"; CLEAN.mkdir(exist_ok=True)
buf = io.StringIO()
decisions = []          # (what, how detected, rule, rows affected)

def say(*a):
    print(*a); print(*a, file=buf)

def decide(what, how, rule, rows):
    decisions.append((what, how, rule, rows))

def audit(name, df, key):
    say(f"\n=== {name}: {len(df)} rows ===")
    say("dtypes:\n" + df.dtypes.to_string())
    say(f"key {key} unique: {not df.duplicated(key).any()} | "
        f"duplicate keys: {df.duplicated(key).sum()} | identical rows: {df.duplicated().sum()}")
    say("blank values:", df.isna().sum()[lambda s: s > 0].to_dict())
    say("-1 sentinels:", {c: int((df[c] == -1).sum()) for c in df.select_dtypes("number") if (df[c] == -1).any()})

# STEP 1: load raw files
g = pd.read_csv(DATA / "district_grid.csv")
d = pd.read_csv(DATA / "grid_daily.csv")
m = pd.read_csv(DATA / "generation_mix.csv")
feats = geolib.read_geojson(DATA / "regions.geojson")

# STEP 2: district register
audit("district_grid (raw)", g, ["code"])
say("electrification sample:", g.electrification_pct.dropna().astype(str).unique()[:6])
say("persons per household:", round((g.population / g.households).min(), 2), "to", round((g.population / g.households).max(), 2))

dup = g.duplicated("code", keep="first")
decide("District listed twice under two names", "duplicate key: " + ", ".join(g.code[dup]),
       "Keep the row whose name matches regions.geojson; drop the renamed copy", int(dup.sum()))
g = g[~dup].copy()

txt = g.electrification_pct.astype("string")
pct = txt.str.endswith("%").fillna(False)
g["electrification_pct"] = pd.to_numeric(txt.str.rstrip("%"), errors="coerce")
decide("'%' typed inside a numeric column", "column dtype was text", "Strip '%' and convert to number", int(pct.sum()))
decide("Blank electrification (kept as missing)", "isna()", "Leave as NaN; never zero, never imputed",
       int(g.electrification_pct.isna().sum()))

code = g.outage_minutes == -1
g["outage_minutes"] = g.outage_minutes.where(~code)
decide("outage_minutes = -1 (not-available code)", "range check: negative minutes",
       "Replace with NaN", int(code.sum()))

unit = g.population / g.households > 20
g.loc[unit, "households"] *= 1000
decide("households filed in thousands", "persons per household far above all others: " + ", ".join(g.code[unit]),
       "Multiply by 1000 (result lies inside the normal range)", int(unit.sum()))

say("ranges of divisors:", {c: (g[c].min(), g[c].max()) for c in ["population", "households", "area_km2"]},
    "| outages:", (int(g.outages.min()), int(g.outages.max())))

# STEP 3: daily returns
audit("grid_daily (raw)", d, ["date", "zone"])
iso = d.date.str.match(r"^\d{4}-\d{2}-\d{2}$")
parsed = pd.to_datetime(d.date.where(iso), format="%Y-%m-%d")
parsed = parsed.fillna(pd.to_datetime(d.date.where(~iso), format="%d/%m/%Y"))
assert parsed.notna().all()
d["date"] = parsed
decide("Two date formats (YYYY-MM-DD and DD/MM/YYYY)", "regex on the date text",
       "Parse each with its own explicit format", int((~iso).sum()))
decide("Rows in no order", "dates not increasing within zone", "Sort by zone, then date", len(d))

exact = d.duplicated()
d = d[~exact]
decide("Identical returns filed twice", "duplicated() after date parsing", "Drop the extra copy", int(exact.sum()))
d = d.sort_values(["zone", "date", "outage_minutes"], ascending=[True, True, False])
revised = d.duplicated(["date", "zone"])
decide("Same zone-day filed twice with different values", "duplicate (date, zone) key",
       "Keep the filing with MORE outage minutes (true one unknown; do not understate outages)", int(revised.sum()))
d = d[~revised].reset_index(drop=True)

bad = d.peak_load_mw == -1
d.loc[bad, "peak_load_mw"] = np.nan
decide("peak_load_mw = -1 (SCADA code)", "range check", "Replace with NaN", int(bad.sum()))

step = d.groupby("zone").cumulative_mwh.diff()
reset = step < 0
d["meter_reset"] = reset
decide("Energy meter restarted", "reading goes down: " + ", ".join(f"{r.zone} {r.date:%Y-%m-%d}" for r in d[reset].itertuples()),
       "Keep the reading; that day's energy is unknown (NaN)", int(reset.sum()))

# STEP 4: calendar audit (absent days must stay visible)
days = pd.date_range(d.date.min(), d.date.max(), freq="D")
say(f"\nspan {days[0]:%Y-%m-%d} -> {days[-1]:%Y-%m-%d}: {len(days)} days x {d.zone.nunique()} zones = {len(days)*d.zone.nunique()} slots")
for z, grp in d.groupby("zone"):
    rep = tslib.audit_index(grp.set_index("date"), "D")
    say(f"audit_index {z}: {rep}")
full = pd.MultiIndex.from_product([sorted(d.zone.unique()), days], names=["zone", "date"])
daily = d.set_index(["zone", "date"]).reindex(full)
daily["reported"] = daily.cumulative_mwh.notna()
daily["meter_reset"] = daily.meter_reset.eq(True)
missing = int((~daily.reported).sum())
say("never reported per zone:", (~daily.reported).groupby("zone").sum().to_dict())
decide("Zone-days never reported", "reindex onto the full calendar", "Keep as empty rows (NaN), not zero", missing)

# STEP 5: counter -> energy. Difference the meter, never sum it.
daily["energy_mwh"] = daily.groupby("zone").cumulative_mwh.diff()   # NaN next to a gap
daily.loc[daily.meter_reset, "energy_mwh"] = np.nan
decide("Cumulative meter is a level, not a daily quantity", "values only ever rise",
       "Energy = difference of readings; a difference across a gap is not assigned to one day",
       int(daily.reported.sum()))
p1 = daily.loc["P1"].cumulative_mwh
strict = p1["2026-06-30"] - p1["2026-05-31"]
anchor = p1["2026-07-01"] - p1["2026-06-01"]
say(f"\nP1 June 2026 energy, end-of-day readings (31 May -> 30 Jun): {strict:,.0f} MWh")
say(f"P1 June 2026 energy, 1 Jun -> 1 Jul readings (TASKS.md anchor): {anchor:,.0f} MWh")
say(f"P1 June 2026 if the column is summed: {p1['2026-06'].sum():,.0f} MWh ({p1['2026-06'].sum()/anchor:.0f}x too big)")

# STEP 6: generation file (parts vs published totals)
audit("generation_mix (raw)", m, ["month", "source", "subsource"])
is_total = m.subsource.eq("Total")
parts = m[~is_total].copy()
gap = parts.groupby("month").mwh.sum() - m[is_total].set_index("month").mwh
say(f"parts: {len(parts)} | largest |parts - total|: {gap.abs().max():.0f} MWh | all rows / parts = {m.mwh.sum()/parts.mwh.sum():.1%}")
decide("Total rows mixed in with the parts", "summing all rows gives 200%",
       "Remove 'All sources/Total' rows after checking they match the parts", int(is_total.sum()))

# STEP 7: join check
codes = {f["code"] for f in feats}
say(f"\nGeoJSON join: {len(codes & set(g.code))} matched, {len(codes ^ set(g.code))} unmatched")

# STEP 8: confirm against the published anchors
r = g.population / g.households
assert len(g) == 24 and g.population.sum() == 57_857_000 and g.households.sum() == 8_908_512
assert g.outages.sum() == 388_879 and len(d) == 3046 and missing == 128
assert int(bad.sum()) == 46 and int(reset.sum()) == 1 and len(parts) == 144
mins = g.outage_minutes / g.outages
say(f"persons/household {r.min():.2f}-{r.max():.2f} | electrification {g.electrification_pct.min()}-{g.electrification_pct.max()}")
say(f"usable outage_minutes: {mins.count()} districts, mean interruption {mins.min():.0f}-{mins.max():.0f} min")
say("All anchor checks passed.")

# STEP 9: write outputs
g.to_csv(CLEAN / "district_grid.csv", index=False)
daily.reset_index().to_csv(CLEAN / "grid_daily.csv", index=False)
parts.to_csv(CLEAN / "generation_mix.csv", index=False)
table = ["# Task A decisions", "", "| What | How detected | Rule applied | Rows |", "|---|---|---|---|"]
table += [f"| {a} | {b} | {c} | {n} |" for a, b, c, n in decisions]
table += ["", f"**Note on one anchor.** The data dictionary says readings are end-of-day, so June 2026 for P1 is {strict:,.0f} MWh. "
          f"TASKS.md expects {anchor:,.0f} MWh, which is reading(1 Jul) - reading(1 Jun). Both are reported in the audit."]
(HERE / "partA_decisions.md").write_text("\n".join(table) + "\n", encoding="utf-8")
(HERE / "partA_audit.txt").write_text(buf.getvalue(), encoding="utf-8")
