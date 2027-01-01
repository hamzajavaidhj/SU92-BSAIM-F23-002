"""Part C. Run `python3 partC_shares.py` for the tests and stimuli,
   `python3 partC_shares.py experiment "Reader name"` to run it on a real person."""
import sys, time, csv
from common import *
from tslib import exclusivity_check
style_defaults()
s = pd.read_csv(DATA/"shares_eight.csv")
TRUE = "".join(s.sort_values("share_pct", ascending=False).slice)

def legality():
    d = pd.read_csv(DATA/"case08_channel_attrib.csv")
    ex = exclusivity_check(d, [c for c in d if c.startswith("touch_")])
    print("C1a touch flags:", ex["sum_pct"], "% total,", ex["n_multi"], "multi-touch. NOT exclusive: no pie; separate bars only.")
    assert abs(s.share_pct.sum()-100) < 1e-6
    print("C1b shares_eight: exclusive, sums to 100, whole = top-8 net revenue. Pie legal; bar better.")
    q = pd.read_csv(DATA/"case09_premium_share.csv").iloc[-1]
    print(f"C1c 2025Q4 premium {q.premium_revenue_pkr_m}/{q.total_revenue_pkr_m}: exclusive, meaningful whole. Pie or bar legal, IF share is the question (for 'is premium growing?' show amounts).")

def stimuli():
    base = [PALETTE["series"][0], "#56B4E9", PALETTE["series"][1], "#E69F00", PALETTE["series"][2], "#F0E442", PALETTE["series_4th"], PALETTE["muted"]]
    fig, ax = plt.subplots(figsize=(6, 6)); ax.pie(s.share_pct, labels=s.slice, colors=base, startangle=90, counterclock=False)
    fig.savefig(HERE/"stimulus_pie.png", dpi=300, bbox_inches="tight"); plt.close(fig)
    t = s.sort_values("share_pct")
    fig, ax = plt.subplots(figsize=(7, 4.5)); ax.barh(t.slice, t.share_pct, color=PALETTE["series"][0]); ax.set_xticks([]); ax.grid(False)
    ax.spines[["top","right","bottom"]].set_visible(False)
    fig.savefig(HERE/"stimulus_bar.png", dpi=300, bbox_inches="tight"); plt.close(fig)

def score(ans):
    return [(c, i+1) for i, c in enumerate(TRUE) if i >= len(ans) or ans[i] != c]

def experiment(reader):
    from PIL import Image
    rows = []
    for name in ("pie", "bar"):
        input(f"\nPress Enter to show the {name} chart. The timer starts immediately.")
        img = Image.open(HERE/f"stimulus_{name}.png")
        t0 = time.perf_counter(); img.show()
        while True:
            ans = input("Type the letters A-H, largest first: ").upper().replace(" ","").replace(",","")
            if sorted(ans) == list("ABCDEFGH"): break
            print("Use each of A-H exactly once.")
        sec = time.perf_counter()-t0
        wrong = score(ans); rows.append([name, reader, ans, round(sec,2), len(wrong), " ".join(f"{c}@rank{r}" for c,r in wrong)])
    with open(HERE/"pie_ranking_results.csv","w",newline="") as f:
        w = csv.writer(f); w.writerow(["stimulus","reader","order","seconds","n_wrong","wrong_positions"]); w.writerows(rows)
    for r in rows: print(r)
    print("True order:", TRUE)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "experiment":
        stimuli(); experiment(sys.argv[2])
    else:
        legality(); stimuli()
