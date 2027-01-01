from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, PageBreak, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from PIL import Image as P
import pandas as pd
from pathlib import Path
HERE = Path(__file__).resolve().parent
ss = getSampleStyleSheet()
H = ss["Heading2"]; B = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=12)
def pic(p, w, mh):
    iw, ih = P.open(p).size; k = min(w/iw, mh/ih); return Image(str(p), iw*k, ih*k)
cases = [
("1. Radius where area was meant", "Population and healthcare access are unrelated; big countries are everywhere.",
 "'Population really is unrelated.' The correlation is weak (r = 0.21), but that does not make the chart honest: small countries cannot be seen at all.",
 "Size. s is already area, so s = pop**2 makes area grow with population squared. Largest/smallest area is 346,921x, not 589x (589 is the population ratio, and the drawn DIAMETER ratio; the brief's self-check says area). 9 countries under 2 M get under 4 pt^2; 3 get under 1 pt^2.", "s proportional to population, with a legend."),
("2. Raw counts", "The outbreak is concentrated in D17, D13 and D09.", "'Those districts really have most cases.' True for counts, but it is not where an individual's risk is highest.",
 "Lightness carries a count. r(cases, population) = +0.986, so the map is a population map. By rate the top three are D19, D20, D21: no overlap.", "Cases per 100,000 on an equal-area map."),
("3. Min-max scaling with an outlier", "GDP per capita barely varies.", "'The countries really are similar.' The middle half runs from $1,515 to $4,868, and the full range is 425-fold.",
 "Vertical position on the gdp_pc axis. One value, 9.2x the second largest, sets the top of the scale: 58 of 60 fall below 0.10, median 0.017.", "Percentile-rank scaling (keeps order, gives up gap sizes; declared)."),
("4. Axis order", "Healthcare access and case rate are unrelated.", "'The correlation is weak.' r = -0.799, the strongest negative pair.",
 "Adjacency. The two axes are three apart, and a parallel coordinates plot only shows relationships between neighbours.", "Greedy |r| order puts them side by side, giving the X-shaped crossing."),
("5. Quantile classes over noise", "There is a five-level gradient in incidence.", "'The ramp or palette is wrong.' The ramp is sequential and fine.",
 "Classification. Quantiles always fill five classes. The whole range is 31.07-33.40 (7.2% of the mean), and every district is within the 95% Poisson band (largest |z| = 0.58).", "Funnel plot: no district differs from the pooled rate."),
("6. Small numbers", "U32 is a hotspot at 4.7x the national rate.", "'The arithmetic is wrong.' 9/22,000 is 40.9 per 100,000; pooled is 8.72.",
 "A rate ranking hides the denominator. About 1.9 cases were expected. The 10 units over 100,000 people lie between 5.5 and 12.0. U32 is the only unit outside the 95% limits. Honest caveat: for one unit of this size, 9 or more cases has probability about 0.0002, so this is an unusual draw; the data dictionary states all units share one true rate, so it is noise here. In real data it would justify a check, not a headline.", "Funnel plot with population on x."),
("7. Modifiable areal unit problem", "Income and case rate are only weakly related (r = -0.31).", "'A few districts drive it, so just use more aggregated data.' Aggregating changes the answer rather than settling it.",
 "Boundaries. The same people give r = -0.31 in 24 districts, -0.75 in 6 zones, and about -0.29 in the alternative 24 units (estimated by area weighting, assuming even density within a district). Fewer units, stronger r.", "Report the coefficient with its units, and show the other zonings."),
("8. Land stands in for people", "This is a rural outbreak: much of the map is dark.", "'The rates must be higher in rural areas.' r(density, rate) = 0.001.",
 "Area. The top two classes (9 districts) cover 31.2% of land, 26.5% of residents and 33.0% of cases. Readers weigh places by ink: the five most populous districts are 12.6% of land but 59.9% of people.", "Circles sized by residents, shaded by the same rate classes."),
("9. Radar area depends on axis order", "Region A is stronger because its shape is bigger.", "'A's mean is higher.' Only by 0.33 points (62.3 vs 62.0).",
 "Angle and enclosed area. Area uses products of neighbouring values. Of 60 distinct axis orders, A is larger in 39 and B in 21.", "Dot plot on one 0-100 scale."),
]
story = []
for i, (t, c, d, m, r) in enumerate(cases, 1):
    story += [Paragraph(t, H), Paragraph(f"<b>Conclusion invited:</b> {c}", B), Paragraph(f"<b>Decoy, ruled out:</b> {d}", B), Paragraph(f"<b>Mechanism:</b> {m}", B),
              Paragraph(f"<b>Redesign:</b> {r}", B), Spacer(1, 6), pic(HERE/f"case{i:02d}.png", 780, 370), PageBreak()]
