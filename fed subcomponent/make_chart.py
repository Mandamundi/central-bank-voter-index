"""Chart for the US - MM AI FOMC Voter Hawkish-Dovish Index and Subindexes (MacroMicro style).

    fed_speech_index/.venv/bin/python "fed subcomponent/make_chart.py"      # from the repository root

Reads the published files that the daily job builds (fed_speech_index/build_index.py and build_subindexes.py):
  fed_speech_index/output/fed_speech_index.csv
  fed_speech_index/output/fomc_voter_hawkish_dovish_subindexes.csv
Writes output/fomc_voter_hawkish_dovish_subindexes.png: the Hawkish-Dovish Index on top, the three subindexes below.
"""
from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PUBLISHED = ROOT / "fed_speech_index" / "output"
OUT = HERE / "output"
START = "2008-01-01"

SUBINDEXES = [("inflation_concern", "Inflation Concern"), ("labor_tightness", "Labor Tightness"),
              ("policy_accommodation", "Policy Accommodation")]
COLORS = {"inflation_concern": "#e9573f", "labor_tightness": "#3bafda", "policy_accommodation": "#7d5b4f"}
NAVY, TEXT, MUTED, GRID, BASE = "#3b3f4f", "#333333", "#666666", "#e6e6e6", "#d8d8d8"
TIGHT_BAND, EASE_BAND = "#fbe3de", "#dff1f8"


def read(path: Path) -> dict[str, dict]:
    return {r["date"]: r for r in csv.DictReader(open(path, encoding="utf-8")) if r["date"] >= START}


def rate_cycles() -> list[tuple[dt.date, dt.date, int]]:
    rows = list(csv.DictReader(open(ROOT / "fed_speech_index/data/fed_funds.csv")))
    mid = lambda s: sum(float(x) for x in s.split("-")) / len(s.split("-"))  # noqa: E731
    out = []
    for prev, cur in zip(rows, rows[1:]):
        day, s = dt.date.fromisoformat(cur["date"]), (mid(cur["level"]) > mid(prev["level"])) - (mid(cur["level"]) < mid(prev["level"]))
        if s == 0 or cur["date"] < START:
            continue
        if out and out[-1][2] == s and (day - out[-1][1]).days < 400:
            out[-1][1] = day
        else:
            out.append([day, day, s])
    return [tuple(c) for c in out]


def chart(series: dict[str, list[tuple[dt.date, float]]], path: Path) -> None:
    plt.rcParams.update({
        "font.family": ["Lato", "Arial Unicode MS", "DejaVu Sans"], "font.size": 10, "text.color": TEXT,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": BASE,
        "axes.linewidth": 0.8, "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False})
    W, H, DPI = 9.6, 6.35, 200
    fig, (top, bot) = plt.subplots(2, 1, figsize=(W, H), dpi=DPI, sharex=True, gridspec_kw={"height_ratios": [1, 1.25]})
    fig.patch.set_facecolor("white")
    fig.text(0.5, 0.962, "US - MM AI FOMC Voter Hawkish-Dovish Index and Subindexes", ha="center", fontsize=17, color=TEXT)
    fig.text(0.5, 0.925, "MacroMicro.me | MacroMicro", ha="center", fontsize=12, color=MUTED)
    mark = HERE / "assets" / "mm-watermark.png"
    if mark.exists():
        fig.figimage(mpimg.imread(mark), xo=int(0.13 * W * DPI), yo=int(0.66 * H * DPI), zorder=0.5)
    for ax in (top, bot):
        ax.set_facecolor("none")
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.axhline(50, color="#999999", lw=0.9, ls="--", zorder=1)
        ax.tick_params(labelsize=9)
        for a, b, s in rate_cycles():
            ax.axvspan(a, max(b, a + dt.timedelta(days=25)), color=TIGHT_BAND if s > 0 else EASE_BAND, lw=0, zorder=0)
    d, v = zip(*series["voter_index"])
    top.plot(d, v, color=NAVY, lw=1.6)
    top.set_title("Hawkish-Dovish Index (above 50 = hawkish)", fontsize=11, loc="left", color=TEXT)
    handles = []
    for col, label in SUBINDEXES:
        d, v = zip(*series[col])
        handles.append(bot.plot(d, v, color=COLORS[col], lw=1.5, label=label)[0])
    bot.set_title("Subindexes (above 50 = hawkish pressure)", fontsize=11, loc="left", color=TEXT)
    bot.xaxis.set_major_locator(mdates.YearLocator(2))
    bot.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    bot.set_xlim(dt.date(2008, 1, 1), max(d) + dt.timedelta(days=60))
    fig.legend(handles, [h.get_label() for h in handles], loc="lower center", bbox_to_anchor=(0.5, 0.045), ncol=3,
               frameon=False, prop={"weight": "bold", "size": 11}, handlelength=1.4, columnspacing=1.6)
    fig.text(0.08, 0.012, "Shading: red = Fed hiking, blue = Fed cutting. Source: FOMC voters' speeches, scored by LLM; "
             "MacroMicro.", fontsize=8, color=MUTED)
    fig.subplots_adjust(left=0.06, right=0.97, top=0.86, bottom=0.13, hspace=0.25)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    top = read(PUBLISHED / "fed_speech_index.csv")
    sub = read(PUBLISHED / "fomc_voter_hawkish_dovish_subindexes.csv")
    day = dt.date.fromisoformat
    series = {"voter_index": [(day(d), float(r["index"])) for d, r in sorted(top.items())]}
    for col, _ in SUBINDEXES:
        series[col] = [(day(d), float(r[col])) for d, r in sorted(sub.items()) if r[col]]
    chart(series, OUT / "fomc_voter_hawkish_dovish_subindexes.png")
    print("chart through", max(series["inflation_concern"])[0])


if __name__ == "__main__":
    main()
