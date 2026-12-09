"""The pre-registered incremental-value test (PREREGISTRATION.md). Run from the repository root in a throwaway env:

    uv run --no-project --with pandas --with statsmodels --with matplotlib python pilot_subindex/test_value.py

Writes full/output/monthly.csv, full/output/test_results.json and full/output/subindex_chart.png.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "full" / "output"
HD = HERE / "hard_data"


def fred(name: str) -> pd.Series:
    df = pd.read_csv(HD / f"{name}.csv", parse_dates=["observation_date"], na_values=".")
    return df.set_index("observation_date")[name].dropna()


def daily(path: Path, col: str = "index") -> pd.Series:
    df = pd.read_csv(path, parse_dates=["date"])
    return df.set_index("date")[col]


# ---- monthly panel (month-end values, data as known then)
me = pd.date_range("2008-01-31", "2026-11-30", freq="ME")
asof = lambda s: s.reindex(s.index.union(me)).ffill().reindex(me)

v10 = asof(daily(ROOT / "fed_speech_index/output/fed_speech_index.csv"))
I, L, R, B = (asof(daily(OUT / f"sub_{a}.csv")) for a in ("inflation", "labor", "restrictiveness", "balance_sheet"))

pce = fred("PCEPILFE"); pce_yoy = 100 * pce.pct_change(12)
pce_yoy.index = pce_yoy.index + pd.offsets.MonthEnd(0) + pd.offsets.MonthEnd(2)       # month m known at end of m+2
un = fred("UNRATE"); un.index = un.index + pd.offsets.MonthEnd(0) + pd.offsets.MonthEnd(1)
nrou = fred("NROU")
exp1 = fred("EXPINF1YR"); exp1.index = exp1.index + pd.offsets.MonthEnd(0)
ff = pd.read_csv(ROOT / "fed_speech_index/data/fed_funds.csv", parse_dates=["date"])
ff = ff.set_index("date")["level"].map(lambda s: np.mean([float(x) for x in str(s).split("-")]))
dgs2 = fred("DGS2")
sep_lr = fred("FEDTARMDLR")

m = pd.DataFrame({"v10": v10, "I": I, "L": L, "R": R, "B": B, "core_pce": asof(pce_yoy),
                  "u_gap": asof(nrou) - asof(un), "ff": asof(ff), "y2": asof(dgs2), "sep_lr": asof(sep_lr)})
m["real_rate"] = m["ff"] - asof(exp1)
m["spread"] = m["y2"] - m["ff"]
for h in (3, 6):
    m[f"d2y_{h}"] = m["y2"].shift(-h) - m["y2"]
m["dff_6"] = m["ff"].shift(-6) - m["ff"]
m.to_csv(OUT / "monthly.csv", float_format="%.3f")

BASE = ["v10", "core_pce", "u_gap", "real_rate"]
SUB = ["I", "L", "R"]
results: dict = {}


def insample(target: str, h: int, start: str, extra: list[str] = []) -> dict:
    d = m.loc[start:, [target] + BASE + SUB + extra].dropna()
    y = d[target]
    xb = sm.add_constant(d[BASE + extra]); xf = sm.add_constant(d[BASE + extra + SUB])
    fb = sm.OLS(y, xb).fit(cov_type="HAC", cov_kwds={"maxlags": h})
    ff_ = sm.OLS(y, xf).fit(cov_type="HAC", cov_kwds={"maxlags": h})
    wald = ff_.wald_test(" , ".join(f"{s} = 0" for s in SUB), scalar=True)
    return {"n": int(len(d)), "from": str(d.index[0].date()), "to": str(d.index[-1].date()),
            "r2_base": round(fb.rsquared, 3), "r2_full": round(ff_.rsquared, 3),
            "wald_stat": round(float(wald.statistic), 2), "wald_p": round(float(wald.pvalue), 4),
            "coef": {k: [round(ff_.params[k], 4), round(ff_.tvalues[k], 2)] for k in BASE + extra + SUB}}


def oos(target: str, h: int, start: str, first: str = "2016-01-31", extra: list[str] = []) -> dict:
    d = m.loc[start:, [target] + BASE + SUB + extra].dropna()
    errs = {"base": [], "full": [], "mean": []}
    for t in d.loc[first:].index:
        train = d.loc[: t - pd.offsets.MonthEnd(h)]                    # targets known by t
        for name, cols in (("base", BASE + extra), ("full", BASE + extra + SUB)):
            fit = sm.OLS(train[target], sm.add_constant(train[cols])).fit()
            pred = fit.predict(sm.add_constant(d.loc[[t], cols], has_constant="add")).iloc[0]
            errs[name].append(d.at[t, target] - pred)
        errs["mean"].append(d.at[t, target] - train[target].mean())
    rmse = {k: round(float(np.sqrt(np.mean(np.square(v)))), 4) for k, v in errs.items()}
    # Clark-West adjusted MSE difference (nested models), one-sided, HAC t-stat
    eb, ef = np.array(errs["base"]), np.array(errs["full"])
    fb_, ff2 = (d.loc[first:, target].values - eb), (d.loc[first:, target].values - ef)
    cw = eb ** 2 - (ef ** 2 - (fb_ - ff2) ** 2)
    cwt = sm.OLS(cw, np.ones_like(cw)).fit(cov_type="HAC", cov_kwds={"maxlags": h}).tvalues[0]
    return {"n": len(eb), "rmse": rmse, "ratio_full_to_base": round(rmse["full"] / rmse["base"], 3),
            "clark_west_t": round(float(cwt), 2)}


START = "2009-01-31"
results["primary_d2y_6"] = {"in_sample": insample("d2y_6", 6, START), "out_of_sample": oos("d2y_6", 6, START)}
results["d2y_3"] = {"in_sample": insample("d2y_3", 3, START), "out_of_sample": oos("d2y_3", 3, START)}
results["dff_6_from_2015_12"] = {"in_sample": insample("dff_6", 6, "2015-12-31"),
                                 "out_of_sample": oos("dff_6", 6, "2015-12-31", first="2019-01-31")}
results["strict_d2y_6_plus_spread"] = {"in_sample": insample("d2y_6", 6, START, ["spread"]),
                                       "out_of_sample": oos("d2y_6", 6, START, extra=["spread"])}

p = results["primary_d2y_6"]
results["verdict"] = {"P1_wald_p_lt_0.05": p["in_sample"]["wald_p"] < 0.05,
                      "P2_oos_full_beats_base": p["out_of_sample"]["rmse"]["full"] < p["out_of_sample"]["rmse"]["base"]}

# ---- descriptive
d = m.loc[START:]
results["correlations"] = {
    "I~v10": round(d["I"].corr(d["v10"]), 2), "L~v10": round(d["L"].corr(d["v10"]), 2), "R~v10": round(d["R"].corr(d["v10"]), 2),
    "I~core_pce": round(d["I"].corr(d["core_pce"]), 2), "L~u_gap": round(d["L"].corr(d["u_gap"]), 2),
    "R~real_rate": round(d["R"].corr(d["real_rate"]), 2), "B~v10": round(d["B"].corr(d["v10"]), 2)}

rs = []
for t in d.index[35:]:
    w = d.loc[t - pd.offsets.MonthEnd(35): t, ["R", "real_rate"]].dropna()
    b, a = np.polyfit(w["real_rate"], w["R"], 1)
    rs.append((t, (50 - a) / b if b > 0.5 else np.nan, b))
rstar = pd.DataFrame(rs, columns=["date", "implied_rstar", "slope"]).set_index("date")
rstar["sep_lr_real"] = d["sep_lr"] - 2
both = rstar.dropna()
results["implied_rstar"] = {
    "months_with_slope_gt_0.5": int(rstar["implied_rstar"].notna().sum()), "months": len(rstar),
    "corr_with_sep_lr_real": round(both["implied_rstar"].corr(both["sep_lr_real"]), 2) if len(both) > 10 else None,
    "latest": {str(k.date()): round(v, 2) for k, v in rstar["implied_rstar"].dropna().tail(1).items()},
    "by_year_mean": {str(y): round(v, 2) for y, v in rstar["implied_rstar"].groupby(rstar.index.year).mean().dropna().items()},
    "sep_lr_real_by_year": {str(y): round(v, 2) for y, v in rstar["sep_lr_real"].groupby(rstar.index.year).mean().dropna().items()}}
rstar.to_csv(OUT / "implied_rstar.csv", float_format="%.3f")

ires = sm.OLS(d["I"], sm.add_constant(d[["core_pce"]]), missing="drop").fit()
m["I_excess"] = ires.resid
results["excess_inflation_worry_by_year"] = {str(y): round(v, 1) for y, v in m.loc[START:, "I_excess"].groupby(m.loc[START:].index.year).mean().items()}

(OUT / "test_results.json").write_text(json.dumps(results, indent=1) + "\n")
print(json.dumps(results, indent=1))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(4, 1, figsize=(11, 12), sharex=True)
d = m.loc["2008":]
ax[0].plot(d["v10"], label="v10 stance", color="k"); ax[0].plot(d["I"], label="I inflation"); ax[0].plot(d["L"], label="L labor"); ax[0].plot(d["R"], label="R restrictiveness")
ax[0].axhline(50, color="grey", lw=0.5); ax[0].legend(ncol=4, fontsize=8); ax[0].set_title("Sub-indexes (50 = at target / max employment / neutral)")
ax[1].plot(d["I_excess"], color="C0"); ax[1].axhline(0, color="grey", lw=0.5); ax[1].set_title("Excess inflation worry: I minus what core PCE explains (points)")
ax[2].plot(rstar["implied_rstar"], label="implied neutral real rate (speeches, 36m rolling)"); ax[2].plot(rstar["sep_lr_real"], label="SEP longer-run median − 2%")
ax[2].legend(fontsize=8); ax[2].set_title("Implied neutral real rate (%)")
ax[3].plot(d["real_rate"], label="real fed funds"); ax[3].plot(d["core_pce"], label="core PCE y/y"); ax[3].plot(d["u_gap"], label="u gap (NAIRU − U)")
ax[3].axhline(0, color="grey", lw=0.5); ax[3].legend(fontsize=8); ax[3].set_title("Hard data")
fig.tight_layout(); fig.savefig(OUT / "subindex_chart.png", dpi=110)
