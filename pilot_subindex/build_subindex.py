"""Build the daily I, L, R (and B) sub-indexes from full/scores_sub-v2.jsonl with the v10 stance filter.
Run from fed_speech_index/ with its venv:

    .venv/bin/python ../pilot_subindex/build_subindex.py

For each axis: fit the filter's five parameters to that axis's readings (maximum likelihood, stance_filter.fit),
then build the daily index exactly as build_index.build does for v10. Writes full/output/sub_{axis}.csv
(date, index, index_sd, disagreement) and full/output/filter_params_{axis}.json. Nothing in fed_speech_index/
is written to.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "full" / "output"
AXES = ["inflation", "labor", "restrictiveness", "balance_sheet"]


def main() -> None:
    sys.path.insert(0, os.getcwd())
    import build_index, stance_filter, voters
    OUT.mkdir(parents=True, exist_ok=True)
    scores = [json.loads(l) for l in (HERE / "full" / "scores_sub-v2.jsonl").read_text().splitlines()]
    roster = voters.Roster()
    today = dt.date(2026, 12, 9)
    for axis in AXES:
        speeches = sorted(({"date": s["date"], "id": s["id"], "key": voters.name_key(s["speaker"]),
                            "value": 10.0 * s[axis]["level"], "level": s[axis]["level"]}
                           for s in scores if s[axis]["addressed"] and s[axis]["level"] is not None),
                          key=lambda r: (r["date"], r["id"]))
        _, readings = build_index.filter_observations(speeches, roster)
        params, loglik = stance_filter.fit(readings)
        (OUT / f"filter_params_{axis}.json").write_text(json.dumps({"readings": len(readings), "params": params,
                                                                    "log_likelihood": loglik}, indent=2) + "\n")
        _, rows = build_index.filtered_days(speeches, roster, today, params)
        with (OUT / f"sub_{axis}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "index", "index_sd", "disagreement"])
            w.writerows((r["date"], f"{r['index']:.2f}", f"{r['index_sd']:.2f}", f"{r['disagreement']:.2f}") for r in rows)
        print(f"{axis:16} {len(speeches)} texts, {len(readings)} readings, params "
              + ", ".join(f"{k} {v:.1f}" for k, v in params.items()), flush=True)


if __name__ == "__main__":
    main()
