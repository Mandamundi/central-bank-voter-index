# Pre-registration: do the sub-indexes add predictive value beyond v10?

Written 9 December 2026, after the sub-v2 full rescore was collected (4,300 of 4,301 texts) and before any
sub-index series was built or any target looked at. If the design below changes, the test starts again.

## Series
- **I, L, R indexes:** each axis's addressed readings (level × 10), one reading per voter per delivery day, through
  the same stance filter as v10 (`stance_filter.py`), with its five parameters fitted by maximum likelihood to that
  axis's own readings. Index = equal-weight mean of the current voters' estimates (`build_index.build`). B is
  not used (pilot: too sparse, and corr +0.74 to +0.88 with v10).
- **v10 index:** `fed_speech_index/output/fed_speech_index.csv` as published.
- Monthly: the value on the last calendar day of each month.

## Hard data (as known at month end; FRED)
Core PCE y/y (two-month release lag), unemployment gap = CBO NAIRU − unemployment rate (one-month lag), real
rate = fed funds midpoint − Cleveland Fed 1-year expected inflation, 2-year Treasury yield (DGS2).

## Targets
- **Primary:** change in the 2-year Treasury yield over the next 6 months (works at the zero bound).
- Secondary: change over the next 3 months; change in the fed funds midpoint over the next 6 months
  (from 2015-12 only, after liftoff).

## Models (OLS, Newey-West standard errors with lags = horizon in months)
- **Base:** target ~ v10 + core PCE + u gap + real rate.
- **Full:** base + I + L + R.
- **Strict** (reported, no pass mark): both models plus the 2y − fed funds spread, i.e. beyond what the market
  already prices.

## Sample
Month ends from 2009-01 (a year of filter warm-up after the first rescored text, 2008-01) to the last month with a
6-month-ahead target.

## Pass marks (primary target only)
- **P1 in-sample:** joint Wald test that the I, L, R coefficients are zero, HAC, p < 0.05.
- **P2 out-of-sample:** expanding window, first forecast 2016-01, each forecast made only with data whose target
  was known by then (fit on months up to t − 6); the full model's RMSE is below the base model's.

Both pass → the sub-indexes add predictive value. One passes → inconclusive. Neither → they explain v10 but add
no signal.

## Descriptive only (no pass mark)
- **Implied neutral rate:** rolling 36-month regression of the R index on the real rate; implied neutral real rate
  = the real rate at which the fitted R equals 50 (reported only where the slope is positive). Compared with the
  SEP longer-run median minus 2% (from 2012).
- **Excess inflation worry:** residual of the I index on core PCE y/y (plotted, not tested separately: the full
  model's I coefficient, conditional on core PCE, is the same quantity).
- Each sub-index's correlation with v10 and with its hard-data counterpart.
