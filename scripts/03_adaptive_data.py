"""Adaptive Data: upload, quote, and (only with --run and under the cap) launch, wait, download."""
import argparse
import json
import sys
from pathlib import Path

from adaption_common import ROOT, client, log, upload

sys.path.insert(0, str(ROOT))
from saltswap.files import platform_rows, read_jsonl, read_table, write_training_csv  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--csv")
    src.add_argument("--dataset-id")
    p.add_argument("--name", default="saltswap-seeds")
    p.add_argument("--trial", action="store_true", help="trial_rows input rows and 100 similar rows")
    p.add_argument("--run", action="store_true", help="spend credits; without it only a quote is made")
    p.add_argument("--no-expand", action="store_true")
    p.add_argument("--no-translate", action="store_true")
    p.add_argument("--similar-rows", type=int)
    p.add_argument("--max-credits", type=float)
    p.add_argument("--blueprint", default=str(ROOT / "configs/adaptive_data_blueprint.txt"))
    p.add_argument("--translate", type=json.loads, help="JSON in place of the configured languages and rate")
    p.add_argument("--pairs", action="store_true", help="preference pairs: our answer against a wrong one, rows unchanged")
    p.add_argument("--trial-rows", type=int)
    p.add_argument("--download", help="save the finished dataset here (id, prompt, completion CSV) and exit")
    p.add_argument("--seeds", default=str(ROOT / "data/seeds/seeds_train.jsonl"), help="ties returned rows to their seeds")
    a = p.parse_args()
    cfg = json.loads((ROOT / "configs/pipeline.json").read_text(encoding="utf-8"))["adaptive_data"]
    c = client()

    if a.download:
        if not a.dataset_id:
            sys.exit("--download needs --dataset-id")
        Path(a.download).parent.mkdir(parents=True, exist_ok=True)
        original = Path(a.download).with_suffix(".platform.csv")
        c.datasets.download(a.dataset_id, file_format="csv").write_to_file(original)
        rows = platform_rows(read_table(original), read_jsonl(a.seeds))
        if not any(r["id"] for r in rows):
            sys.exit(f"no row of {original} can be tied to a seed; its columns have changed again, fix platform_rows")
        write_training_csv(a.download, rows)
        log("download", dataset_id=a.dataset_id, file=a.download, rows=len(rows),
            rows_with_seed=sum(bool(r["id"]) for r in rows))
        return

    dataset_id = a.dataset_id or upload(c, a.csv, a.name)
    similar = a.similar_rows if a.similar_rows is not None else 100 if a.trial else cfg["expand"]["similar_rows"]
    args = {
        "column_mapping": {"prompt": "prompt", "completion": "completion"},
        "recipe_specification": {"recipes": cfg["recipes"]},
        "brand_controls": {
            "blueprint": Path(a.blueprint).read_text(encoding="utf-8"),
            "hallucination_mitigation": True},
    }
    if a.trial:
        args["job_specification"] = {"max_rows": a.trial_rows or cfg["trial_rows"]}
    if a.pairs:
        args["training_type"] = "preference_pairs"
        args["recipe_specification"] = {"recipes": {"deduplication": False, "prompt_rephrase": False, "reasoning_traces": False}}
    if not a.no_translate:
        args["translate"] = a.translate or cfg["translate"]
    if not a.no_expand:
        args["expand"] = {"similar_rows": similar, "general_rows": cfg["expand"]["general_rows"]}
    quote = c.datasets.adapt(dataset_id, **args, estimate=True)
    credits = quote.estimated_credits_consumed
    log("quote", kind="adaptive_data", dataset_id=dataset_id, trial=a.trial, credits=credits,
        minutes=quote.estimated_minutes,
        options={k: v for k, v in args.items() if k not in ("brand_controls", "column_mapping")})
    cap = a.max_credits if a.max_credits is not None else 60 if a.trial else cfg["max_credits_main_run"]
    if not a.run:
        print("Quote only. Nothing was started.")
        return
    if credits is None or credits > cap:
        sys.exit(f"quote {credits} is over the cap {cap}; nothing was started")
    run = c.datasets.adapt(dataset_id, **args)
    log("spend", kind="adaptive_data", dataset_id=dataset_id, run_id=run.run_id, credits=run.estimated_credits_consumed)
    st = c.datasets.wait_for_completion(dataset_id, timeout=4 * 3600)
    log("finished", kind="adaptive_data", dataset_id=dataset_id, status=st.status, rows=st.row_count)


if __name__ == "__main__":
    main()
