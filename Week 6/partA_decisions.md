# Task A decisions

| What | How detected | Rule applied | Rows |
|---|---|---|---|
| District listed twice under two names | duplicate key: D11 | Keep the row whose name matches regions.geojson; drop the renamed copy | 1 |
| '%' typed inside a numeric column | column dtype was text | Strip '%' and convert to number | 2 |
| Blank electrification (kept as missing) | isna() | Leave as NaN; never zero, never imputed | 3 |
| outage_minutes = -1 (not-available code) | range check: negative minutes | Replace with NaN | 2 |
| households filed in thousands | persons per household far above all others: D21 | Multiply by 1000 (result lies inside the normal range) | 1 |
| Two date formats (YYYY-MM-DD and DD/MM/YYYY) | regex on the date text | Parse each with its own explicit format | 174 |
| Rows in no order | dates not increasing within zone | Sort by zone, then date | 3061 |
| Identical returns filed twice | duplicated() after date parsing | Drop the extra copy | 12 |
| Same zone-day filed twice with different values | duplicate (date, zone) key | Keep the filing with MORE outage minutes (true one unknown; do not understate outages) | 3 |
| peak_load_mw = -1 (SCADA code) | range check | Replace with NaN | 46 |
| Energy meter restarted | reading goes down: P4 2026-02-17 | Keep the reading; that day's energy is unknown (NaN) | 1 |
| Zone-days never reported | reindex onto the full calendar | Keep as empty rows (NaN), not zero | 128 |
| Cumulative meter is a level, not a daily quantity | values only ever rise | Energy = difference of readings; a difference across a gap is not assigned to one day | 3046 |
| Total rows mixed in with the parts | summing all rows gives 200% | Remove 'All sources/Total' rows after checking they match the parts | 18 |

**Note on one anchor.** The data dictionary says readings are end-of-day, so June 2026 for P1 is 1,199,207 MWh. TASKS.md expects 1,200,239 MWh, which is reading(1 Jul) - reading(1 Jun). Both are reported in the audit.