SimpleDocTemplate(str(HERE/"partA_diagnosis.pdf"), pagesize=landscape(A4), leftMargin=30, rightMargin=30, topMargin=20, bottomMargin=20).build(story[:-1])

res = HERE/"partC_reader_results.csv"
if res.exists():
    r = pd.read_csv(res); reader = f"In Part C, {len(r)} reader(s) had a mean overlap of {r.overlap.mean():.2f} out of 3 between the two maps."
else:
    reader = "Part C reader results: NOT YET COLLECTED."
S = ParagraphStyle("s", parent=B, fontSize=9.5, leading=12.5, spaceAfter=4)
E_ = [Paragraph("Week 5, Part E: Justification (synthetic course data, CDB601220)", H)]
for head, body in [
 ("1. Channels", ["x = GDP per capita (log) and y = healthcare access: the two values compared most precisely get position.",
   "Area = population: only a rough magnitude is needed. Area is proportional to population (4 to 2,356 pt^2), with a legend.",
   "Hue = region: six categories, identity only. The GDP outlier is kept on a log axis and labelled."]),
 ("2. Parallel coordinates", ["Percentile-rank scaling, because one GDP value would flatten min-max. The cost is that gap sizes are lost.",
   "Order: greedy by |r|, fixed by rule: access, cases, urban, median age, GDP. Brushed region: Borealis, which has the highest mean case rate (115.1).",
   "Relationships: access to cases crosses (r = -0.80); urban to median age runs mostly level (r = 0.64).",
   "Beyond a scatter matrix: one country's whole profile can be followed. Borealis lines can be traced across all five variables at once, and they do not share one profile."]),
 ("3. Spatial decisions", ["<b>Denominator:</b> residents, because the question is each person's risk.",
   "<b>Classes:</b> five natural breaks (GVF 0.969, tied with equal interval; quantile 0.908), which keeps similar rates together. Breaks are printed.",
   "<b>Projection:</b> Lambert cylindrical equal-area, because colour fills area. Mercator would inflate areas 1.24x to 1.49x here.",
   "<b>Stability and suppression:</b> nothing suppressed; the smallest district has 468,000 people and 186 cases. 20 of 24 rates fall outside the 95% limits of the national rate."]),
 ("4. Counterfactual", ["A raw-count map would have darkened Qilabad (D17, 5,588 cases), Mehrabad (D13) and Ilyaspur (D09), pointing at the residents of populous districts. Per resident the highest are Sibbi East (76.5), Tarmak (74.2) and Ushkan (68.8), none of which are in the count top three. Repeated count maps would give Qilabad a reputation its rate (51.0, below the national 52.8) does not support, while the north went without help. " + reader])]:
    E_.append(Paragraph(f"<b>{head}</b>", S)); E_ += [Paragraph(x, S) for x in body]
SimpleDocTemplate(str(HERE/"partE_justification.pdf"), pagesize=A4, leftMargin=40, rightMargin=40, topMargin=30, bottomMargin=30).build(E_)
