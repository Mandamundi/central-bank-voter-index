# Subindexes vs the Fed's own projections (SEP)

Design and pass marks: [PREREGISTRATION.md](PREREGISTRATION.md), written before the comparison was run.
Code: `test_sep.py` (test), `parse_sep.py` (SEP tables). Chart: `subindexes_vs_sep.png`. Numbers: `results.json`.

59 SEP meetings, Jan 2012 – Dec 2026 (Dec 2012 has no table page at the Fed).

## Results

| Subindex | Twin | Level r (pass ≥ 0.70) | Leads next SEP revision? (pass p < 0.05) | Verdict |
|---|---|---|---|---|
| Inflation Outlook | SEP PCE next year − 2% | **0.88 pass** | p = 0.23 (0.08 without the core PCE control) | accurate, doesn't lead |
| Labor Tightness | SEP LR − next-year unemployment | **0.68 fail** | p = 0.62 | fails as specified |
| Policy Restrictiveness | fed funds − SEP longer-run fed funds | **0.97 pass** | p = 0.35 | accurate, doesn't lead |

The main index doesn't predict these revisions either (p = 0.07, 0.32, 0.60).

## Descriptive, not pre-registered
- **Labor:** against the *current-year* SEP gap r = 0.85, and against the actual unemployment gap (CBO) r = 0.88.
  The miss is a horizon mismatch: in 2021–23 the SEP projected unemployment rising next year while voters
  described the labor market as tight now.
- **Inflation:** r = 0.88 with both the SEP and realized core PCE, and the two correlate 0.89 with each other,
  so the test can't separate them. Since 2023 voters' wording (60–68) runs hotter than their own projections
  (0.2–0.5 pp above 2%).
- **Restrictiveness:** 50 on the index lines up with the fed funds rate at the Fed's own neutral estimate.
