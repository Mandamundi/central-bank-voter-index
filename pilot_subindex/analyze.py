"""Summarize the sub-index pilot (results.jsonl from pilot.py run). Run from the repository root:

    fed_speech_index/.venv/bin/python pilot_subindex/analyze.py > pilot_subindex/report.txt

Checks: (1) repeatability per axis, (2) coverage per axis, (3) how much of each axis is the hard data,
(4) how distinct each axis is from v10, (5) an illustrative implied neutral rate, (6) every disagreement.
Hard data (FRED, in hard_data/): core PCE index, unemployment rate, CBO natural rate, Cleveland Fed 1-year
expected inflation. Each is taken as it would have been known on the speech date (release lags below).
"""
from __future__ import annotations

import bisect
import collections
import csv
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AXES = ["inflation", "labor", "restrictiveness", "balance_sheet"]
SHORT = {"inflation": "I", "labor": "L", "restrictiveness": "R", "balance_sheet": "B"}

rows = {r["id"]: r for r in json.loads((HERE / "sample.json").read_text())}
res = collections.defaultdict(dict)
RESULTS = HERE / (sys.argv[1] if len(sys.argv) > 1 else "results_sub-v2.jsonl")
for r in map(json.loads, RESULTS.read_text().splitlines()):
    res[r["id"]][r["run"]] = r
pairs = [(rows[i], v[1], v[2]) for i, v in res.items() if 1 in v and 2 in v]
pairs.sort(key=lambda p: p[0]["date"])


