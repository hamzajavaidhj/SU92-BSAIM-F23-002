"""Shared loading for Week 5. Synthetic course data (CDB601220)."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import geolib as g

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
COLS = ["gdp_pc", "healthcare_access", "urban_pct", "median_age", "cases_per_100k"]
SRC = "Synthetic course data, CDB601220 Week 5 (repository copy retrieved 2027-01-01)."
BOUND = "Boundaries: CDB601220 fictional federation GeoJSON (no boundary year published; retrieved 2027-01-01)."
g.style_defaults()
BLUE, ORANGE, GREEN = g.PALETTE["series"]; GREY = g.PALETTE["muted"]
REGION_COL = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]

def read(name): return pd.read_csv(DATA / f"{name}.csv")
def shapes(name="districts"): return g.read_geojson(DATA / f"{name}.geojson")

def corr_chain(df, cols):
    """Same greedy rule as geolib.corr_chain, which raises on pandas 3 (read-only array)."""
    r = df[cols].corr().abs().to_numpy().copy(); np.fill_diagonal(r, 0)
    i, j = np.unravel_index(r.argmax(), r.shape); order = [i, j]
    while len(order) < len(cols):
        order.append(max((k for k in range(len(cols)) if k not in order), key=lambda k: r[order[-1], k]))
    return [cols[k] for k in order]

def district_data():
    d = read("district_health"); F = shapes()
    codes = [f["code"] for f in F]
    failed = len(set(codes) ^ set(d.code))
    d = d.set_index("code").loc[codes].reset_index()
    d["rate"] = d.cases / d.population * 1e5
    return d, F, failed

def names(ax, feats, text, fs=6, color="black", projection="equal_area"):
    lat_ts = g._collection_lat_ts(feats)
    for f in feats:
        lon, lat = g.representative_point(f["ring"])
        x, y = g.equal_area_xy(lon, lat, lat_ts=lat_ts)
        ax.text(x, y, text[f["code"]], ha="center", va="center", fontsize=fs, color=color, zorder=8,
                bbox=dict(fc="white", alpha=.7, ec="none", pad=.5))

def save(fig, name, note=SRC):
    fig.text(0.01, -0.01, note, fontsize=7, va="top")
    fig.savefig(HERE / name, dpi=300, bbox_inches="tight"); plt.close(fig)
