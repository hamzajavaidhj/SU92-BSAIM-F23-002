Week 4 submission. Run from this folder (pip install pandas numpy matplotlib scipy statsmodels squarify pillow reportlab):
  python3 partA_charts.py ; python3 partB_windows.py ; python3 partC_shares.py ; python3 partD_figure.py ; python3 partF_cycle.py ; python3 make_pdfs.py
STILL TO DO BY YOU: Part C experiment with a real person (see partC_answers.md), then rename the ZIP with your roll number.

Part F answer: Construction's seasonal swing did not grow when the level did in 2009: mean unemployment rose 72% (1,030 to 1,770 thousand)
while the swing fell 23% (655 to 502), so an additive model is reasonable. Caveat: in 2000-2008 alone level and swing correlate at 0.75,
so this rests mainly on the 2009 recession; residual spread is similar for both models (high/low-level ratio 1.07 additive, 0.93 multiplicative).
Data: US BLS, via vega-datasets unemployment-across-industries.json, downloaded 2027-01-01. Audit: 122 months, no gaps or duplicates; 2010 has only 2 months.
