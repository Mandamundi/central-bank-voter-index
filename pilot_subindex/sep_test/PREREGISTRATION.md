# Pre-registration: do the subindexes match the Fed's own projections (SEP)?

Written 13 December 2026, after the SEP tables were downloaded and parsed and before any subindex was compared
with them. If the design below changes, the test starts again.

## Question
Each subindex claims to measure a view the committee also publishes, four times a year, in the Summary of
Economic Projections. If a subindex is accurate, it should track that published view (level test). If it is
useful between SEPs, its moves should predict the direction of the next SEP revision (lead test).

## Data
- **Subindexes:** `fed_speech_index/output/fomc_voter_{inflation_outlook,labor_tightness,policy_restrictiveness}.csv`
  as published. Value taken on the day before each SEP meeting's last day (speeches stop in the blackout).
- **SEP:** central-tendency midpoints from the Fed's projection pages, 59 meetings Jan 2012 – Dec 2026
  (`hard_data/sep_central_tendency.csv`, parsed by `parse_sep.py`). Dec 2012 is missing: the Fed has no table
  page for it. Central tendency, not median, because medians only start in 2015. Headline PCE, not core,
  because the figure tables give core only from Dec 2020 (and the 2% target is headline PCE).
- **Longer-run fed funds median:** FRED `FEDTARMDLR`. **Fed funds:** `fed_speech_index/data/fed_funds.csv`.
- **Hard-data controls:** core PCE y/y (known two months later), unemployment rate (known one month later).

## The twins (Y = calendar year of the meeting)
| Subindex | Twin |
|---|---|
| Inflation Outlook | PCE projection for Y+1 minus 2 |
| Labor Tightness | longer-run unemployment minus unemployment projection for Y+1 (positive = tight) |
| Policy Restrictiveness | fed funds midpoint minus longer-run fed funds median (positive = above the Fed's own neutral) |

## Test 1, level (per subindex)
Pearson correlation of subindex and twin across the 59 meetings. **Pass: r ≥ 0.70.**

## Test 2, lead (per subindex, consecutive meetings t → t+1, 58 intervals)
- Inflation: revision = PCE projection for year Y_t+1 at meeting t+1 minus the same at t.
  OLS: revision ~ Δsubindex + Δcore PCE y/y (as known), HC3 errors.
- Labor: revision = change in (longer-run unemployment − projection for year Y_t+1), same target year.
  OLS: revision ~ Δsubindex + Δunemployment rate (as known).
- Restrictiveness: revision = change in the longer-run fed funds median (the Fed's neutral rate).
  OLS: revision ~ Δsubindex + Δfed funds. Expected sign negative: calling the same rate less restrictive means
  a higher neutral.
- Δsubindex = value the day before meeting t+1 minus value the day before meeting t.
- **Pass: Δsubindex coefficient has the expected sign and p < 0.05.**
- Reported, no pass mark: the same without the control, and the share of intervals where the sign of
  Δsubindex matches the sign of a non-zero revision.

## Verdict per subindex
- Both pass → keep, and chart it against its twin.
- Level passes, lead fails → accurate but lagging: a daily stand-in for the SEP, not a signal.
- Level fails → it doesn't measure what its name says: drop or rename it.
