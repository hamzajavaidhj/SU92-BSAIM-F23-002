"""Part C. `python3 partC_maps.py` builds the maps.
`python3 partC_maps.py experiment "Reader name"` runs ONE real reader (repeat for 5 or more)."""
import sys, csv, time
from common import *
d = read("county_crime"); d["rate"] = d.crimes_reported/d.population*1e5
F_all = shapes(); F = [f for f in F_all if f["code"] in set(d.code)]
assert len(F) == 20 and len(F_all)-len(F) == 4 and set(d.code) <= {f["code"] for f in F_all}
d = d.set_index("code").loc[[f["code"] for f in F]].reset_index()
NOTE = SRC + " " + BOUND + "\nEqual-area projection. D21-D24 have no county record and are left out. Natural breaks, 5 classes."

def build():
    e = g.breaks(d.rate, "natural", 5)
    for tag, col, title, fmt in [("A", "crimes_reported", "Crimes reported (count)", "{:,.0f}"), ("B", "rate", "Crimes per 100,000 residents", "{:,.0f}")]:
        fig, ax = plt.subplots(figsize=(13, 12))
        g.choropleth(ax, F, dict(zip(d.code, d[col])), fmt=fmt, legend_title=title)
        names(ax, F, dict(zip(d.code, d.county)), fs=8)
        ax.set_title(f"Map {tag}", fontsize=14)
        save(fig, f"partC_map{tag}.png", NOTE)
    r = d.crimes_reported.corr(d.population)
    a = d.sort_values("crimes_reported", ascending=False).county.tolist(); b = d.sort_values("rate", ascending=False).county.tolist()
    moved = sum(abs(a.index(c)-b.index(c)) >= 3 for c in a)
    print(f"r(crimes, population) = {r:+.3f}\ntop 3 count {a[:3]}\ntop 3 rate  {b[:3]}\noverlap {len(set(a[:3]) & set(b[:3]))}; moved 3+ places: {moved}")

def experiment(reader):
    from PIL import Image
    valid = {c.lower(): c for c in d.county}
    def ask(tag):
        input(f"\nPress Enter to show Map {tag} ONLY."); Image.open(HERE/f"partC_map{tag}.png").show(); t0 = time.perf_counter()
        while True:
            ans = [valid.get(x.strip().lower()) for x in input("Which three counties would you send extra police to? (comma separated): ").split(",")]
            if len(ans) == 3 and all(ans) and len(set(ans)) == 3: break
            print("Type three different county names from the map.")
        why = input("Why? "); return ans, why, round(time.perf_counter()-t0, 1)
    A, whyA, tA = ask("A"); input("Close Map A, then press Enter."); B, whyB, tB = ask("B")
    out = HERE/"partC_reader_results.csv"; new = not out.exists()
    with open(out, "a", newline="") as fh:
        w = csv.writer(fh)
        if new: w.writerow(["reader", "map_A_three", "why_A", "seconds_A", "map_B_three", "why_B", "seconds_B", "overlap"])
        w.writerow([reader, "; ".join(A), whyA, tA, "; ".join(B), whyB, tB, len(set(A) & set(B))])
    r = pd.read_csv(out); print(f"Readers so far: {len(r)}; mean overlap {r.overlap.mean():.2f}")

if __name__ == "__main__":
    build()
    if len(sys.argv) > 2 and sys.argv[1] == "experiment": experiment(sys.argv[2])
