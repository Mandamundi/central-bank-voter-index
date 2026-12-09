# FOMC sub-index pilot (Dec 9, 2026)

Can one LLM call per speech reliably score four separate judgements, and is there anything in them beyond
the hard data and v10? Fed only. Nothing in `fed_speech_index/data/` was written to.

| Axis | Scored | 0 | 5 | 10 |
|---|---|---|---|---|
| I inflation | where the speaker expects underlying inflation in ~12 months vs 2% | deflation risk | at/converging to 2% | de-anchoring |
| L labor | the speaker's view of the labor market vs maximum employment | crisis slack | at max employment | overheating |
| R restrictiveness | the speaker's view of the current stance vs their own neutral | extraordinarily accommodative | neutral | excessively tight |
| B balance sheet | change the speaker wants to the balance-sheet plan (directional) | emergency expansion | keep plan / technical | aggressive shrinking |

I, L and R are assessments, B is a preference. Each axis can be "not addressed". Rubric: `rubric_subindex.py`.
Same model and settings as v10 (`gpt-6-luna`, medium reasoning), direct API.

**Sample:** 139 Fed texts: 82 from eight windows that stress the axes (GFC/QE1, QE2, taper, 2019 cuts and end of
runoff, transitory debate, 2022 hikes, "sufficiently restrictive", 2025-26 balance-sheet debate), plus 3 random
texts per year 2008-2026 (relevant to v10 or not). Each scored twice: 278 calls, 1.5M input / 0.2M output tokens.

```bash
cd fed_speech_index
.venv/bin/python ../pilot_subindex/pilot.py sample
.venv/bin/python ../pilot_subindex/pilot.py run
cd .. && fed_speech_index/.venv/bin/python pilot_subindex/analyze.py > pilot_subindex/report.txt
```

## Results

**1. Repeatability** (bar set beforehand: ~80% exact, and agreement on "not addressed")

| Axis | Addressed agrees | κ | Both addressed | Exact | Within 1 |
|---|---|---|---|---|---|
| I | 99% | 0.97 | 76 | **75%** | 95% |
| L | 98% | 0.96 | 73 | 84% | 100% |
| R | 98% | 0.95 | 49 | 84% | 96% |
| B | 98% | 0.93 | 23 | 91% | 96% |

L, R and B pass. I is just under (75%): the misses are 4-vs-6 on speeches that say inflation will "moderate"
or "diminish" without saying to where (Mishkin 2008, Stern 2008, Brainard 2021): the model has to guess
whether that ends below or above 2%. 96% of quotes are verbatim.

**2. Coverage** (random-draw texts; all texts by voters)

| Axis | All texts | v10-relevant texts |
|---|---|---|
| I | 51% | 93% |
| L | 53% | 85% |
| R | 35% | 69% |
| B | 18% | 32% |

R is better covered than expected: about two-thirds of policy speeches judge the stance. B is thin.

**3. How much is the hard data** (data as known on the speech date)

| Axis | vs | corr | R² | Residual sd | of which scoring noise |
|---|---|---|---|---|---|
| I | core PCE y/y | +0.72 | 0.52 | 1.18 levels | 7% of variance |
| L | NAIRU − unemployment | +0.84 | 0.71 | 1.05 | 4% |
| R | fed funds − 1y expected inflation | +0.73 | 0.53 | 1.27 | 6% |

About half of I and R, and 70% of L, is the data. The rest is not scoring noise (≤7%): it is either the
speakers' own judgement (the product) or mismeasured data (lags, choice of real-rate measure). Only the
predictive test can separate the two.

**4. Distinct from v10?**

| Axis | corr with v10 |
|---|---|
| I | +0.58 |
| L | +0.61 |
| R | **−0.05** |
| B | +0.74 |

v10 ~ I + L + R: R² 0.54, weights I +0.29, L +0.76, R −0.52. The signs are the textbook reaction function
(more inflation or tighter labor → want tighter; already restrictive → want easier), so the axes are coherent
and v10 is partly explained by them. R is essentially new information relative to v10. B mostly repeats v10.

**5. Implied neutral real rate** (R = a + b·real rate, solve R = 5): pooled +1.1%; 2008-21 +2.3%; 2022-26
−0.2%. Not meaningful at this n: the 2008-21 value is an extrapolation far beyond the data (rates were at
zero and almost every R reading was accommodative), and both depend on the Cleveland Fed expectations series.
It needs the full history and a rolling window.

