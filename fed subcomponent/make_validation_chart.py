"""Validation chart: each subindex against the Fed's own published view (SEP). MacroMicro style.

    fed_speech_index/.venv/bin/python "fed subcomponent/make_validation_chart.py"      # from the repository root

Reads the published subindex files and the SEP data from the check in pilot_subindex/sep_test/
(sep_panel.csv, built by test_sep.py; hard_data/sep_central_tendency.csv). Writes
output/fomc_voter_subindexes_vs_sep.png. Each panel puts the subindex (left axis, 0-100) against its twin
(right axis, percentage points), with 50 on the left aligned to 0 on the right:
  Inflation Outlook       vs SEP PCE inflation projection for next year minus 2%
  Labor Tightness         vs SEP longer-run unemployment minus this year's projection
  Policy Restrictiveness  vs fed funds minus the SEP longer-run fed funds median (the Fed's neutral)
Labor uses the current-year projection; the pre-registered next-year version matched less well (0.68, see
pilot_subindex/sep_test/README.md).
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
SEP_TEST = ROOT / "pilot_subindex" / "sep_test"
OUT = HERE / "output"
START = dt.date(2011, 7, 1)

PANELS = [
    ("inflation_outlook", "Inflation Outlook", "#e9573f", "twin_I", "SEP: PCE inflation next year − 2%"),
    ("labor_tightness", "Labor Tightness", "#3bafda", "twin_L", "SEP: longer-run − this year's unemployment"),
    ("policy_restrictiveness", "Policy Restrictiveness", "#7d5b4f", "twin_R",
     "Fed funds − SEP longer-run fed funds (Fed's neutral)"),
]
TWIN = "#3b3f4f"
TEXT, MUTED, GRID, BASE = "#333333", "#666666", "#e6e6e6", "#d8d8d8"


def corr(x: list[float], y: list[float]) -> float:
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5


def load() -> tuple[dict, dict]:
    sub = {}
    for r in csv.DictReader(open(PUBLISHED / "fomc_voter_hawkish_dovish_subindexes.csv", encoding="utf-8")):
        sub[dt.date.fromisoformat(r["date"])] = r
    panel = {}
    for r in csv.DictReader(open(SEP_TEST / "sep_panel.csv")):
        d = dt.date.fromisoformat(r["date"][:10])
        panel[d] = {k: float(r[k]) for k in ("I", "L", "R", "twin_I", "twin_R", "u_lr")}
    # labor twin on the current-year projection
    cur = {}
    for r in csv.DictReader(open(ROOT / "pilot_subindex/hard_data/sep_central_tendency.csv")):
        d = dt.date(int(r["date"][:4]), int(r["date"][4:6]), int(r["date"][6:]))
        if r["var"] == "unemp" and r["year"] == str(d.year):
            cur[d] = float(r["ct"])
    for d, p in panel.items():
        p["twin_L"] = p["u_lr"] - cur[d]
    return sub, panel


def main() -> None:
    OUT.mkdir(exist_ok=True)
    sub, panel = load()
    plt.rcParams.update({
        "font.family": ["Lato", "Arial Unicode MS", "DejaVu Sans"], "font.size": 10, "text.color": TEXT,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": BASE,
        "axes.linewidth": 0.8, "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.left": False,
        "axes.spines.right": False})
    W, H, DPI = 9.6, 8.0, 200
    fig, axes = plt.subplots(3, 1, figsize=(W, H), dpi=DPI, sharex=True)
    fig.patch.set_facecolor("white")
    fig.text(0.5, 0.968, "US - MM AI FOMC Voter Subindexes vs. the Fed's Own Projections (SEP)", ha="center",
             fontsize=16, color=TEXT)
    fig.text(0.5, 0.938, "MacroMicro.me | MacroMicro", ha="center", fontsize=12, color=MUTED)
    mark = HERE / "assets" / "mm-watermark.png"
    if mark.exists():
        fig.figimage(mpimg.imread(mark), xo=int(0.13 * W * DPI), yo=int(0.74 * H * DPI), zorder=0.5)

    days = sorted(d for d in sub if d >= START)
    sep_days = sorted(panel)
    key = {"inflation_outlook": "I", "labor_tightness": "L", "policy_restrictiveness": "R"}
    handles = []
    for ax, (col, name, color, twin, twin_name) in zip(axes, PANELS):
        ax.set_facecolor("none")
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.axhline(50, color="#999999", lw=0.9, ls="--", zorder=1)
        ax.tick_params(labelsize=9)
        xs = [d for d in days if sub[d][col]]
        handles.append(ax.plot(xs, [float(sub[d][col]) for d in xs], color=color, lw=1.5, label=name + " (L)")[0])
        tw = ax.twinx()
        vals = [panel[d][twin] for d in sep_days]
        k = max(abs(v) for v in vals) * 1.15
        tw.set_ylim(-k, k)                                    # 0 on the right sits on 50 on the left
        tw.tick_params(labelsize=9, colors=MUTED)
        tw.plot(sep_days, vals, color=TWIN, lw=1.2, marker="o", ms=2.8, label=twin_name + " (R)")
        r = corr([panel[d][key[col]] for d in sep_days], vals)
        ax.set_title(f"{name} vs. {twin_name}   (correlation {r:.2f})", fontsize=10.5, loc="left", color=TEXT)
    twin_handle = plt.Line2D([], [], color=TWIN, lw=1.2, marker="o", ms=2.8, label="Fed's published view, each SEP (R)")
    axes[-1].xaxis.set_major_locator(mdates.YearLocator(2))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axes[-1].set_xlim(START, days[-1] + dt.timedelta(days=60))
    fig.legend(handles + [twin_handle], [h.get_label() for h in handles + [twin_handle]], loc="lower center",
               bbox_to_anchor=(0.5, 0.035), ncol=4, frameon=False, prop={"weight": "bold", "size": 9.5},
               handlelength=1.4, columnspacing=1.2)
    fig.text(0.06, 0.01, "Left axis: subindex (0-100, 50 = target / full employment / neutral). Right axis: "
             "percentage points, 0 aligned with 50. Source: FOMC voters' speeches scored by AI; Federal Reserve SEP; "
             "MacroMicro.", fontsize=7.5, color=MUTED)
    fig.subplots_adjust(left=0.06, right=0.94, top=0.895, bottom=0.1, hspace=0.32)
    fig.savefig(OUT / "fomc_voter_subindexes_vs_sep.png", dpi=DPI, facecolor="white")
    plt.close(fig)
    print("SEP meetings", len(sep_days), "through", sep_days[-1])


if __name__ == "__main__":
    main()
