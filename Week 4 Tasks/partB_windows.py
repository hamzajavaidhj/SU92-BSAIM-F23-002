"""Part B: windows, smoothers, decomposition, lag, and start/window sensitivity."""
from common import *
from tslib import window_report, lag_at_turn
from statsmodels.tsa.seasonal import seasonal_decompose
h, daily, log = load_sessions()
filled = daily.interpolate("time")   # only where a method cannot accept NaN
print(f"Daily series {daily.index[0].date()} to {daily.index[-1].date()}, {daily.isna().sum()} days never recorded")
print("\nB1\n", window_report(daily, (7, 28, 91)).to_string(index=False))
print("7 removes the weekly cycle; 28 also flattens monthly movement; 91 flattens the season. Chosen: 7, centred.")
d = "2024-11-29"
print("\nB2  raw", round(daily[d]), "| fortnight median", round(daily["2024-11-22":"2024-12-06"].median()))
print("14d centred mean  ", round(daily.rolling(14, center=True, min_periods=7).mean()[d]))
print("14d centred median", round(daily.rolling(14, center=True, min_periods=7).median()[d]))
print("EWMA span=14      ", round(daily.ewm(span=14).mean()[d]))
dec = seasonal_decompose(filled, model="additive", period=7)
print(f"\nB3  weekly peak-to-trough {dec.seasonal.max()-dec.seasonal.min():,.0f} sessions/day")
i = dec.resid.abs().idxmax(); print(f"largest residual {i.date()} = {dec.resid[i]:,.0f}")
try:
    seasonal_decompose(filled, model="additive", period=365)
except ValueError as e:
    print("period=365 cannot run:", e)
lg = lag_at_turn(filled, 31, how="min")
print(f"\nB4  minimum: trailing {lg['trailing_turn'].date()}, centred {lg['centred_turn'].date()}, lag {lg['lag_periods']} d, half-window {lg['half_window']}")
rows = []
for m in pd.date_range("2024-04-01", periods=12, freq="MS"):
    for w in (7, 14, 28, 56, 91):
        y = daily[m:m + pd.Timedelta(days=w-1)].dropna()
        slope = np.polyfit((y.index - y.index[0]).days, y, 1)[0]
        rows.append((m.strftime("%Y-%m"), w, slope))
r = pd.DataFrame(rows, columns=["start", "window_days", "slope"]); r.to_csv(HERE/"partB_slopes.csv", index=False)
print(f"\nB5  {len(r)} combinations: rising {(r.slope>0).sum()}, falling {(r.slope<0).sum()}")
print("(window = length of the date span fitted, starting on the 1st of each of the first 12 months)")
