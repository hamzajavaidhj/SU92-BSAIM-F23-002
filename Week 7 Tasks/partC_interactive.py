"""Task C: interactive punctuality trend.

    python partC_interactive.py          opens the window
    python partC_interactive.py --png    only writes partC_default.png and tests the controls

Controls: mode tick boxes, a month-window slider (complete months only), Reset.
"""
import sys

import matplotlib
if "--png" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, CheckButtons, RangeSlider

import dashlib
import vizlib
from common import COLOUR, HERE, LAST_COMPLETE, MODES, SOURCE, load
from partB_charts import draw_trend, monthly_on_time


class Explorer:
    def __init__(self):
        vizlib.style_defaults(dpi=100)
        self.daily = load("ridership_daily.csv")
        self.table = monthly_on_time(self.daily)
        self.months = [t.strftime("%Y-%m") for t in self.table.index]
        self.last = self.months.index(LAST_COMPLETE)      # Sep 2026 cannot be selected

        self.fig = plt.figure(figsize=(12, 7.2))
        self.ax = self.fig.add_axes([0.17, 0.27, 0.74, 0.55])
        self.title = self.fig.text(0.02, 0.965, "", fontsize=14, fontweight="bold", va="top")
        self.verdict = self.fig.text(0.02, 0.915, "", fontsize=10, va="top")
        box = self.fig.add_axes([0.02, 0.52, 0.09, 0.22], frameon=False)
        box.set_title("show lines", fontsize=9)
        self.checks = CheckButtons(box, MODES, [True] * 4,
                                   label_props={"color": [COLOUR[m] for m in MODES]})
        self.slider = RangeSlider(self.fig.add_axes([0.24, 0.15, 0.55, 0.03]), "months",
                                  0, self.last, valinit=(0, self.last), valstep=1)
        self.button = Button(self.fig.add_axes([0.02, 0.43, 0.09, 0.05]), "Reset")
        self.fig.text(0.02, 0.02, (
            "Tick boxes only hide lines; Network and the verdict always use all four modes.\n"
            "Verdict compares the first 3 and last 3 months of the window. Sep 2026 (partial, hollow) "
            "is outside the slider. Shaded: Metro filed nothing 9-22 Feb 2026.\n"
            "sum(on time) / sum(operated); 7 impossible rows excluded. " + SOURCE),
            fontsize=7.5, color=vizlib.PALETTE["ink_soft"])
        self.checks.on_clicked(lambda _: self.draw())
        self.slider.on_changed(lambda _: self.draw())
        self.button.on_clicked(lambda _: self.reset())
        self.draw()

    def window(self):
        return int(self.slider.val[0]), int(self.slider.val[1])

    def draw(self):
        lo, hi = self.window()
        shown = [m for m, on in zip(MODES, self.checks.get_status()) if on]
        self.ax.clear()
        draw_trend(self.ax, self.table, shown)
        self.ax.set_ylim(65, 100)                      # fixed: zoom never stretches y
        pad = __import__("pandas").Timedelta(days=15)
        end = self.table.index[hi if hi < self.last else -1]   # default also shows partial Sep
        self.ax.set_xlim(self.table.index[lo] - pad, end + 3 * pad)
        self.slider.valtext.set_text(f"{self.months[lo]} to {self.months[hi]}")
        self.title.set_text(f"Punctuality, {self.months[lo]} to {self.months[hi]}")
        self.result = self.compare(lo, hi)
        self.verdict.set_text(self.describe(self.result))
        self.fig.canvas.draw_idle()

    def compare(self, lo, hi):
        if hi - lo + 1 < 6:
            return None                                 # two 3-month blocks would overlap
        month = self.daily.date.dt.strftime("%Y-%m")
        ok = self.daily.valid_punctuality
        before = self.daily[ok & month.between(self.months[lo], self.months[lo + 2])]
        after = self.daily[ok & month.between(self.months[hi - 2], self.months[hi])]
        return dashlib.rate_decomposition(before, after, "mode", "trips_on_time", "trips_operated")

    @staticmethod
    def describe(r):
        if r is None:
            return "Window shorter than 6 months: too short to call a trend. Widen it or press Reset."
        falls = int((r["groups"].delta < 0).sum())
        return (f"Network {r['rate_before']:.2f}% → {r['rate_after']:.2f}% ({r['change']:+.2f} pts) "
                f"= service within modes {r['within']:+.2f} + change of mode mix {r['mix']:+.2f}.\n"
                f"{falls} of 4 modes became less punctual.")

    def reset(self):
        self.slider.set_val((0, self.last))
        for i, on in enumerate(self.checks.get_status()):
            if not on:
                self.checks.set_active(i)
        self.draw()


def main():
    app = Explorer()
    default = app.verdict.get_text()
    print("DEFAULT:", default)
    app.fig.savefig(HERE / "partC_default.png", dpi=300)
    if "--png" in sys.argv:                  # headless test of every control
        app.checks.set_active(0)
        assert "Metro" not in [l.get_label() for l in app.ax.lines]
        app.slider.set_val((0, 3))
        assert app.result is None
        app.slider.set_val((3, 14))
        print("window test:", app.verdict.get_text())
        app.reset()
        assert app.verdict.get_text() == default and all(app.checks.get_status())
        print("controls and reset: OK")
    else:
        plt.show()


if __name__ == "__main__":
    main()
