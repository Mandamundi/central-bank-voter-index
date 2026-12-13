"""SEP comparison test (PREREGISTRATION.md in this folder). Run from the repository root:

    uv run --no-project --with pandas --with statsmodels --with matplotlib python pilot_subindex/sep_test/test_sep.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HD = HERE.parent / "hard_data"
OUT = ROOT / "fed_speech_index/output"

sep = pd.read_csv(HD / "sep_central_tendency.csv", dtype={"date": str, "year": str})
sep["date"] = pd.to_datetime(sep["date"])
dates = sorted(sep["date"].unique())


def proj(d, var, year):
    x = sep[(sep.date == d) & (sep["var"] == var) & (sep.year == str(year))]["ct"]
    return float(x.iloc[0]) if len(x) else np.nan


def daily(name):
    s = pd.read_csv(OUT / f"fomc_voter_{name}.csv", parse_dates=["date"]).set_index("date")["index"]
    return s


def asof(s, d):
    s = s[s.index <= d]
    return float(s.iloc[-1]) if len(s) else np.nan


def fred(path, name):
    df = pd.read_csv(path, parse_dates=["observation_date"], na_values=".")
    return df.set_index("observation_date")[name].dropna()


I, L, R = daily("inflation_outlook"), daily("labor_tightness"), daily("policy_restrictiveness")
main = pd.read_csv(OUT / "fed_speech_index.csv", parse_dates=["date"]).set_index("date")["index"]
ff = pd.read_csv(ROOT / "fed_speech_index/data/fed_funds.csv", parse_dates=["date"])
ff = ff.set_index("date")["level"].map(lambda s: np.mean([float(x) for x in str(s).split("-")]))
lr_ff = fred(HERE / "FEDTARMDLR.csv", "FEDTARMDLR")
core = fred(HD / "PCEPILFE.csv", "PCEPILFE")
core = 100 * core.pct_change(12)
core.index = core.index + pd.offsets.MonthEnd(0) + pd.offsets.MonthEnd(2)
un = fred(HD / "UNRATE.csv", "UNRATE")
un.index = un.index + pd.offsets.MonthEnd(0) + pd.offsets.MonthEnd(1)

rows = []
for d in dates:
    y = d.year
    pre = d - pd.Timedelta(days=1)
    rows.append(dict(
        date=d, year=y,
        I=asof(I, pre), L=asof(L, pre), R=asof(R, pre), main=asof(main, pre),
        pce_next=proj(d, "pce", y + 1), u_next=proj(d, "unemp", y + 1), u_lr=proj(d, "unemp", "LR"),
        ff=asof(ff, d), lr_ff=asof(lr_ff, d), core=asof(core, pre), un=asof(un, pre)))
m = pd.DataFrame(rows).set_index("date")
m["twin_I"] = m["pce_next"] - 2
m["twin_L"] = m["u_lr"] - m["u_next"]
m["twin_R"] = m["ff"] - m["lr_ff"]

# ---- lead panel: consecutive meetings, fixed target year Y_t + 1
lead = []
for a, b in zip(dates[:-1], dates[1:]):
    ty = a.year + 1
    lead.append(dict(
        date=b,
        rev_I=proj(b, "pce", ty) - proj(a, "pce", ty),
        rev_L=(proj(b, "unemp", "LR") - proj(b, "unemp", ty)) - (proj(a, "unemp", "LR") - proj(a, "unemp", ty)),
        rev_R=m.loc[b, "lr_ff"] - m.loc[a, "lr_ff"],
        dI=m.loc[b, "I"] - m.loc[a, "I"], dL=m.loc[b, "L"] - m.loc[a, "L"], dR=m.loc[b, "R"] - m.loc[a, "R"],
        dmain=m.loc[b, "main"] - m.loc[a, "main"],
        dcore=m.loc[b, "core"] - m.loc[a, "core"], dun=m.loc[b, "un"] - m.loc[a, "un"],
        dff=m.loc[b, "ff"] - m.loc[a, "ff"]))
ld = pd.DataFrame(lead).set_index("date")


def ols(y, X):
    d = ld[[y] + X].dropna()
    r = sm.OLS(d[y], sm.add_constant(d[X])).fit(cov_type="HC3")
    return r, len(d)


SPEC = {"I": ("dcore", +1), "L": ("dun", +1), "R": ("dff", -1)}
res = {}
for k, (ctrl, sign) in SPEC.items():
    lvl = m[[k, f"twin_{k}"]].dropna()
    r_full, n = ols(f"rev_{k}", [f"d{k}", ctrl])
    r_raw, _ = ols(f"rev_{k}", [f"d{k}"])
    nz = ld[ld[f"rev_{k}"].abs() > 1e-9]
    hit = float((np.sign(nz[f"d{k}"]) * sign == np.sign(nz[f"rev_{k}"])).mean())
    coef, p = r_full.params[f"d{k}"], r_full.pvalues[f"d{k}"]
    res[k] = {
        "n_meetings": len(lvl),
        "level_r": round(lvl[k].corr(lvl[f"twin_{k}"]), 3),
        "level_spearman": round(lvl[k].corr(lvl[f"twin_{k}"], method="spearman"), 3),
        "level_pass": bool(lvl[k].corr(lvl[f"twin_{k}"]) >= 0.70),
        "lead_n": n,
        "lead_coef": round(coef, 4), "lead_p": round(p, 4),
        "lead_pass": bool(np.sign(coef) == sign and p < 0.05),
        "control": ctrl, "control_coef": round(r_full.params[ctrl], 4), "control_p": round(r_full.pvalues[ctrl], 4),
        "lead_raw_coef": round(r_raw.params[f"d{k}"], 4), "lead_raw_p": round(r_raw.pvalues[f"d{k}"], 4),
        "lead_r2": round(r_full.rsquared, 3),
        "hit_rate_nonzero": round(hit, 3), "n_nonzero_revisions": len(nz),
    }
    # reference: does the main index do the same job?
    r_main, _ = ols(f"rev_{k}", ["dmain", ctrl])
    res[k]["main_index_coef"] = round(r_main.params["dmain"], 4)
    res[k]["main_index_p"] = round(r_main.pvalues["dmain"], 4)

m.to_csv(HERE / "sep_panel.csv", float_format="%.3f")
ld.to_csv(HERE / "sep_lead_panel.csv", float_format="%.3f")
(HERE / "results.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))

# ---- chart: each subindex vs its twin
fig, ax = plt.subplots(3, 1, figsize=(11, 10), sharex=True)
lab = {"I": ("Inflation Outlook", "SEP: PCE next year − 2%"),
       "L": ("Labor Tightness", "SEP: longer-run − next-year unemployment"),
       "R": ("Policy Restrictiveness", "fed funds − SEP longer-run fed funds")}
s = {"I": I, "L": L, "R": R}
for a, k in zip(ax, "ILR"):
    a.plot(s[k][s[k].index >= "2011-06-01"], color="#1f4e79", label=lab[k][0] + " (L)")
    a.axhline(50, color="grey", lw=0.6)
    b = a.twinx()
    b.plot(m.index, m[f"twin_{k}"], "o-", color="#c0504d", ms=3, label=lab[k][1] + " (R)")
    b.axhline(0, color="#c0504d", lw=0.4, ls=":")
    a.set_title(f"{lab[k][0]}: r = {res[k]['level_r']:.2f}", loc="left", fontsize=10)
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = b.get_legend_handles_labels()
    a.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8)
fig.tight_layout()
fig.savefig(HERE / "subindexes_vs_sep.png", dpi=130)
