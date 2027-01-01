# Task C note

**Reader:** the National Grid Authority board member voting on the reliability budget split.

**Message:** Per household, supply is worst in D12 Lashkar (50.9), D11 Kotla (50.8), D13 Mehrabad (50.3), against a national pooled rate of 43.7 interruptions per 1,000 households.

**Parameters and reasons**
- Denominator: billed households, because interruptions are experienced by connections, not by people or land.
- Classes: Jenks, 5, because it groups similar rates together. Edges: 30.4, 33.5, 36.2, 42.7, 45.8, 50.9.
- Projection: Lambert cylindrical equal-area, so ink on the map is proportional to land area.
- Scheme: one sequential blue; darker means worse. Bars start at zero and are sorted by rate.
- Window: the register's 12 months. No district suppressed or merged.

**Counterfactual.** A raw-count version would point to D17 Qilabad (40.4), D13 Mehrabad (50.3), D24 Zhobara (42.5). Count is almost entirely household numbers (r = +0.991; for rate r = +0.175).
Funding by count would take money away from D12 Lashkar (50.9), D11 Kotla (50.8).
Only D13 Mehrabad (50.3) is on both lists: it is there because its rate is high as well as its size, not because of size alone.

**Caveats.** This measures frequency, not duration (duration is missing for two districts). The map under-represents populous small districts, so the bar chart carries the comparison.
