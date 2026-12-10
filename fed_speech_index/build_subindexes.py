"""Rebuild the US - MM AI FOMC Voter Hawkish-Dovish Subindexes in output/ from data/subindex_scores.jsonl.

Each subindex is built exactly like the main index (build_index.py): every addressed reading (level x 10) goes
through the stance filter, and the subindex is the equal-weight mean of the current voters' estimates. The
filter's five parameters per subindex are frozen in data/subindex_filter_params.json; refit them deliberately
(after a rescore, or about once a year), since new parameters revise the whole history:

    python build_subindexes.py            # rebuild the output files (the daily run)
    python build_subindexes.py --refit    # refit the parameters to all readings, then rebuild

All on 0-100 with 50 = at target / at maximum employment / at neutral. Daily from config.SUBINDEX_START.
Run after build_index.py (the combined file includes the main index).

  fomc_voter_inflation_outlook.csv        where voters expect inflation vs 2%: 0 = well below, 50 = at 2%, 100 = well above
  fomc_voter_labor_tightness.csv          labor market vs maximum employment: 0 = lots of slack, 50 = at it, 100 = overheating
  fomc_voter_policy_restrictiveness.csv   current policy vs neutral: 0 = very loose, 50 = neutral, 100 = very tight
     each: date, index, low, high (95% band)
  fomc_voter_hawkish_dovish_subindexes.csv  date, voter_index, inflation_outlook, labor_tightness, policy_restrictiveness

Inflation and labor say what the economy calls for; restrictiveness says how much policy already does. Voters
lean toward hikes when the first is above the second, and toward cuts when it is below.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys

import build_index
import config
import stance_filter
import voters
from score_subindex import load_sub_scores

# (output stem, combined-file column, scored axis, flip)
SUBINDEXES = [
    ("fomc_voter_inflation_outlook", "inflation_outlook", "inflation", False),
    ("fomc_voter_labor_tightness", "labor_tightness", "labor", False),
    ("fomc_voter_policy_restrictiveness", "policy_restrictiveness", "restrictiveness", False),
]
COMBINED = "fomc_voter_hawkish_dovish_subindexes"


def readings(scores: dict[str, dict], axis: str) -> list[dict]:
    rows = [{"date": s["date"], "id": s["id"], "key": voters.name_key(s["speaker"]), "value": 10.0 * s[axis]["level"],
             "level": s[axis]["level"]}
            for s in scores.values() if s[axis]["addressed"] and s[axis]["level"] is not None]
    return sorted(rows, key=lambda r: (r["date"], r["id"]))


def series(speeches: list[dict], roster, today: dt.date, params: dict, flip: bool) -> list[tuple[str, float, float, float]]:
    """(date, index, low, high) from config.SUBINDEX_START; flipped (100 - x) when `flip`."""
    _, rows = build_index.filtered_days(speeches, roster, today, params)
    out = []
    for r in rows:
        if r["date"] < config.SUBINDEX_START:
            continue
        v, lo, hi = r["index"], r["index"] - 1.96 * r["index_sd"], r["index"] + 1.96 * r["index_sd"]
        if flip:
            v, lo, hi = 100 - v, 100 - hi, 100 - lo
        out.append((r["date"], v, max(lo, 0.0), min(hi, 100.0)))
    return out


def refit(scores: dict[str, dict], roster) -> dict:
    axes = {}
    for _, _, axis, _ in SUBINDEXES:
        _, obs = build_index.filter_observations(readings(scores, axis), roster)
        params, loglik = stance_filter.fit(obs)
        axes[axis] = {"readings": len(obs), "params": params, "log_likelihood": loglik}
        print(f"{axis}: {len(obs)} readings, " + ", ".join(f"{k} {v:.1f}" for k, v in params.items()))
    stored = {"fitted_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "scorer_version": config.SUB_SCORER_VERSION, "axes": axes}
    tmp = config.SUB_FILTER_PARAMS.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(stored, indent=2) + "\n", encoding="utf-8")
    tmp.replace(config.SUB_FILTER_PARAMS)
    return stored


def write(path, header, rows) -> None:
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    tmp.replace(path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refit", action="store_true", help="refit the filter parameters to all readings first")
    args = ap.parse_args()
    scores = load_sub_scores()
    if not scores:
        sys.exit(f"No {config.SUB_SCORER_VERSION} scores in {config.SUB_SCORES}; run score_subindex.py first.")
    roster = voters.Roster()
    stored = refit(scores, roster) if args.refit else json.loads(config.SUB_FILTER_PARAMS.read_text(encoding="utf-8"))
    if stored["scorer_version"] != config.SUB_SCORER_VERSION:
        sys.exit(f"Filter parameters were fitted to {stored['scorer_version']}; rerun with --refit after the rescore.")
    today = dt.datetime.now(dt.timezone.utc).date()
    config.OUTPUT.mkdir(exist_ok=True)

    combined: dict[str, dict] = {}
    with (config.OUTPUT / "fed_speech_index.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["date"] >= config.SUBINDEX_START:
                combined.setdefault(r["date"], {})["voter_index"] = float(r["index"])
    for stem, col, axis, flip in SUBINDEXES:
        rows = series(readings(scores, axis), roster, today, stored["axes"][axis]["params"], flip)
        write(config.OUTPUT / f"{stem}.csv", ["date", "index", "low", "high"],
              ((d, f"{v:.2f}", f"{lo:.2f}", f"{hi:.2f}") for d, v, lo, hi in rows))
        for d, v, _, _ in rows:
            combined.setdefault(d, {})[col] = v
    cols = ["voter_index"] + [c for _, c, _, _ in SUBINDEXES]
    write(config.OUTPUT / f"{COMBINED}.csv", ["date"] + cols,
          ([d] + [f"{combined[d][c]:.2f}" if c in combined[d] else "" for c in cols] for d in sorted(combined)))
    last = sorted(combined)[-1]
    print(f"Built subindexes from {len(scores)} scored texts, {config.SUBINDEX_START} to {last}: "
          + ", ".join(f"{c} {combined[last][c]:.1f}" for c in cols if c in combined[last]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
