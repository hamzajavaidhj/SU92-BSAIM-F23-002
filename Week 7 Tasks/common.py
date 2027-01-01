"""Shared settings for Parts A-D: paths, one colour/marker per mode, helpers."""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent      # no machine-specific paths
DATA, CLEAN = HERE / "data", HERE / "clean"
MODES = ["Metro", "BRT", "Bus", "Ferry"]
# Hue always means mode. Marker repeats it (redundant coding).
COLOUR = dict(zip(MODES, ["#0072B2", "#D55E00", "#009E73", "#332288"]))
MARKER = dict(zip(MODES, ["o", "s", "^", "D"]))
MAP_CMAP = "Greys"                          # lightness only, never a mode hue
LAST_COMPLETE = "2026-08"                   # 2026-09 is a partial month
SOURCE = "Source: Federal Transit Authority files (synthetic, CDB601220)."

# One entry per Task D panel, used by channel_conflicts().
CHANNEL_PLAN = [
    {"panel": "verdict", "x": "on-time change", "y": "component"},
    {"panel": "modes", "x": "on-time %", "y": "mode", "hue": "mode", "shape": "mode"},
    {"panel": "map", "lightness": "boardings per 1,000 residents"},
    {"panel": "districts", "x": "boardings per 1,000 residents", "y": "district"},
    {"panel": "fares", "x": "PKR change", "y": "cause"},
]


def on_time(df):
    """Punctuality = sum(on time) / sum(operated). Impossible rows left out."""
    ok = df[df.valid_punctuality]
    return 100 * ok.trips_on_time.sum() / ok.trips_operated.sum()


def load(name):
    return pd.read_csv(CLEAN / name, parse_dates=["date"] if name == "ridership_daily.csv" else None)