def series(name, lag_months=0):
    data = [(r["observation_date"], float(r[name])) for r in csv.DictReader(open(HERE / "hard_data" / f"{name}.csv")) if r[name] not in ("", ".")]
    dates = [d for d, _ in data]

    def at(day):
        d = dt.date.fromisoformat(day)
        m = d.month - lag_months - 1
        cutoff = dt.date(d.year + m // 12, m % 12 + 1, 1).isoformat()
        return data[bisect.bisect_right(dates, cutoff) - 1][1]
    return at, data


pce_at, pce = series("PCEPILFE", lag_months=2)          # released about four weeks after the month ends
pce_idx = {d: v for d, v in pce}


def core_pce_yoy(day):
    level = pce_at(day)
    d = [k for k, v in pce_idx.items() if v == level][-1]
    y = f"{int(d[:4]) - 1}{d[4:]}"
    return 100 * (level / pce_idx[y] - 1)


unrate_at, _ = series("UNRATE", lag_months=1)
nrou_at, _ = series("NROU", lag_months=0)
exp_at, _ = series("EXPINF1YR", lag_months=0)
ff = [(r["date"], np.mean([float(x) for x in r["level"].split("-")])) for r in csv.DictReader(open(ROOT / "fed_speech_index/data/fed_funds.csv"))]
ff_dates = [d for d, _ in ff]


def ff_at(day):
    return ff[bisect.bisect_right(ff_dates, day) - 1][1]


def hard(day):
    return {"core_pce": core_pce_yoy(day), "u_gap": nrou_at(day) - unrate_at(day),     # positive = tight
            "real_rate": ff_at(day) - exp_at(day)}


HARD_FOR = {"inflation": "core_pce", "labor": "u_gap", "restrictiveness": "real_rate"}

print(f"Texts with both runs: {len(pairs)} of {len(rows)}\n")

print("== 1. Repeatability (run 1 vs run 2)")
print(f"{'axis':16} {'addressed agrees':>17} {'kappa':>6} {'both addr.':>10} {'exact':>7} {'within 1':>9} {'mean |diff|':>11}")
for ax in AXES:
    a = [(p[1][ax], p[2][ax]) for p in pairs]
    agree = sum(x["addressed"] == y["addressed"] for x, y in a)
    p1 = np.mean([x["addressed"] for x, _ in a]); p2 = np.mean([y["addressed"] for _, y in a])
    pe = p1 * p2 + (1 - p1) * (1 - p2); po = agree / len(a)
    kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    both = [(x["level"], y["level"]) for x, y in a if x["addressed"] and y["addressed"]]
    ex = sum(x == y for x, y in both); w1 = sum(abs(x - y) <= 1 for x, y in both)
    mad = np.mean([abs(x - y) for x, y in both]) if both else float("nan")
    print(f"{ax:16} {agree:>4}/{len(a)} ({po:4.0%}) {kappa:6.2f} {len(both):>10} {ex / max(len(both), 1):>7.0%} {w1 / max(len(both), 1):>9.0%} {mad:>11.2f}")
quotes = [v for p in pairs for run in (p[1], p[2]) for ax in AXES for v in run[ax]["evidence_verified"]]
print(f"Quotes found verbatim: {sum(quotes)}/{len(quotes)}")

print("\n== 2. Coverage: share of texts where the axis is addressed (run 1)")
buckets = [("2008-14", "2008", "2014"), ("2015-19", "2015", "2019"), ("2020-21", "2020", "2021"), ("2022-24", "2022", "2024"), ("2025-26", "2025", "2026")]
print(f"{'axis':16} {'all':>5} {'v10 rel':>8} {'v10 not':>8} " + " ".join(f"{b[0]:>8}" for b in buckets))
for ax in AXES:
    allp = np.mean([p[1][ax]["addressed"] for p in pairs])
    rel = [p[1][ax]["addressed"] for p in pairs if p[0]["v10_relevant"]]
    nrel = [p[1][ax]["addressed"] for p in pairs if not p[0]["v10_relevant"]]
    by = []
    for _, a, b in buckets:
        sel = [p[1][ax]["addressed"] for p in pairs if a <= p[0]["date"][:4] <= b]
        by.append(f"{np.mean(sel):>7.0%} " if sel else "       - ")
    print(f"{ax:16} {allp:>5.0%} {np.mean(rel):>8.0%} {np.mean(nrel):>8.0%} " + " ".join(by))
print("(random-draw texts only, to avoid the window over-weighting:)")
for ax in AXES:
    sel = [p[1][ax]["addressed"] for p in pairs if p[0]["why"].startswith("random")]
    print(f"  {ax:16} {np.mean(sel):.0%} of {len(sel)}")


def mean_level(p, ax):
    x, y = p[1][ax], p[2][ax]
    vals = [v["level"] for v in (x, y) if v["addressed"]]
    return np.mean(vals) if vals else None


print("\n== 3. How much of each axis is the hard data (mean of the two runs; texts where addressed)")
for ax, h in HARD_FOR.items():
    pts = [(hard(p[0]["date"])[h], mean_level(p, ax)) for p in pairs if mean_level(p, ax) is not None]
    x, y = np.array(pts).T
    r = np.corrcoef(x, y)[0, 1]
    print(f"{ax:16} vs {h:10} n={len(pts):3}  corr {r:+.2f}  R² {r * r:.2f}")

print("\n== 4. Distinctness from v10 (texts where v10 relevant and the axis addressed)")
for ax in AXES:
    pts = [(p[0]["v10_level"], mean_level(p, ax)) for p in pairs if p[0]["v10_relevant"] and mean_level(p, ax) is not None]
    if len(pts) > 5:
        x, y = np.array(pts, dtype=float).T
        print(f"{ax:16} n={len(pts):3}  corr with v10 {np.corrcoef(x, y)[0, 1]:+.2f}")
pts = [(p[0]["v10_level"], *[mean_level(p, a) for a in ("inflation", "labor", "restrictiveness")]) for p in pairs if p[0]["v10_relevant"]]
pts = [q for q in pts if None not in q]
if len(pts) > 10:
    A = np.array(pts, dtype=float); yv = A[:, 0]; X = np.column_stack([np.ones(len(A)), A[:, 1:]])
    b, *_ = np.linalg.lstsq(X, yv, rcond=None); fit = X @ b
    r2 = 1 - ((yv - fit) ** 2).sum() / ((yv - yv.mean()) ** 2).sum()
    print(f"v10 ~ I + L + R  n={len(A)}  R² {r2:.2f}  weights I {b[1]:+.2f}  L {b[2]:+.2f}  R {b[3]:+.2f}")

print("\n== 5. Illustrative implied neutral real rate: fit R = a + b·real_rate, solve R = 5 (pooled; small n)")
for label, lo, hi in [("all", "2008", "2026"), ("2008-21", "2008", "2021"), ("2022-26", "2022", "2026")]:
    pts = [(hard(p[0]["date"])["real_rate"], mean_level(p, "restrictiveness")) for p in pairs
           if lo <= p[0]["date"][:4] <= hi and mean_level(p, "restrictiveness") is not None]
    if len(pts) > 5:
        x, y = np.array(pts).T
        b, a = np.polyfit(x, y, 1)
        print(f"{label:8} n={len(pts):3}  slope {b:+.2f} levels per pp  implied neutral real rate {(5 - a) / b:+.2f}%")

print("\n== 6. Every text: run1/run2 per axis (- = not addressed)")
for row, a, b in pairs:
    cells = []
    for ax in AXES:
        f = lambda v: "-" if not v["addressed"] else str(v["level"])
        flag = "*" if (a[ax]["addressed"] != b[ax]["addressed"] or (a[ax]["addressed"] and abs(a[ax]["level"] - b[ax]["level"]) > 1)) else " "
        cells.append(f"{SHORT[ax]} {f(a[ax]):>2}/{f(b[ax]):<2}{flag}")
    v10 = "-" if row["v10_level"] is None else row["v10_level"]
    print(f"{row['date']} {row['speaker'][:20]:20} v10 {v10:>2}  " + "  ".join(cells) + f"  [{row['why']}]")

print("\n== 7. Disagreements (addressed flips, or levels >1 apart): both summaries")
for row, a, b in pairs:
    for ax in AXES:
        x, y = a[ax], b[ax]
        if x["addressed"] != y["addressed"] or (x["addressed"] and abs(x["level"] - y["level"]) > 1):
            print(f"{row['date']} {row['speaker'][:24]} {ax}: {x['level']} vs {y['level']}\n   1: {x['summary']}\n   2: {y['summary']}")
