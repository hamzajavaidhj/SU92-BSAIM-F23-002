# Part F1 - real data: CTA daily boardings

Source: Chicago Transit Authority, *Ridership - Daily Boarding Totals* (dataset 6iiy-9s97), copy from
github.com/ageron/data, downloaded 2027-01-01.

**Named defect:** 62 dates are filed twice with identical values (all of October 2011 and July 2014).
Summing the raw file makes October 2011 2.00x too high.

| What | How detected | Rule | Rows |
|---|---|---|---|
| Duplicate days | identical full rows | keep the first copy | 62 |
| File not in date order | date column not monotonic | parse %m/%d/%Y and sort | all |
| 2021 ends on 30 Nov | last date | compare January-November only | - |
