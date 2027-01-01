# Part C - interaction contract

Run: `python partC_interactive.py` (needs a desktop window). Default state: `partC_default.png`.

**Default state.** "From Apr-Jun 2025 to Jun-Aug 2026 the network figure rose 2.02 points, but all four
modes became less punctual: service within modes -1.38, change of mix +3.40."

| Control | Changes | Does not change | Way back |
|---|---|---|---|
| Mode tick boxes | Which mode lines are drawn | Network line, verdict, y-axis | Tick again, or Reset |
| Month-window slider | Months shown; verdict (first 3 vs last 3 months of the window) | y-axis, data, cleaning rules | Reset |
| Reset | Restores all modes and Apr 2025 - Aug 2026 | - | - |

**What the control must not invite.** A reader could zoom to a short or lucky window, or hide Bus and Metro,
then quote "punctuality is improving". What I did:

- The verdict always splits the network change into *within* and *mix*, using all four modes, whatever is hidden.
- Windows under 6 months give no verdict, only a warning.
- September 2026 (partial) cannot be selected. It appears only in the default view, hollow, dotted and shaded.
- Metro's 14-day filing gap (9-22 Feb 2026) stays shaded.
- The y-axis is fixed, so zooming cannot exaggerate a slope.

The modes are exclusive, so the mode filter cannot double count. There is deliberately no district filter:
routes serve several districts and the filtered views would add to 3.096 times the network total.
