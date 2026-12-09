# US - MM AI FOMC Voter Hawkish-Dovish Subindexes

- US - MM AI FOMC Voter Inflation Concern Index
- US - MM AI FOMC Voter Labor Tightness Index
- US - MM AI FOMC Voter Policy Accommodation Index

Three subindexes of the US - MM AI FOMC Voter Hawkish-Dovish Index (v10), scored from the same voter speeches and
run through the same stance filter and voter averaging. Daily, from 2008-03-01. All on 0-100 with 50 = neutral,
and above 50 always pushes toward tighter policy:

| Series | 0 | 50 | 100 |
|---|---|---|---|
| Inflation Concern | worried inflation is too low | on target | worried it is too high |
| Labor Tightness | lots of slack | maximum employment | overheating |
| Policy Accommodation | very restrictive | neutral | very loose |

Policy Accommodation is 100 minus the restrictiveness score, so that all three point the same way.

## Where they are built
In `fed_speech_index/`, by the daily job, after the main index:

| Step | Script | Writes |
|---|---|---|
| Score new texts | `score_subindex.py` (rubric `subindex_rubric.py`, sub-v2) | `data/subindex_scores.jsonl` |
| Build the series | `build_subindexes.py` (filter parameters frozen in `data/subindex_filter_params.json`) | `output/` (below) |

Published files in `fed_speech_index/output/`:
- `fomc_voter_inflation_concern.csv`, `fomc_voter_labor_tightness.csv`, `fomc_voter_policy_accommodation.csv`:
  date, index, low, high (95% band)
- `fomc_voter_hawkish_dovish_subindexes.csv`: date, voter_index, inflation_concern, labor_tightness, policy_accommodation

## Chart
`make_chart.py` here draws `output/fomc_voter_hawkish_dovish_subindexes.png` (MacroMicro style) from the published
files. It is not part of the daily job:
```bash
fed_speech_index/.venv/bin/python "fed subcomponent/make_chart.py"      # from the repository root
```

Pilot, tests and the full-history evaluation: `pilot_subindex/README.md`.
