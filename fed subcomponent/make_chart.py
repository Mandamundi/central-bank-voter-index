"""Chart for the US - MM AI FOMC Voter Hawkish-Dovish Index and Subindexes (MacroMicro style).

    fed_speech_index/.venv/bin/python "fed subcomponent/make_chart.py"      # from the repository root

Reads the published files that the daily job builds (fed_speech_index/build_index.py and build_subindexes.py):
  fed_speech_index/output/fed_speech_index.csv
  fed_speech_index/output/fomc_voter_hawkish_dovish_subindexes.csv
Writes output/fomc_voter_hawkish_dovish_subindexes.png, three panels:
  1. the Hawkish-Dovish Index (what voters want to do)
  2. Inflation Outlook and Labor Tightness (the economy as voters see it: what it calls for)
  3. Policy Restrictiveness (policy as voters see it: how much is already done)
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

LABELS = {"inflation_outlook": "Inflation Outlook", "labor_tightness": "Labor Tightness",
          "policy_restrictiveness": "Policy Restrictiveness"}
COLORS = {"inflation_outlook": "#e9573f", "labor_tightness": "#3bafda", "policy_restrictiveness": "#7d5b4f"}
NAVY, TEXT, MUTED, GRID, BASE = "#3b3f4f", "#333333", "#666666", "#e6e6e6", "#d8d8d8"
TIGHT_BAND, EASE_BAND = "#fbe3de", "#dff1f8"


def read(path: Path) -> dict[str, dict]:
    return {r["date"]: r for r in csv.DictReader(open(path, encoding="utf-8")) if r["date"] >= START}


def rate_cycles() -> list[tuple[dt.date, dt.date, int]]:
    rows = list(csv.DictReader(open(ROOT / "fed_speech_index/data/fed_funds.csv")))
    mid = lambda s: sum(float(x) for x in s.split("-")) / len(s.split("-"))  # noqa: E731
    out = []
    for prev, cur in zip(rows, rows[1:]):
        a, b = mid(prev["level"]), mid(cur["level"])
        day, s = dt.date.fromisoformat(cur["date"]), (b > a) - (b < a)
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
    W, H, DPI = 9.6, 8.0, 200
    fig, axes = plt.subplots(3, 1, figsize=(W, H), dpi=DPI, sharex=True)
    fig.patch.set_facecolor("white")
    fig.text(0.5, 0.968, "US - MM AI FOMC Voter Hawkish-Dovish Index and Subindexes", ha="center", fontsize=17, color=TEXT)
    fig.text(0.5, 0.938, "MacroMicro.me | MacroMicro", ha="center", fontsize=12, color=MUTED)
    mark = HERE / "assets" / "mm-watermark.png"
    if mark.exists():
        fig.figimage(mpimg.imread(mark), xo=int(0.13 * W * DPI), yo=int(0.74 * H * DPI), zorder=0.5)
    cycles = rate_cycles()
    for ax in axes:
        ax.set_facecolor("none")
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.axhline(50, color="#999999", lw=0.9, ls="--", zorder=1)
        ax.tick_params(labelsize=9)
        for a, b, s in cycles:
            ax.axvspan(a, max(b, a + dt.timedelta(days=25)), color=TIGHT_BAND if s > 0 else EASE_BAND, lw=0, zorder=0)

    top, mid, bot = axes
    d, v = zip(*series["voter_index"])
    top.plot(d, v, color=NAVY, lw=1.6)
    top.set_title("What voters want to do: Hawkish-Dovish Index (50 = hold, above = hike, below = cut)",
                  fontsize=10.5, loc="left", color=TEXT)
    handles = []
    for ax, cols in ((mid, ["inflation_outlook", "labor_tightness"]), (bot, ["policy_restrictiveness"])):
        for col in cols:
            d, v = zip(*series[col])
            handles.append(ax.plot(d, v, color=COLORS[col], lw=1.5, label=LABELS[col])[0])
    mid.set_title("The economy as voters see it (50 = inflation at 2%, labor at full employment)",
                  fontsize=10.5, loc="left", color=TEXT)
    bot.set_title("Policy as voters see it (50 = neutral, above = tight, below = loose)",
                  fontsize=10.5, loc="left", color=TEXT)
    bot.xaxis.set_major_locator(mdates.YearLocator(2))
    bot.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    bot.set_xlim(dt.date(2008, 1, 1), max(d) + dt.timedelta(days=60))
    fig.legend(handles, [h.get_label() for h in handles], loc="lower center", bbox_to_anchor=(0.5, 0.035), ncol=3,
               frameon=False, prop={"weight": "bold", "size": 11}, handlelength=1.4, columnspacing=1.6)
    fig.text(0.06, 0.01, "Shading: red = Fed hiking, blue = Fed cutting. Source: FOMC voters' speeches, scored by AI; "
             "MacroMicro.", fontsize=8, color=MUTED)
    fig.subplots_adjust(left=0.06, right=0.97, top=0.895, bottom=0.1, hspace=0.32)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    top = read(PUBLISHED / "fed_speech_index.csv")
    sub = read(PUBLISHED / "fomc_voter_hawkish_dovish_subindexes.csv")
    day = dt.date.fromisoformat
    series = {"voter_index": [(day(d), float(r["index"])) for d, r in sorted(top.items())]}
    for col in LABELS:
        series[col] = [(day(d), float(r[col])) for d, r in sorted(sub.items()) if r[col]]
    chart(series, OUT / "fomc_voter_hawkish_dovish_subindexes.png")
    print("chart through", max(series["inflation_outlook"])[0])


if __name__ == "__main__":
    main()
