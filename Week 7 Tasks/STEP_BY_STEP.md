# Step by step (your own guide - not part of the hand-in)

## Step 0 - set up
    git clone https://github.com/UsmarHaider/data-visualization
    cd data-visualization/week7/assignments
    # unzip the solution here, then:
    pip install -r requirements.txt
    python selfcheck.py

## Step 1 - Task A: clean (`python partA_process.py`)
Open `partA_audit.txt`. Fourteen kinds of defect:
- Register (5): bad codes, extra D00 row, fraction percentages, boardings in thousands, road_km = -1
- Routes (3): BRT spelled three ways, 999 punctuality, 0.0 cost recovery
- Daily (5): two date formats, 30 repeated rows, 7 impossible rows, 63 unfiled days, partial Sep 2026
- Fare (1): total rows mixed with parts

## Step 2 - Task B: four charts (`python partB_charts.py`)
Trend, composition, map, relationship.

## Step 3 - Task C: interaction (`python partC_interactive.py`)
Untick a mode, move the month slider, press Reset. Then read `partC_contract.md`.

## Step 4 - Task D: dashboard (`python partD_screen.py`)
## Step 5 - Task E: read `partE_note.md`
## Step 6 - Task F: `python partF_real_data.py`

## Questions sir may ask
**Why did punctuality rise if every mode fell?** More departures are now Metro, which is the most punctual.
Within modes -1.10 points, mix +2.82, total +1.73.

**Why not average the daily percentages?** Quiet days would count as much as busy days. Add the counts, then divide.

**Why per 1,000 residents?** Raw counts mostly show where people live (r = 0.945).

**Why did revenue grow faster than journeys?** Journeys moved to Metro, which earns more per journey.
Fares per journey hardly changed.

**Boarding or journey?** Each vehicle entered is a boarding; the whole trip is one journey (ratio about 1.30).
