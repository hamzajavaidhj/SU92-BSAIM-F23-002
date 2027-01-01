"""Task A: raw files -> printed audit -> clean/ + decisions table.

Run:  python partA_process.py
Writes: clean/*.csv, partA_audit.txt, partA_decisions.md
The raw files in data/ are only read, never changed.
"""
import contextlib
import io

import pandas as pd

import dashlib
import geolib
import vizlib
from common import CHANNEL_PLAN, CLEAN, COLOUR, DATA, HERE, MAP_CMAP, MODES

DECISIONS = []   # (file, what, how detected, rule, rows affected)


def decide(file, what, how, rule, rows):
    DECISIONS.append((file, what, how, rule, rows))


def head(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def profile(name, df, key):
    head(f"RAW AUDIT: {name}  ({len(df)} rows, {df.shape[1]} columns)")
    print(df.dtypes.to_string())
    print("duplicate full rows:", int(df.duplicated().sum()))
    print(f"duplicates on key {key}:", int(df.duplicated(key).sum()))
    print("missing cells:", int(df.isna().sum().sum()))
    print("numeric ranges:")
    print(df.describe().loc[["min", "max"]].T.to_string())


# ---------------------------------------------------------------- register
def clean_districts(feats):
    raw = pd.read_csv(DATA / "district_transit.csv")
    profile("district_transit.csv", raw, ["code"])
    geo = {f["code"] for f in feats}
    print("GeoJSON features matched as filed:", len(geo & set(raw.code)), "of", len(geo))
    print("register codes with no feature:", sorted(set(raw.code) - geo))
    d = raw.copy()

    # 1. codes typed inconsistently ("d13", "D 20")
    fixed = d.code.str.replace(r"\s+", "", regex=True).str.upper()
    n = int((fixed != d.code).sum())
    d["code"] = fixed
    decide("register", "District codes with wrong case or a space (d13, D 20)",
           "GeoJSON join matched only 22 of 24",
           "Repair: upper-case and remove spaces", n)

    # 2. a row that is not one of the 24 districts
    extra = d[~d.code.isin(geo)]
    d = d[d.code.isin(geo)].copy()
    decide("register", f"Extra row D00 '{extra.district.iloc[0]}' "
           f"({extra.population.iloc[0]:,} people)",
           "25 rows but 24 features; D00 has no polygon and overlaps Qilabad's area",
           "Drop from all district sums (not a federation district). "
           "Saved to clean/excluded_register_rows.csv", len(extra))
    extra.to_csv(CLEAN / "excluded_register_rows.csv", index=False)

    # 3. concession share filed as a fraction
    m = d.fare_concession_pct < 1
    d.loc[m, "fare_concession_pct"] = (d.loc[m, "fare_concession_pct"] * 100).round(1)
    decide("register", "fare_concession_pct filed as a fraction",
           "range check: values below 1 beside values of 20-43",
           "Repair: multiply by 100", int(m.sum()))

    # 4. boardings filed in thousands
    m = d.boardings_annual / d.population < 1
    print("districts under 1 boarding per resident per year:", d.code[m].tolist())
    d.loc[m, "boardings_annual"] *= 1000
    decide("register", "boardings_annual filed in thousands",
           "boardings / population < 1 (others are 4.7 to 31)",
           "Repair: multiply by 1,000 (total then agrees with routes.csv within 700)",
           int(m.sum()))

    # 5. -1 is a code for "not surveyed"
    m = d.road_km <= 0
    d.loc[m, "road_km"] = float("nan")
    decide("register", "road_km = -1", "a length cannot be negative",
           "Set to missing (true value unknown); row kept", int(m.sum()))

    d["boardings_per_1000"] = 1000 * d.boardings_annual / d.population
    assert len(d) == 24 and d.code.is_unique and set(d.code) == geo
    print("after repair: features matched", len(geo & set(d.code)), "of 24")
    print(f"population {d.population.sum():,} | households {d.households.sum():,}")
    print(f"boardings {d.boardings_annual.sum():,} | per 1,000: "
          f"{d.boardings_per_1000.min():,.0f} to {d.boardings_per_1000.max():,.0f}, pooled "
          f"{1000 * d.boardings_annual.sum() / d.population.sum():,.0f}")
    return d.sort_values("code")


# ------------------------------------------------------------------ routes
def clean_routes(districts):
    r = pd.read_csv(DATA / "routes.csv")
    profile("routes.csv", r, ["route_id"])
    print("mode labels as filed:\n" + r["mode"].value_counts().to_string())

    mapping = {"brt": "BRT", "Bus Rapid Transit": "BRT"}
    m = r["mode"].isin(mapping)
    r["mode"] = r["mode"].replace(mapping)
    assert set(r["mode"]) == set(MODES)
    decide("routes", "One mode written three ways (BRT / brt / Bus Rapid Transit)",
           "value_counts() shows 6 labels for 4 modes", "Repair: map all to BRT", int(m.sum()))

    m = r.punctuality_pct > 100
    r.loc[m, "punctuality_pct"] = float("nan")
    decide("routes", "punctuality_pct = 999", "a percentage cannot exceed 100",
           "Code, not a measurement: set to missing", int(m.sum()))

    m = r.cost_recovery_pct == 0
    r.loc[m, "cost_recovery_pct"] = float("nan")
    decide("routes", "cost_recovery_pct = 0.0",
           "a route carrying millions of boardings cannot collect zero fares",
           "Code, not a measurement: set to missing", int(m.sum()))

    ov = dashlib.overlap_factor(r, "route_id", "districts_served", "boardings_annual")
    head("FILTER DOUBLE COUNT (routes by districts_served)")
    print(f"network total {ov['true_total']:,.0f} | attributed {ov['attributed_total']:,.0f} "
          f"= {ov['factor']:.3f}x | {ov['units_multi']} of {ov['units']} routes in >1 district, "
          f"mean {ov['mean_parts']:.2f}, max {ov['max_parts']}")
    gap = ov["true_total"] - districts.boardings_annual.sum()
    print(f"routes total minus register total: {gap:,.0f} boardings (reported, not smoothed)")
    print("routes per mode:\n" + r["mode"].value_counts().to_string())
    print(f"punctuality usable {r.punctuality_pct.count()} of {len(r)}, "
          f"{r.punctuality_pct.min()} to {r.punctuality_pct.max()}")
    return r


# ----------------------------------------------------------- daily returns
def clean_daily():
    x = pd.read_csv(DATA / "ridership_daily.csv")
    profile("ridership_daily.csv", x, ["date", "mode"])

    # 1. two date formats: parse each with its OWN explicit format
    iso = x.date.str.match(r"^\d{4}-\d{2}-\d{2}$")
    other = x.date[~iso]
    month_first = pd.to_datetime(other, format="%m/%d/%Y", errors="coerce")
    print(f"non-ISO dates: {len(other)}; a month-first parse fails on "
          f"{int(month_first.isna().sum())} and silently changes the day for some of the rest")
    parsed = pd.to_datetime(x.date.where(iso), format="%Y-%m-%d")
    parsed[~iso] = pd.to_datetime(other, format="%d/%m/%Y")
    x["date"] = parsed
    decide("daily", "Dates written DD/MM/YYYY among YYYY-MM-DD",
           "regex on the text; month-first parsing fails on 230 of them",
           "Repair: parse each format explicitly, day first", int((~iso).sum()))

    # 2. exact re-submissions
    m = x.duplicated()
    print("re-submitted rows by mode and month:")
    print(x[m].groupby(["mode", x.date.dt.strftime("%Y-%m")]).size().to_string())
    last12 = x.date.between("2025-09-01", "2026-08-31")
    with_dups = x.boardings[last12].sum()
    x = x[~m].copy()
    without = x.boardings[x.date.between("2025-09-01", "2026-08-31")].sum()
    print(f"12-month boardings {without:,} (with duplicates {with_dups:,}, "
          f"+{100 * (with_dups / without - 1):.2f}%)")
    decide("daily", "Returns submitted twice (Bus, 2026-05)",
           "all seven columns identical after parsing dates",
           "Drop the second copy", int(m.sum()))
    assert not x.duplicated(["date", "mode"]).any()

    # 3. impossible rows
    bad = (x.trips_on_time > x.trips_operated) | (x.trips_operated > x.trips_scheduled)
    print("impossible rows:\n" + x[bad].to_string(index=False))
    x["valid_punctuality"] = ~bad
    decide("daily", "More departures on time than operated",
           "row-wise comparison of the two counts",
           "Keep the row and its boardings; leave it out of punctuality "
           "(the true count is unknown)", int(bad.sum()))

    # 4. days nobody filed
    days = pd.date_range(x.date.min(), x.date.max())
    slots = pd.MultiIndex.from_product([days, MODES], names=["date", "mode"])
    missing = slots.difference(pd.MultiIndex.from_frame(x[["date", "mode"]])).to_frame(index=False)
    print(f"calendar {days[0].date()} to {days[-1].date()}: {len(days)} days, "
          f"{len(slots)} slots, {len(missing)} never filed")
    print(missing["mode"].value_counts().to_string())
    runs = []
    for mode, g in missing.sort_values("date").groupby("mode"):
        block = g.date.diff().dt.days.ne(1).cumsum()
        runs += [(len(s), mode, s.min().date(), s.max().date()) for _, s in g.date.groupby(block)]
    print("longest gap (days, mode, from, to):", max(runs))
    missing.to_csv(CLEAN / "unfiled_slots.csv", index=False)
    decide("daily", "Days nobody filed (absent rows, not zeros)",
           "compared rows with a full date x mode calendar",
           "Do not fill or zero; list in clean/unfiled_slots.csv and mark on charts",
           len(missing))

    # 5. the file ends in an incomplete period
    tail = x[x.date >= "2026-09-22"]
    print(f"slots filed from 2026-09-22: {len(tail)} of {9 * 4}")
    print("last filing per mode:\n" + x.groupby("mode").date.max().dt.date.to_string())
    sept = int((x.date.dt.strftime("%Y-%m") == "2026-09").sum())
    decide("daily", "September 2026 is partial: two modes stopped filing",
           "last filing date per mode; 18 of 36 slots from 22 Sept",
           "Keep rows; exclude the month from comparisons and draw it as provisional", sept)
    return x.sort_values(["date", "mode"]), without


# ------------------------------------------------------------------- fares
def clean_fares(daily):
    f = pd.read_csv(DATA / "fare_revenue.csv")
    profile("fare_revenue.csv", f, ["month", "mode", "ticket_type"])
    head("DRILL-DOWN: do ticket types add up to 'All tickets'?")
    for col in ("trips", "revenue_pkr"):
        dd = dashlib.drilldown_check(f, "ticket_type", col, within=("month", "mode"),
                                     total_label="All tickets")
        print(f"{col}: {dd['parts_rows']} parts, {dd['total_rows']} totals, every row = "
              f"{dd['sum_all_pct']:.1f}%, reconciles={dd['reconciles']}")
        assert dd["reconciles"]
    m = f.ticket_type == "All tickets"
    decide("fares", "Published total 'All tickets' filed beside its parts",
           "summing every row gives exactly 200%",
           "Remove total rows (after confirming parts equal them)", int(m.sum()))
    f = f[~m]
    print(f"journeys {f.trips.sum():,} | revenue {f.revenue_pkr.sum():,} PKR | "
          f"mean fare {f.revenue_pkr.sum() / f.trips.sum():.1f} PKR")
    print(f"boardings / journeys: {daily.boardings.sum() / f.trips.sum():.3f}")
    print("journeys by month:\n" + f.groupby("month").trips.sum().to_string())
    return f


def main():
    CLEAN.mkdir(exist_ok=True)
    feats = geolib.read_geojson(DATA / "regions.geojson")
    districts = clean_districts(feats)
    routes = clean_routes(districts)
    daily, boardings12 = clean_daily()
    fares = clean_fares(daily)

    head("CROSS-FILE CHECK")
    claimed = districts.boardings_annual.sum()
    print(f"register {claimed:,} vs returns {boardings12:,}: returns cover "
          f"{100 * boardings12 / claimed:.1f}% (the rest is unfiled days)")

    head("CHANNEL PLAN (Task D)")
    for k, v in dashlib.channel_conflicts(CHANNEL_PLAN).items():
        print(f"{k}: {v}")
    head("PALETTE CHECK")
    for kind in ("deutan", "protan"):
        vizlib.cvd_report(list(COLOUR.values()), kind)
        pair = vizlib.worst_pair(list(COLOUR.values()), kind)
        print("worst pair:", pair)
    print("Four modes: each is also direct-labelled and has its own marker (redundant coding).")
    print(f"Map colour map: {MAP_CMAP} (single-hue lightness).")

    districts.to_csv(CLEAN / "district_transit.csv", index=False)
    routes.to_csv(CLEAN / "routes.csv", index=False)
    daily.to_csv(CLEAN / "ridership_daily.csv", index=False)
    fares.to_csv(CLEAN / "fare_revenue.csv", index=False)


if __name__ == "__main__":
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        main()
        head("DECISIONS")
        print(pd.DataFrame(DECISIONS, columns=["file", "what", "how", "rule", "rows"])
              .to_string(index=False))
    text = buf.getvalue()
    print(text)
    (HERE / "partA_audit.txt").write_text(text, encoding="utf-8")
    table = ["# Part A - decisions table", "",
             "| # | File | What | How detected | Rule applied | Rows |",
             "|---|---|---|---|---|---|"]
    table += [f"| {i} | " + " | ".join(map(str, row)) + " |" for i, row in enumerate(DECISIONS, 1)]
    (HERE / "partA_decisions.md").write_text("\n".join(table) + "\n", encoding="utf-8")
