"""Fetch and parse the Fed's SEP projection tables. Run from the repository root:

    uv run --no-project --with pandas --with lxml --with html5lib --with beautifulsoup4 \
        python pilot_subindex/sep_test/parse_sep.py

1. Downloads any SEP table page listed on the Fed's current FOMC calendar that is not yet in tables/
   (pages for 2012-2020 were downloaded once from the historical calendar and are kept here).
2. Refreshes FEDTARMDLR.csv (longer-run fed funds median) from FRED.
3. Parses every page's figure tables into ../hard_data/sep_central_tendency.csv:
   date, var (gdp, unemp, pce, core), year (calendar year or LR), ct (central-tendency midpoint).
   The figure tables come in the order GDP, unemployment, PCE, core PCE; pages before Dec 2020 have no core PCE.
"""
from __future__ import annotations

import re
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
TABLES = HERE / "tables"
FED = "https://www.federalreserve.gov/monetarypolicy/"
UA = {"User-Agent": "curl/8.7.1"}


def get(url: str) -> bytes:
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


def fetch_new() -> None:
    TABLES.mkdir(exist_ok=True)
    cal = get(FED + "fomccalendars.htm").decode("utf-8", "ignore")
    for name in sorted(set(re.findall(r"fomcprojtabl?e?(\d{8})\.htm", cal))):
        if (TABLES / f"{name}.htm").exists():
            continue
        for page in (f"fomcprojtabl{name}.htm", f"fomcprojtable{name}.htm"):
            try:
                (TABLES / f"{name}.htm").write_bytes(get(FED + page))
                print("downloaded", page)
                break
            except Exception:
                continue
    try:
        (HERE / "FEDTARMDLR.csv").write_bytes(get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=FEDTARMDLR"))
    except Exception as e:  # keep the existing file
        print("FRED refresh failed, keeping FEDTARMDLR.csv:", e)


def clean(v) -> str:
    return re.sub(r"\s+", " ", str(v)).strip()


def parse() -> pd.DataFrame:
    rows = []
    for f in sorted(TABLES.glob("*.htm")):
        d = f.stem[:8]
        try:
            tables = [t.map(clean) for t in pd.read_html(f)]
        except ValueError:
            print("no tables in", f.name)
            continue
        ct = [t for t in tables if t.iloc[:, 0].str.contains("Upper End of Central Tendency").any()][:4]
        if len(ct) < 3:
            print("too few figure tables in", f.name)
            continue
        for var, t in zip(["gdp", "unemp", "pce", "core"], ct):
            t = t.set_index(t.columns[0])
            t.columns = [clean(c[-1] if isinstance(c, tuple) else c) for c in t.columns]
            up, lo = t.loc["Upper End of Central Tendency"], t.loc["Lower End of Central Tendency"]
            for c in t.columns:
                try:
                    mid = (float(up[c]) + float(lo[c])) / 2
                except ValueError:
                    continue
                rows.append(dict(date=d, var=var, year="LR" if "onger" in c else c[:4], ct=mid))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    fetch_new()
    df = parse()
    df.to_csv(HERE.parent / "hard_data" / "sep_central_tendency.csv", index=False)
    print(df["date"].nunique(), "SEP meetings,", df["date"].min(), "to", df["date"].max())
