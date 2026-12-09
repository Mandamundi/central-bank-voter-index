"""Score texts for the US - MM AI FOMC Voter Hawkish-Dovish Subindexes (subindex_rubric.py) with OpenAI.

Every text that already has a v10 score (score.py runs first) and is dated config.SUBINDEX_SCORE_FROM or later
gets one subindex score, appended to data/subindex_scores.jsonl. Safe to stop and rerun at any time.

    python score_subindex.py              # score what is outstanding now (the daily run: a handful of texts)
    python score_subindex.py --limit 20
    python score_subindex.py --batch      # backlog through the Batch API (after a rubric change); rerun until done
    python score_subindex.py --batch --collect-only

Uses the same model, settings, rate limiter and retry rules as score.py; batches are recorded in
data/subindex_batches.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import threading
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

from dotenv import load_dotenv

import config
import openai_api
import score
import store
import subindex_rubric as rub

SCHEMA = rub.SubScore.model_json_schema()


def load_sub_scores(scorer_version: str = config.SUB_SCORER_VERSION) -> dict[str, dict]:
    out = {}
    if config.SUB_SCORES.exists():
        with config.SUB_SCORES.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    s = json.loads(line)
                    if s["scorer_version"] == scorer_version:
                        out[s["id"]] = s
    return out


def setting(ff_level: str) -> str:
    return f"federal funds {'target range' if '-' in ff_level else 'target rate'} {ff_level}%."


def request_body(speech: dict, ff_level: str) -> dict:
    return openai_api.request_body(config.MODEL, config.REASONING_EFFORT, config.MAX_OUTPUT_TOKENS,
                                   rub.system_prompt(), rub.user_prompt(speech, setting(ff_level)), SCHEMA)


def call_openai(api_key: str, speech: dict, ff_level: str) -> rub.SubScore:
    return rub.SubScore.model_validate_json(openai_api.output_text(openai_api.create(api_key, request_body(speech, ff_level))))


def record(speech: dict, result: rub.SubScore) -> dict:
    rec = {"id": speech["id"], "date": speech["date"], "speaker": speech["speaker"],
           "scorer_version": config.SUB_SCORER_VERSION,
           "scored_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    for name in rub.AXES:
        a = getattr(result, name)
        rec[name] = {"addressed": a.addressed, "level": a.level if a.addressed else None, "summary": a.summary,
                     "evidence": a.evidence, "evidence_verified": score.verify_quotes(a.evidence, speech["text"])}
    return rec


def append(rec: dict) -> None:
    with config.SUB_SCORES.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def outstanding() -> list[dict]:
    v10 = store.load_scores()
    done = load_sub_scores()
    todo = [s for s in store.load_speeches()
            if s["id"] in v10 and s["id"] not in done and s["date"] >= config.SUBINDEX_SCORE_FROM]
    return sorted(todo, key=lambda s: (s["date"], s["id"]), reverse=True)


def run_batch(key: str, todo: list[dict], ff, submit: bool) -> int:
    queue = openai_api.BatchQueue(key, config.SUB_BATCHES, config.SUB_SCORER_VERSION)
    speeches = {s["id"]: s for s in outstanding()}

    def on_result(sid: str, _tag: str, text: str) -> bool:
        speech = speeches.get(sid)
        if not speech:
            return False
        try:
            result = rub.SubScore.model_validate_json(text)
        except ValueError as error:
            print(f"  {sid}: bad response ({str(error)[:120]}); will be resubmitted")
            return False
        append(record(speech, result))
        del speeches[sid]
        return True

    collected = queue.collect(on_result, lambda i, reason: print(f"  {i}: failed in batch ({reason[:120]}); will be resubmitted"))
    print(f"  {collected['scored']} scored, {collected['failed']} to resubmit, {collected['still_running']} batches still running")
    if not submit:
        return 0
    waiting = queue.pending()
    rest = [s for s in todo if s["id"] in speeches and s["id"] not in waiting]
    n = queue.submit([(s["id"], "", request_body(s, ff(s))) for s in rest], config.BATCH_QUEUE_TOKENS, config.BATCH_MAX_REQUESTS)
    print(f"Submitted {n}; {len(queue.pending())} texts in open batches; {len(rest) - n} waiting for queue room.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--batch", action="store_true")
    ap.add_argument("--collect-only", action="store_true")
    args = ap.parse_args()
    load_dotenv(config.ROOT / ".env")
    load_dotenv(config.ROOT.parent / ".env")
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        sys.exit("OPENAI_API_KEY is not set (put it in .env locally, or in the repo's Actions secrets).")
    ff_dates, ff_levels = score.load_fed_funds()
    ff = lambda s: score.fed_funds_on(s["date"], ff_dates, ff_levels)  # noqa: E731
    todo = outstanding()
    if args.limit:
        todo = todo[: args.limit]
    print(f"{len(todo)} texts to score with {config.SUB_SCORER_VERSION}")
    if args.batch:
        return run_batch(key, todo, ff, submit=not args.collect_only)
    waiting = openai_api.BatchQueue(key, config.SUB_BATCHES, config.SUB_SCORER_VERSION).pending()
    todo = [s for s in todo if s["id"] not in waiting]

    limiter = score.RateLimiter(config.REQUESTS_PER_MINUTE)
    lock = threading.Lock()
    counts = {"done": 0, "failed": 0}
    stop: list[str] = []

    def job(speech: dict) -> None:
        try:
            result = score.score_one(key, limiter, stop, speech, ff(speech), call=call_openai)
        except score.QuotaExhausted:
            stop.append("quota")
            return
        except score.FatalAPIError as e:
            stop.append(str(e))
            return
        with lock:
            if result is None:
                if not stop:
                    counts["failed"] += 1
                    print(f"  {speech['id']}: gave up for now (will retry next run)")
                return
            append(record(speech, result))
            counts["done"] += 1
            levels = " ".join(f"{n[0].upper()}{getattr(result, n).level if getattr(result, n).addressed else '-'}" for n in rub.AXES)
            print(f"[{counts['done']}/{len(todo)}] {speech['date']} {speech['speaker']}: {levels}", flush=True)

    pending = set()
    with ThreadPoolExecutor(max_workers=config.MAX_IN_FLIGHT) as pool:
        for speech in todo:
            while len(pending) >= config.MAX_IN_FLIGHT and not stop:
                _, pending = wait(pending, timeout=5, return_when=FIRST_COMPLETED)
            if stop:
                break
            pending.add(pool.submit(job, speech))
            time.sleep(60.0 / config.REQUESTS_PER_MINUTE)
        for f in pending:
            f.result()
    if stop:
        sys.exit("OpenAI credit exhausted; add credit and rerun." if stop[0] == "quota" else stop[0])
    print(f"Scored {counts['done']}, failed {counts['failed']}.")
    print(openai_api.usage_summary())
    return 0


if __name__ == "__main__":
    sys.exit(main())