## Re-test after the inflation rule fix (sub-v2, same 139 texts, twice)

| Axis | v1 exact | v2 exact | v2 within 1 |
|---|---|---|---|
| I | 75% | 78% | 97% |
| L | 84% | 86% | 99% |
| R | 84% | 82% | 98% |
| B (rubric unchanged) | 91% (n=23) | 73% (n=22) | 82% |

The "moderating with no destination" misses are gone; the remaining I misses are one-offs (Fisher 2010 1 vs
3, Powell Aug 2022 7 vs 9). B's swing with no rubric change shows how noisy a 20-text axis is; it stays in the
schema at no extra cost but is not used. Files: `results_sub-v1.jsonl`, `results_sub-v2.jsonl`, `report_sub-v*.txt`.

## Full rescore (sub-v2, started Dec 9, 2026)
`rescore.py` scores all 4,301 Fed texts since 2008 once, through the Batch API, into
`full/scores_sub-v2.jsonl` (batches in `full/batches.json`). Round 1: 2,251 texts submitted. Rerun from
`fed_speech_index/` every few hours until it says nothing is left:

```bash
.venv/bin/python ../pilot_subindex/rescore.py
```

## Verdict (v1 pilot)
- **I, L, R: pass** (I with one rule fix). **B: drop** as an axis: 18% coverage and corr +0.74 with v10.
- **Fix for I:** when the speaker says inflation will fall/moderate without a destination, score by the
  destination implied by their projection if given; otherwise from the level they start from (above 2% and
  moderating → 6; below and moving down → 3-4). Re-test on the 19 inexact I texts.
- **Not yet tested: incremental value.** Needs the full rescore (~4,300 Fed texts since 2008; at ~5.4k input
  tokens per call, about 23M input tokens, half price in batch), then: do the I residual and implied r* predict the next
  6 months of rate changes or SEP revisions beyond v10?

## Full-history result: fails the pre-registered test (Dec 9, 2026)
Design and pass marks fixed beforehand in `PREREGISTRATION.md`. Series: `build_subindex.py` (I/L/R/B through the v10
stance filter, parameters fitted per axis) → `full/output/sub_*.csv`. Test: `test_value.py` →
`full/output/test_results.json`, `monthly.csv`, `implied_rstar.csv`, `subindex_chart.png`.

| Target (monthly, 2009-) | n | R² base → full | Wald p (I,L,R = 0) | OOS RMSE full / base | Clark-West t |
|---|---|---|---|---|---|
| **Δ2y, next 6m (primary)** | 209 | 0.462 → 0.477 | **0.65** | **1.04** | −0.85 |
| Δ2y, next 3m | 212 | 0.280 → 0.289 | 0.60 | 1.03 | −0.26 |
| Δ fed funds, next 6m (2015-12-) | 126 | 0.743 → 0.757 | 0.32 | 1.19 | −1.03 |
| Δ2y 6m, + 2y−FF spread | 209 | 0.464 → 0.478 | 0.65 | 1.07 | −1.37 |

**P1 fail, P2 fail.** No I, L or R coefficient has |t| above 1.3 on any target, and adding them makes every
out-of-sample forecast worse.

Why: averaged across voters, each axis is the hard data. Monthly correlations: I~core PCE 0.88, L~u gap 0.90,
R~real rate 0.92 (per text in the pilot, R² was only ~0.5). The per-text residual was speaker-to-speaker
difference, which the committee mean averages away.

Descriptive:
- **Implied neutral rate:** meaningless at the zero bound (10-60% in 2011-16, because R barely moves with the real
  rate there). From 2018: 2.7% → 1.0% (2021) → −0.8% (2026), while the SEP longer-run real rate rose from 0.5% to
  1.1% after 2023. The 0.84 correlation with the SEP is the shared 2012-21 downtrend only. Not usable.
- **Excess inflation worry** (I minus what core PCE explains): about +12 points in 2025-26, the largest in the
  sample: voters far more worried than core PCE alone explains. It did not help predict the 2y yield.
- R is still uncorrelated with v10 (−0.09), but that new information doesn't predict anything.

Side finding, not pre-registered: in the base model v10 itself has t ≈ 0 for the 6-month 2y change once core PCE,
the u gap and the real rate are in (t = 1.9 for the 6-month fed funds change from 2015-12).
