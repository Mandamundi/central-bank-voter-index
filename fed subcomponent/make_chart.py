"""Chart for the US - MM AI FOMC Voter Hawkish-Dovish Index and Subindexes (MacroMicro style).

    fed_speech_index/.venv/bin/python "fed subcomponent/make_chart.py"      # from the repository root

Reads the published files that the daily job builds (fed_speech_index/build_index.py and build_subindexes.py):
  fed_speech_index/output/fed_speech_index.csv
  fed_speech_index/output/fomc_voter_hawkish_dovish_subindexes.csv
Writes two 2-panel charts (English and Traditional Chinese):
  output/fomc_voter_hawkish_dovish_subindexes.png
  output/fomc_voter_hawkish_dovish_subindexes_zh.png
Panels:
  1. Hawkish-Dovish Index (what voters want to do)
  2. Inflation Outlook, Labor Tightness, and Policy Restrictiveness together (why they want to do it)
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

COLORS = {"inflation_outlook": "#e9573f", "labor_tightness": "#3bafda", "policy_restrictiveness": "#7d5b4f"}
NAVY, TEXT, MUTED, GRID, BASE = "#3b3f4f", "#333333", "#666666", "#e6e6e6", "#d8d8d8"
TIGHT_BAND, EASE_BAND = "#fbe3de", "#dff1f8"

COPY = {
    "en": {
        "fonts": ["Lato", "Arial Unicode MS", "DejaVu Sans"],
        "title": "US - MM AI FOMC Voter Hawkish-Dovish Index and Subindexes",
        "subtitle": "MacroMicro.me | MacroMicro",
        "top_title": "What voters want to do: Hawkish-Dovish Index (50 = hold, above = hike, below = cut)",
        "bot_title": "Why: Inflation, Labor & Policy Restrictiveness (50 = 2% inflation / full employment / neutral)",
        "labels": {
            "inflation_outlook": "Inflation Outlook",
            "labor_tightness": "Labor Tightness",
            "policy_restrictiveness": "Policy Restrictiveness",
        },
        "footer": "Shading: red = Fed hiking, blue = Fed cutting. Source: FOMC voters' speeches, scored by AI; MacroMicro.",
        "ann_2016": "2016-18: Hiked despite low inflation\n(labor tight, policy far below neutral)",
        "ann_2022": "2022: Inflation & labor surge\nwhile policy sits far below neutral",
        "ann_2024": "2024: Cut despite >2% inflation\n(policy tighter than the economy)",
        "ann_2026": "Late 2026: Inflation hot ({inf}), policy\nbelow neutral ({pol}), labor balanced ({lab})",
    },
    "zh": {
        "fonts": ["PingFang TC", "Heiti TC", "Arial Unicode MS", "DejaVu Sans"],
        "title": "美國 - MM AI FOMC 票委鷹鴿指數與子指數",
        "subtitle": "MacroMicro.me | 財經M平方",
        "top_title": "票委想做什麼：FOMC 票委鷹鴿指數（50 = 按兵不動，高於 = 升息，低於 = 降息）",
        "bot_title": "為什麼：通膨展望、勞動市場緊俏度與政策緊縮程度（50 = 2% 通膨 / 充分就業 / 中性利率）",
        "labels": {
            "inflation_outlook": "通膨展望",
            "labor_tightness": "勞動市場緊俏度",
            "policy_restrictiveness": "政策緊縮程度",
        },
        "footer": "底色：紅 = 聯準會升息，藍 = 聯準會降息。資料來源：FOMC 票委演講，AI 評分；財經M平方。",
        "ann_2016": "2016-18：通膨不高仍升息\n（就業偏緊、政策遠低於中性）",
        "ann_2022": "2022：通膨與就業暴衝\n政策仍遠低於中性",
        "ann_2024": "2024：通膨高於 2% 仍降息\n（政策比經濟需要的更緊）",
        "ann_2026": "2026 年底：通膨偏熱 ({inf})、政策\n低於中性 ({pol})、就業平衡 ({lab})",
    },
}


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


def chart(series: dict[str, list[tuple[dt.date, float]]], path: Path, lang: str) -> None:
    cfg = COPY[lang]
    plt.rcParams.update({
        "font.family": cfg["fonts"], "font.size": 10, "text.color": TEXT,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": BASE,
        "axes.linewidth": 0.8, "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False})
    W, H, DPI = 10.4, 7.6, 200
    fig, (top, bot) = plt.subplots(2, 1, figsize=(W, H), dpi=DPI, sharex=True,
                                   gridspec_kw={"height_ratios": [1.0, 1.45]})
    fig.patch.set_facecolor("white")
    fig.text(0.5, 0.965, cfg["title"], ha="center", fontsize=16.5, color=TEXT, weight="bold")
    fig.text(0.5, 0.933, cfg["subtitle"], ha="center", fontsize=11.5, color=MUTED)
    mark = HERE / "assets" / "mm-watermark.png"
    if mark.exists():
        fig.figimage(mpimg.imread(mark), xo=int(0.11 * W * DPI), yo=int(0.71 * H * DPI), zorder=0.5)

    cycles = rate_cycles()
    for ax in (top, bot):
        ax.set_facecolor("none")
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.axhline(50, color="#999999", lw=0.9, ls="--", zorder=1)
        ax.tick_params(labelsize=9)
        for a, b, s in cycles:
            ax.axvspan(a, max(b, a + dt.timedelta(days=25)), color=TIGHT_BAND if s > 0 else EASE_BAND, lw=0, zorder=0)

    # Top panel: Main Hawkish-Dovish Index
    d_top, v_top = zip(*series["voter_index"])
    top.plot(d_top, v_top, color=NAVY, lw=1.7)
    top.set_title(cfg["top_title"], fontsize=10.5, loc="left", color=TEXT)
    top.annotate(f"{v_top[-1]:.0f}", xy=(d_top[-1], v_top[-1]), xytext=(6, 0),
                 textcoords="offset points", va="center", ha="left", fontsize=9.5, weight="bold", color=NAVY)

    # Bottom panel: All three subindexes together
    handles = []
    latest = {}
    for col in ("inflation_outlook", "labor_tightness", "policy_restrictiveness"):
        d, v = zip(*series[col])
        latest[col] = (d[-1], v[-1])
        handles.append(bot.plot(d, v, color=COLORS[col], lw=1.6, label=cfg["labels"][col])[0])
        bot.annotate(f"{v[-1]:.0f}", xy=(d[-1], v[-1]), xytext=(6, 0),
                     textcoords="offset points", va="center", ha="left", fontsize=9.5, weight="bold", color=COLORS[col])
    bot.set_title(cfg["bot_title"], fontsize=10.5, loc="left", color=TEXT)

    # Key "ohhh" annotations on the bottom panel
    box = dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#cccccc", alpha=0.94, lw=0.8)
    arrow = dict(arrowstyle="-|>", color="#777777", lw=0.9, shrinkA=2, shrinkB=4)
    ann_size = 8.4 if lang == "en" else 8.8

    bot.annotate(cfg["ann_2016"],
                 xy=(dt.date(2017, 7, 1), 57), xytext=(dt.date(2012, 2, 1), 79),
                 fontsize=ann_size, color=TEXT, bbox=box, arrowprops=arrow, ha="left", va="center", zorder=6)

    bot.annotate(cfg["ann_2022"],
                 xy=(dt.date(2022, 4, 1), 72), xytext=(dt.date(2018, 2, 1), 87),
                 fontsize=ann_size, color=TEXT, bbox=box, arrowprops=arrow, ha="left", va="center", zorder=6)

    bot.annotate(cfg["ann_2024"],
                 xy=(dt.date(2024, 9, 15), 67), xytext=(dt.date(2022, 9, 1), 16),
                 fontsize=ann_size, color=TEXT, bbox=box, arrowprops=arrow, ha="left", va="center", zorder=6)

    inf_v = f"{latest['inflation_outlook'][1]:.0f}"
    lab_v = f"{latest['labor_tightness'][1]:.0f}"
    pol_v = f"{latest['policy_restrictiveness'][1]:.0f}"
    bot.annotate(cfg["ann_2026"].format(inf=inf_v, lab=lab_v, pol=pol_v),
                 xy=(latest["inflation_outlook"][0], latest["inflation_outlook"][1] + 1.5),
                 xytext=(dt.date(2023, 5, 1), 89),
                 fontsize=ann_size, color=TEXT, bbox=box,
                 arrowprops=dict(arrowstyle="-|>", color="#777777", lw=0.9, shrinkA=2, shrinkB=4,
                                 connectionstyle="arc3,rad=-0.10"),
                 ha="left", va="center", zorder=6)

    bot.xaxis.set_major_locator(mdates.YearLocator(2))
    bot.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    bot.set_xlim(dt.date(2008, 1, 1), max(d_top) + dt.timedelta(days=180))

    fig.legend(handles, [h.get_label() for h in handles], loc="lower center", bbox_to_anchor=(0.5, 0.042), ncol=3,
               frameon=False, prop={"weight": "bold", "size": 10.5}, handlelength=1.5, columnspacing=1.8)
    fig.text(0.055, 0.012, cfg["footer"], fontsize=8, color=MUTED)
    fig.subplots_adjust(left=0.055, right=0.955, top=0.89, bottom=0.11, hspace=0.26)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    top = read(PUBLISHED / "fed_speech_index.csv")
    sub = read(PUBLISHED / "fomc_voter_hawkish_dovish_subindexes.csv")
    day = dt.date.fromisoformat
    series = {"voter_index": [(day(d), float(r["index"])) for d, r in sorted(top.items())]}
    for col in COLORS:
        series[col] = [(day(d), float(r[col])) for d, r in sorted(sub.items()) if r[col]]
    chart(series, OUT / "fomc_voter_hawkish_dovish_subindexes.png", "en")
    chart(series, OUT / "fomc_voter_hawkish_dovish_subindexes_zh.png", "zh")
    print("charts through", max(series["inflation_outlook"])[0])


if __name__ == "__main__":
    main()
