# Fed speech hawk/dove index

Daily hawkish/dovish index of the FOMC's voting members, built from their speeches. Each speech
is scored by OpenAI's `gpt-6-luna` on a directional 11-level policy-pressure scale (see `rubric.py` and the
repository README).

The scale and prompt core in `rubric.py` are shared word for word with the BOJ and BOE projects, so
the three indexes are scored with the same instrument; each bank's `prompt.py` only fills in its names
(and, for BOJ and BOE, adds a short appendix of undated facts about the bank). The current version is v10.
`tests/test_prompt.py` pins the rendered prompt.

## How the index is built
- **Voters on each date** come from the vote lines in each FOMC meeting's minutes (1996 on) and
  the "Committee Members" list on [fomc.htm](https://www.federalreserve.gov/monetarypolicy/fomc.htm),
  checked daily. Every name in a vote line, dissenters and alternates included, is a voter at
  that meeting. No member list is kept by hand. See `voters.py`.
- **Each voter's stance** is estimated from every policy-relevant text on or before that date by the
  stance filter (`stance_filter.py`; parameters fitted to this history in `data/filter_params.json`
  by `fit_filter.py`). Several texts on the same day are one reading. Every voter counts equally,
  however often they speak. The published index starts on 2008-01-01 (`config.START_DATE`): before
  then the archive has too few policy speeches per voter (40-60 a year in all). Earlier speeches
  still inform the opening estimates. A voter with no scored text yet counts at the committee's
  estimated view.
- **What counts as text**: the member's own prepared words: speeches, signed essays, statements
  (including dissent statements) and testimony. Interviews, Q&As, conversations, podcasts and
  video-only pages are skipped. The scorer marks texts that say nothing about monetary policy as
  not relevant, and those are ignored.

## Where speeches come from
| Period | Source |
|---|---|
| Archive | [FRASER](https://fraser.stlouisfed.org), the St. Louis Fed's library: one collection per official, extended each January with the previous year. `fraser.py` |
| Since FRASER's last load, and people FRASER has no collection for | The Board's RSS feed and the twelve Reserve Banks' own pages. `sources.py`, `update.py` |

FRASER is read through its keyless public endpoints (OAI-PMH, item metadata, text files); no API
key is needed. Each speech is stored once (same person, same day): the backfill took FRASER's copy
of the history, and since then the daily collection skips speeches FRASER already holds, while the
yearly FRASER harvest only adds speeches the daily collection missed. A stored, scored speech is
never replaced, so the published index does not change after the fact.

FRASER has no collection for Neel Kashkari, Jeffrey Schmid, Lorie Logan as Dallas president or
Alberto Musalem as St. Louis president. Their texts come from their banks' sites. Kashkari's events
are mostly video Q&As; his written views are the signed essays on his Minneapolis Fed page, which
are collected.

## Outputs (`output/`)
One row per calendar day.

| File | Meaning |
|---|---|
| `fed_speech_index.csv` | `date`, `index`: mean of the voters' estimated stances. 50 = hold with no lean; below 50 = voters pressing to ease (0 = emergency easing), above 50 = pressing to tighten |
| `fed_speech_index_band.csv` | `date`, `low`, `high`: 95% band around the index |
| `fed_speech_disagreement.csv` | `date`, `index`: standard deviation of the voters' estimated stances |
| `fed_member_scores.csv` | Each voter on each day: latest speech `score`, `level` and its date `as_of` (blank before their first text), and the filtered `estimate` and `estimate_sd` that enter the index |
| `fomc_voter_inflation_concern.csv`, `fomc_voter_labor_tightness.csv`, `fomc_voter_policy_accommodation.csv` | The three subindexes (`date`, `index`, `low`, `high`), from 2008-03-01; 0-100, above 50 = pushes toward tighter policy. See below |
| `fomc_voter_hawkish_dovish_subindexes.csv` | `date`, `voter_index`, `inflation_concern`, `labor_tightness`, `policy_accommodation` |

### Subindexes (US - MM AI FOMC Voter Hawkish-Dovish Subindexes)
A second scoring pass on every text from 2008 on that has a v10 score: `score_subindex.py` asks the voter's own
judgement on inflation (vs 2% over the coming year), the labor market (vs maximum employment) and the current
policy stance (vs neutral), each 0-10 or "not addressed" (`subindex_rubric.py`, pinned by `tests/test_subindex.py`).
`build_subindexes.py` runs each through the stance filter exactly like the main index, with its own frozen
parameters (`data/subindex_filter_params.json`; refit with `--refit` after a rescore). Policy Accommodation is 100
minus the restrictiveness reading. Backlog after a rubric change: `uv run score_subindex.py --batch`, rerun until
done. Pilot and evaluation: `pilot_subindex/` in the repository root; chart: `fed subcomponent/make_chart.py`.

## One-time setup (local)
Uses [uv](https://docs.astral.sh/uv/). `uv sync` installs Python 3.12 and the locked dependencies into `.venv`.
Put your OpenAI key in `.env`, which is git-ignored:
```
OPENAI_API_KEY=your-key-here
```
```bash
uv sync
uv run backfill.py                      # voters, FRASER archive, then bank sites (resumable)
uv run score.py --limit 5               # check a few results in data/scores.jsonl first
uv run score.py --batch                 # backfill via the Batch API; rerun until "Nothing left to score"
uv run coverage.py                      # speeches per voter per year; pick config.START_DATE
uv run build_index.py                   # -> output/*.csv
uv run chart.py                         # -> charts/chart.png, charts/chart.html (progress view)
```
Commit `data/` and `output/` when you're done.

## Automatic updates (GitHub Action)
The repository's `.github/workflows/daily.yml` (at the root, shared by all three banks) runs daily: `update.py` (new voters and speeches) → `score.py` → `score_subindex.py` →
`build_index.py` → `build_subindexes.py`, then commits the results. The two subindex steps may fail without
blocking the main index; anything they miss is picked up the next day. `.github/workflows/fraser.yml` runs `fraser.py` once a
year (15 February, after FRASER's January load, or on demand): it adds only speeches the daily
collection missed, then scores them and rebuilds. Pages that keep failing are retried after 1, 2, 4
... days, at most every 30 (`backfill.py --recover` retries them at once). Add
`OPENAI_API_KEY` as a repository secret.

## Files
- `config.py`: model, prompt version, start date, paths
- `rubric.py`: level definitions, prompt core and response schema, shared with the BOJ and BOE projects
- `prompt.py`: the Fed's names for the shared rubric
- `voters.py`: FOMC voters by date
- `fraser.py`: FRASER archive harvest
- `sources.py`: the Board and Reserve Bank sources, page reading, and Fed target-rate history
- `update.py`: daily pull from those sources
- `store.py`: speech store and score file I/O
- `subindex_rubric.py`, `score_subindex.py`, `build_subindexes.py`: the subindexes
- `data/subindex_scores.jsonl`: one subindex score per text, with evidence quotes per axis
- `data/speeches/{year}.csv`: speech texts (`source` is `fraser` or the bank)
- `data/scores.jsonl`: one score per speech, with verbatim evidence quotes
- `data/voters.csv`: voter roster changes (date, source, names)
- `data/fed_funds.csv`: target-rate history, used as prompt context
- `data/processing.json`: the outcome of every page checked, so it is not fetched twice

Changing `MODEL` in `config.py` or `VERSION` in `rubric.py` (which must then change in all three
projects) starts a new score vintage, and `score.py` then re-scores every speech. Changing `COLLECTOR_VERSION` rechecks pages that were excluded or failed.

## Bank-site collection details
Both a delivery date and a speaker are required; neither is guessed. The collector reads listing
and article metadata, then the heading/byline block of the HTML or PDF. Failed pages are retried
after a day (seven days for persistent HTTP errors such as 404); after two consecutive network
failures a bank is paused for an hour and collection moves to the next bank. Each run's log and
report are saved under `data/runs/` (not committed).

```bash
uv run backfill.py --skip-voters --skip-rates --skip-fraser --sources kansascity --limit 25
uv run backfill.py --skip-voters --skip-rates --skip-fraser --sources kansascity --recover
```

Tests:
```bash
uv run python -m unittest discover -s tests -v
```
