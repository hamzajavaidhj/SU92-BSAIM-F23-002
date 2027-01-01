"""Bonus D1: interactive version of chart 1. Writes partD_interactive.html."""
from pathlib import Path
import pandas as pd
import plotly.express as px

HERE = Path(__file__).resolve().parent
d = pd.read_csv(HERE / "clean/grid_daily.csv", parse_dates=["date"])
fig = px.line(d, x="date", y="outage_minutes", color="zone",
              labels={"date": "Reporting day", "outage_minutes": "Interruption minutes filed"},
              title="Daily interruption minutes by zone (gaps = no return filed)")
fig.update_traces(connectgaps=False, line_width=1)
fig.update_xaxes(rangeslider_visible=True)
fig.update_yaxes(rangemode="tozero")
fig.add_annotation(text="Source: grid_daily.csv (synthetic, CDB601220). Daily values, no smoothing.",
                   xref="paper", yref="paper", x=0, y=1.06, showarrow=False)
fig.write_html(HERE / "partD_interactive.html", include_plotlyjs=True)
(HERE / "partD_note.md").write_text(
    "The interaction lets a reader isolate a zone, zoom a date range and read the exact value for any day.\n"
    "It also lets them zoom into a short, unlucky window and present it as if it were the zone's normal performance.\n", encoding="utf-8")
