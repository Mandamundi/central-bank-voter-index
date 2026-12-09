"""Repeatability pilot of the FOMC sub-index rubric (rubric_subindex.py): a fixed sample of Fed texts, each scored twice.
Writes only inside pilot_subindex/. Run from fed_speech_index/ with its venv:

    .venv/bin/python ../pilot_subindex/pilot.py sample     # draw the sample by rule -> sample.json
    .venv/bin/python ../pilot_subindex/pilot.py run        # score every text twice (direct API, resumable) -> results.jsonl

fed_speech_index/data/ is never written to.
"""
from __future__ import annotations

import collections
import json
import os
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = 2
SEED = 11
V10 = "gpt-6-luna:v10"

# Windows chosen to stress each axis; a seeded draw of up to CAP texts from each (any text, relevant or not).
WINDOWS = [
    ("2008-09-01", "2008-12-31", "GFC and QE1", 10),
    ("2010-08-01", "2010-11-30", "QE2 debate, low inflation", 10),
    ("2013-05-01", "2013-09-30", "taper debate", 10),
    ("2019-06-01", "2019-10-31", "insurance cuts, end of runoff", 10),
    ("2021-04-01", "2021-11-30", "transitory debate", 12),
    ("2022-03-01", "2022-07-31", "hiking from zero, tight labor", 10),
    ("2023-07-01", "2023-12-31", "sufficiently restrictive", 10),
    ("2025-09-01", "2026-12-31", "end of runoff, RMPs, balance-sheet debate", 10),
]
PER_YEAR = 3
YEARS = range(2008, 2027)


def setup():
    sys.path.insert(0, os.getcwd())
    sys.path.insert(0, str(HERE))
    from dotenv import load_dotenv
    import config, openai_api, score, store, rubric_subindex
    load_dotenv(config.ROOT / ".env")
    load_dotenv(config.ROOT.parent / ".env")
    return config, openai_api, score, store, rubric_subindex


def sample() -> None:
    config, _, _, store, _ = setup()
    v10 = store.load_scores(V10)
    pool = sorted((s for s in store.load_speeches() if s["id"] in v10), key=lambda s: (s["date"], s["id"]))
    chosen, picked = [], set()
    for start, end, label, cap in WINDOWS:
        rng = random.Random(f"{SEED}-{label}")
        cands = [s for s in pool if start <= s["date"] <= end and s["id"] not in picked]
        for s in sorted(rng.sample(cands, min(cap, len(cands))), key=lambda s: s["date"]):
            picked.add(s["id"])
            chosen.append({"id": s["id"], "date": s["date"], "speaker": s["speaker"], "title": s["title"], "why": f"window: {label}"})
    rng = random.Random(f"{SEED}-random")
    for year in YEARS:
        rest = [s for s in pool if s["date"][:4] == str(year) and s["id"] not in picked]
        for s in rng.sample(rest, min(PER_YEAR, len(rest))):
            picked.add(s["id"])
            chosen.append({"id": s["id"], "date": s["date"], "speaker": s["speaker"], "title": s["title"], "why": f"random {year}"})
    for row in chosen:
        v = v10[row["id"]]
        row["v10_relevant"], row["v10_level"] = v["policy_relevant"], v["level"]
    (HERE / "sample.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(collections.Counter(r["why"].split(":")[0].split(" ")[0] for r in chosen), f"{len(chosen)} texts, {len(chosen) * RUNS} requests")


def run() -> None:
    config, openai_api, score, store, rub = setup()
    rows = json.loads((HERE / "sample.json").read_text())
    by_id = {s["id"]: s for s in store.load_speeches()}
    dates, levels = score.load_fed_funds()
    out = HERE / f"results_{rub.VERSION}.jsonl"
    done = {(r["id"], r["run"]) for r in map(json.loads, out.read_text().splitlines())} if out.exists() else set()
    system = rub.system_prompt()
    schema = rub.SubScore.model_json_schema()
    key = os.environ["OPENAI_API_KEY"]
    lock = threading.Lock()
    jobs = [(r["id"], run) for r in rows for run in range(1, RUNS + 1) if (r["id"], run) not in done]
    print(f"{len(jobs)} requests to send ({len(done)} already done)")

    def one(job):
        sid, run = job
        s = by_id[sid]
        lvl = score.fed_funds_on(s["date"], dates, levels)
        setting = f"federal funds {'target range' if '-' in lvl else 'target rate'} {lvl}%."
        body = openai_api.request_body(config.MODEL, config.REASONING_EFFORT, config.MAX_OUTPUT_TOKENS, system,
                                       rub.user_prompt(s, setting), schema)
        for attempt in range(4):
            try:
                r = rub.SubScore.model_validate_json(openai_api.output_text(openai_api.create(key, body)))
                break
            except Exception as e:  # noqa: BLE001  pilot: retry anything, report the last error
                err = e
        else:
            print(f"  {sid}#{run}: failed ({str(err)[:150]})")
            return
        rec = {"id": sid, "run": run}
        for name in rub.AXES:
            a = getattr(r, name)
            rec[name] = {"addressed": a.addressed, "level": a.level if a.addressed else None, "summary": a.summary,
                         "evidence": a.evidence, "evidence_verified": score.verify_quotes(a.evidence, s["text"])}
        with lock:
            with out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    with ThreadPoolExecutor(max_workers=24) as pool:
        for i, _ in enumerate(pool.map(one, jobs), 1):
            if i % 40 == 0:
                print(f"  {i}/{len(jobs)}", flush=True)
    print(openai_api.usage_summary())


if __name__ == "__main__":
    {"sample": sample, "run": run}[sys.argv[1]]()
