Week 5. pip install pandas numpy matplotlib scipy scikit-learn pillow reportlab
Run: partA_charts.py, partB_decisions.py, partC_maps.py, partD_bubble.py, partD_pcp.py, partD_choropleth.py, partF_map.py, make_pdfs.py

STILL TO DO (Part C): run with at least 5 real people, one at a time:
    python3 partC_maps.py experiment "Reader name"
Then run python3 make_pdfs.py again so the result goes into Part E, and add the sentence below your results.
Map A is a map of where crime reports (and so people) are; Map B is a map of reported crime per resident.

Notes to report:
- geolib.corr_chain() raises "read-only array" on pandas 3; common.py applies the same rule. geolib.py is unchanged.
- Case 1: s=pop**2 gives an area ratio of 346,921, not the 589 in the brief (589 is the diameter ratio).
- Mercator area inflation is sec^2(latitude); geolib's self-check/docstring use sec(latitude).
