from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, PageBreak, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from PIL import Image as P
ss = getSampleStyleSheet()
H = ss["Heading2"]; B = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=12.5)
def pic(path, w, maxh):
    iw, ih = P.open(path).size; k = min(w/iw, maxh/ih); return Image(path, iw*k, ih*k)
# (title, conclusion, decoy, mechanism, redesign)
cases = [
("1. Text-sorted dates", "Orders follow an annual cycle and collapse every year.", "'The cycle is real seasonality.' In calendar order there are 0 month-on-month falls: 4,200 rises to 6,405.",
 "The month column is text written YYYY-M, so sorting is lexicographic: 2024-10, -11 and -12 come before 2024-2. Both 'collapses' (958 and 978) are where the sort jumps from month 12 back to month 2.",
 "Parse with format %Y-%m, sort, plot on a date axis."),
("2. Missing days hidden by row number", "Sales grew steadily by 22% over the quarter.", "'69 days of data is just noisy.' Noise cannot explain a level change held on both sides: mean 196.2 before, 252.3 after.",
 "69 rows cover 90 days. 21 consecutive days (3-23 Feb 2025) were not recorded. Plotting by row number removes the gap, and a straight line turns one step (+28.6%) into 'steady growth'. Slopes within each side are small (-0.16 and +0.23 PKR k per trading day). The file does not say why sales stopped or stepped up.",
 "Real date axis, gap shaded, separate mean for each side."),
("3. A level was summed", "Peak load jumped 43% overnight on 1 July.", "'Demand really rose (campaign, launch).' Mean bytes served per recorded hour did not rise (1.06M June, 1.04M July).",
 "concurrent_users is a level. June has 12-20 recorded hours a day (mean 16.4), July has 24, so the daily SUM counts readings, not users: 8,782 to 12,543. The mean is 535.9 to 522.6 (slightly down) and the mean daily peak 779 to 808.",
 "Daily mean and maximum, with hours recorded per day shown."),
("4. Trailing-mean lag", "The new checkout flow started working on 7 September.", "'The upturn is just noise.' It is sustained to the end of November and also appears with a 7-day centred mean (turn on 26 August).",
 "A 31-day trailing mean plotted at day t averages days t-30 to t, so it finds a turn about half a window late. Trailing minimum 7 Sep, centred minimum 23 Aug: a 15-day lag (half-window 15). Whatever went live on 7 September cannot be assumed to be the cause.",
 "Centred 31-day mean for the retrospective reading."),
("5. Window starts at the seasonal peak", "Revenue is in sustained decline.", "Not a truncated axis (it starts at zero), and not too little data (36 complete months exist, 29 of them left out).",
 "May is the annual peak and November the trough. May-Nov 2024 also fell (-42.8%). Every month May-Nov 2025 is 5.9% to 12.9% above the same month of 2024, and annual revenue rose 1,254.7, 1,361.9, 1,496.3 PKR m.",
 "Three years overlaid by month."),
("6. Incomplete final period", "Orders collapsed in October.", "'October is seasonally weak.' The daily rate did not fall at all.",
 "The extract ends on 11 October, so a monthly sum compares 11 days with 30. Per day: September 360.2, October 367.4. Like for like (days 1-11): 3,975 in September, 4,041 in October.",
 "Mean orders per day, partial month hatched and labelled."),
("7. Moving baseline in a stacked area", "Product D has become erratic since mid-2024.", "'D really is volatile.' D is the steadiest line: standard deviation of monthly changes 2.0, against B's 45.8.",
 "D sits on top of A+B+C, so its edges carry their movement. B, second from the bottom, causes it: its monthly changes correlate 0.98 with changes in the total. D itself rose smoothly, mean 96.9 (2023) to 104.3 (2025).",
 "One panel per product on a shared zero-based scale."),
("8. Non-exclusive parts", "Paid search drives 43% of customers.", "'The sample is too small.' n = 4,000. The problem is the definition of the parts.",
 "The four percentages add to 131.0%: 1,105 customers (27.6%) were touched by two or more channels. The pie silently rescales them to 100%. Search alone accounts for only 25.9% of customers. A touch is also not proof that the channel caused the purchase.",
 "Bars (not a whole): any touch beside this-channel-only."),
("9. Rising share of a falling total (incomplete chart)", "Premium is doing better than ever.", "Not a truncated axis: it starts at zero. The shares are also arithmetically right.",
 "Premium revenue fell 5.0% (240 to 228 PKR m). The total fell 40.0% and everything else 51.1%. The share rises because the denominator collapsed.",
 "Keep the share, and show premium and other revenue in PKR beside it."),
]
doc = SimpleDocTemplate("partA_diagnosis.pdf", pagesize=landscape(A4), leftMargin=30, rightMargin=30, topMargin=25, bottomMargin=25)
story = []
for i, (t, c, d, m, r) in enumerate(cases, 1):
    story += [Paragraph(t, H), Paragraph(f"<b>Conclusion invited:</b> {c}", B), Paragraph(f"<b>Decoy, ruled out:</b> {d}", B),
              Paragraph(f"<b>Mechanism:</b> {m}", B), Paragraph(f"<b>Redesign (right-hand chart):</b> {r}", B), Spacer(1, 6), pic(f"case{i:02d}.png", 780, 340), PageBreak()]
