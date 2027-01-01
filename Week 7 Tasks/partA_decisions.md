# Part A - decisions table

| # | File | What | How detected | Rule applied | Rows |
|---|---|---|---|---|---|
| 1 | register | District codes with wrong case or a space (d13, D 20) | GeoJSON join matched only 22 of 24 | Repair: upper-case and remove spaces | 2 |
| 2 | register | Extra row D00 'Qilabad Capital Territory' (2,890,000 people) | 25 rows but 24 features; D00 has no polygon and overlaps Qilabad's area | Drop from all district sums (not a federation district). Saved to clean/excluded_register_rows.csv | 1 |
| 3 | register | fare_concession_pct filed as a fraction | range check: values below 1 beside values of 20-43 | Repair: multiply by 100 | 4 |
| 4 | register | boardings_annual filed in thousands | boardings / population < 1 (others are 4.7 to 31) | Repair: multiply by 1,000 (total then agrees with routes.csv within 700) | 3 |
| 5 | register | road_km = -1 | a length cannot be negative | Set to missing (true value unknown); row kept | 2 |
| 6 | routes | One mode written three ways (BRT / brt / Bus Rapid Transit) | value_counts() shows 6 labels for 4 modes | Repair: map all to BRT | 3 |
| 7 | routes | punctuality_pct = 999 | a percentage cannot exceed 100 | Code, not a measurement: set to missing | 3 |
| 8 | routes | cost_recovery_pct = 0.0 | a route carrying millions of boardings cannot collect zero fares | Code, not a measurement: set to missing | 2 |
| 9 | daily | Dates written DD/MM/YYYY among YYYY-MM-DD | regex on the text; month-first parsing fails on 230 of them | Repair: parse each format explicitly, day first | 385 |
| 10 | daily | Returns submitted twice (Bus, 2026-05) | all seven columns identical after parsing dates | Drop the second copy | 30 |
| 11 | daily | More departures on time than operated | row-wise comparison of the two counts | Keep the row and its boardings; leave it out of punctuality (the true count is unknown) | 7 |
| 12 | daily | Days nobody filed (absent rows, not zeros) | compared rows with a full date x mode calendar | Do not fill or zero; list in clean/unfiled_slots.csv and mark on charts | 63 |
| 13 | daily | September 2026 is partial: two modes stopped filing | last filing date per mode; 18 of 36 slots from 22 Sept | Keep rows; exclude the month from comparisons and draw it as provisional | 102 |
| 14 | fares | Published total 'All tickets' filed beside its parts | summing every row gives exactly 200% | Remove total rows (after confirming parts equal them) | 72 |
