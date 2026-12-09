"""Full-history rescore of Fed texts since 2008 with the sub-index rubric, through the Batch API (half price,
results within 24 hours). Writes only inside pilot_subindex/full/. Run from fed_speech_index/ with its venv:

    .venv/bin/python ../pilot_subindex/rescore.py           # collect finished batches, then submit what is left
    .venv/bin/python ../pilot_subindex/rescore.py --collect-only
    .venv/bin/python ../pilot_subindex/rescore.py --dry-run # count texts and estimated tokens; send nothing

Rerun every few hours until it reports nothing left: the batch queue holds config.BATCH_QUEUE_TOKENS of input
at once, so the backlog goes up in rounds. Batches are recorded in full/batches.json, so stopping loses nothing.
Every text scored by v10 from START on is scored once (relevant to v10 or not: outlook speeches still address
inflation and labor).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FULL = HERE / "full"
START = "2008-01-01"
V10 = "gpt-6-luna:v10"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--collect-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    sys.path[:0] = [os.getcwd(), str(HERE)]
    from dotenv import load_dotenv
    import config, openai_api, score, store, rubric_subindex as rub
    load_dotenv(config.ROOT / ".env")
    load_dotenv(config.ROOT.parent / ".env")

    FULL.mkdir(exist_ok=True)
    version = f"{config.MODEL}:{rub.VERSION}"
    out = FULL / f"scores_{rub.VERSION}.jsonl"
    by_id = {s["id"]: s for s in store.load_speeches()}
    v10 = store.load_scores(V10)
    todo_ids = sorted((i for i in v10 if by_id[i]["date"] >= START), key=lambda i: by_id[i]["date"], reverse=True)
    done = {json.loads(l)["id"] for l in out.read_text().splitlines()} if out.exists() else set()
    queue = openai_api.BatchQueue(os.environ.get("OPENAI_API_KEY", ""), FULL / "batches.json", version)

    if not args.dry_run:
        def on_result(sid: str, _tag: str, text: str) -> bool:
            try:
                r = rub.SubScore.model_validate_json(text)
            except ValueError as error:
                print(f"  {sid}: bad response ({str(error)[:100]})")
                return False
            s = by_id[sid]
            rec = {"id": sid, "date": s["date"], "speaker": s["speaker"], "scorer_version": version,
                   "scored_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
            for name in rub.AXES:
                a = getattr(r, name)
                rec[name] = {"addressed": a.addressed, "level": a.level if a.addressed else None, "summary": a.summary,
                             "evidence": a.evidence, "evidence_verified": score.verify_quotes(a.evidence, s["text"])}
            with out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            done.add(sid)
            return True

        print("collect:", queue.collect(on_result, lambda i, reason: print(f"  {i}: failed ({reason[:120]})")))

    pending = queue.pending()
    todo = [i for i in todo_ids if i not in done and i not in pending]
    print(f"{len(todo_ids)} texts since {START}: {len(done)} scored, {len(pending)} in open batches, {len(todo)} to submit")
    if args.collect_only or not todo:
        print("Nothing left to score." if not todo and not pending else "")
        print(openai_api.usage_summary())
        return

    dates, levels = score.load_fed_funds()
    system, schema = rub.system_prompt(), rub.SubScore.model_json_schema()
    reqs = []
    for i in todo:
        s = by_id[i]
        lvl = score.fed_funds_on(s["date"], dates, levels)
        setting = f"federal funds {'target range' if '-' in lvl else 'target rate'} {lvl}%."
        reqs.append((i, "", openai_api.request_body(config.MODEL, config.REASONING_EFFORT, config.MAX_OUTPUT_TOKENS,
                                                    system, rub.user_prompt(s, setting), schema)))
    if args.dry_run:
        tokens = sum(openai_api.estimate_tokens(openai_api.prompt_text(b)) for _, _, b in reqs)
        print(f"dry run: {len(reqs)} requests, ~{tokens:,} estimated input tokens (upper estimate); "
              f"queue room now {config.BATCH_QUEUE_TOKENS - queue.queued_tokens():,}")
        return
    n = queue.submit(reqs, config.BATCH_QUEUE_TOKENS, config.BATCH_MAX_REQUESTS)
    print(f"submitted {n} of {len(reqs)}; rerun after these finish to submit the rest")


if __name__ == "__main__":
    main()