doc.build(story[:-1])

S = ParagraphStyle("s", parent=B, fontSize=9, leading=11.5, spaceAfter=3)
E_ = [Paragraph("Week 4, Part E: Justification (synthetic course data, CDB601220)", H)]
def h(t): E_.append(Paragraph(f"<b>{t}</b>", S))
def p(t): E_.append(Paragraph(t, S))
h("1. Panels")
p("<b>1. Is traffic really growing?</b> Line: position on a common scale, time on x. Raw series grey, signal blue (one pop-out).")
p("<b>2. When in the week do people visit?</b> Day x hour heatmap: two ordered positions, one sequential hue (lightness), no midpoint.")
p("<b>3. Where is the revenue mass?</b> Treemap: containment shows category, area shows size. Area is weak, so values are printed.")
p("<b>4. By how much do sub-categories differ?</b> Sorted bars from zero: position/length, the strongest channel.")
h("2. Time decisions")
p("<b>Parse:</b> two logger formats parsed separately and explicitly: YYYY-MM-DD HH:MM:SS (9,019 rows) and DD/MM/YYYY HH:MM (3,651). format='mixed' reads day-first rows month-first and stretches the span to Jan 2024 - Dec 2025; the correct span is 1 Apr 2024 - 11 Sep 2025.")
p("<b>Resolution and aggregation:</b> hourly to daily by sum, because sessions are a flow. <b>Window:</b> 7 days, to cancel the weekly cycle. <b>Centred,</b> because this is a retrospective review and a trailing mean is late; the last days rest on fewer points. A 28-day centred mean does not change the direction (Apr-Aug year on year +45% with 28 days, +46% with 7).")
p("<b>Window statement:</b> the window follows from the weekly cycle (Part B1). The series is shown from its first recorded day; no start date was selected. Part B5 shows why this matters: of 60 start/span choices, 34 rise and 26 fall. The headline 43% compares median daily sessions for April-August, the full months present in both years. The 7-day mean is pulled up around Black Friday; a median would not be.")
h("3. Rows removed or changed")
p("<b>Duplicates:</b> identical timestamp, values and device (after normalising case): 286 removed, 12,670 to 12,384 rows.")
p("<b>Sentinels:</b> sessions = -1 set missing: 287 hours on 222 days (rows kept for orders and revenue). Each affected day is scaled to 24 h (mean valid hour x 24, at least 21 valid hours). This is an estimate: total 11,727,160 to about 12,001,705.")
p("<b>Gaps:</b> 312 hours (13 whole days) never recorded, counted on the hourly index; left as gaps. Interpolated only inside the Part B decomposition and lag calculations, which cannot take NaN. <b>Partial month:</b> September 2025 (11 days) shaded. <b>Device:</b> 6 spellings to 3; no rows removed.")
p("<b>Black Friday</b> (113,710) is a real event and is kept.")
h("4. Hierarchy")
p("No 'Other' bucket: all 8 sub-categories in 4 categories are shown. Depth cut at sub-category; the SKUs below are summed into their sub-category. One SKU listed under two parents: the Lifestyle/Wearables copy (14.83 PKR m) removed, keeping Audio. 7 negative-net SKUs (-1.07 PKR m) excluded from areas and shares, as negatives have no area. Total shown 1,712.45 PKR m (1,711.38 including negatives). All shares are within 0.23 points of shares_eight.csv.")
SimpleDocTemplate("partE_justification.pdf", pagesize=A4, leftMargin=40, rightMargin=40, topMargin=30, bottomMargin=30).build(E_)
