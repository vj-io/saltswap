"""AutoScientist: one uploaded dataset per run, launch settings saved, checkpoint downloaded.

The API has no training quote. Launching may spend credits: ask first, and read the order
summary in the web app for the first run.
"""
import argparse
import json
import sys
from pathlib import Path

from adaption_common import ROOT, client, log, upload

sys.path.insert(0, str(ROOT))
from saltswap.files import read_table  # noqa: E402


def finish(c, run_id, out):
    run = c.autoscientist.wait_for_completion(run_id)
    (out / "final.json").write_text(json.dumps(run.to_dict(), indent=2, default=str), encoding="utf-8")
    log("finished", kind="autoscientist", name=out.name, run_id=run_id, status=run.status,
        best_win_rate=run.best_win_rate, error=run.error)
    if run.status != "succeeded" or not run.download_available:
        sys.exit(f"run {run_id} ended as {run.status}; nothing to download")
    with c.autoscientist.with_streaming_response.download(run_id) as r:
        r.stream_to_file(out / "best-checkpoint.tgz")
    print(f"saved {out / 'best-checkpoint.tgz'}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--name", required=True)
    p.add_argument("--csv")
    p.add_argument("--dataset-id")
    p.add_argument("--model")
    p.add_argument("--general-rows", type=int, help="default: the configured share of the final mix")
    p.add_argument("--domain-rows", type=int, default=0)
    p.add_argument("--warm-start", help="Hugging Face repo of a published adapter")
    p.add_argument("--hyperparams", type=json.loads, help="JSON; fields left out are chosen by the platform")
    p.add_argument("--max-iterations", type=int)
    p.add_argument("--no-wait", action="store_true")
    p.add_argument("--run-id", help="resume waiting for a launched run")
    a = p.parse_args()
    cfg = json.loads((ROOT / "configs/pipeline.json").read_text(encoding="utf-8"))
    auto, out = cfg["autoscientist"], ROOT / "runs" / a.name
    out.mkdir(parents=True, exist_ok=True)
    c = client()
    if a.run_id:
        return finish(c, a.run_id, out)
    if bool(a.csv) == bool(a.dataset_id):
        sys.exit("give exactly one of --csv and --dataset-id")
    if (out / "launch.json").exists():
        sys.exit(f"{out / 'launch.json'} exists: use --run-id to resume, or a new --name")

    general = a.general_rows
    if general is None:
        if not a.csv:
            sys.exit("--general-rows is required with --dataset-id")
        rows, share = len(read_table(a.csv)), auto["general_rows_share"]
        general = round(rows * share / (1 - share))
    dataset_id = a.dataset_id or upload(c, a.csv, f"saltswap-{a.name}")
    args = {"dataset_id": dataset_id, "model": a.model or cfg["base_model"], "training_method": "instruction",
            "column_mapping": {"prompt": "original_prompt", "completion": "original_completion"},  # names after a raw upload
            "max_iterations": a.max_iterations or auto["max_iterations"], "target_win_rate": auto["target_win_rate"],
            "augmentation_domain_rows": a.domain_rows, "augmentation_general_rows": general,
            "idempotency_key": f"saltswap-{a.name}"}
    if a.hyperparams:
        args["hyperparams"] = a.hyperparams
    if a.warm_start:
        args["warm_start"] = {"hf_repo": a.warm_start}
    run = c.autoscientist.create(**args)
    (out / "launch.json").write_text(json.dumps({"run_id": run.id, "csv": a.csv, "args": args,
                                                 "run": run.to_dict()}, indent=2, default=str), encoding="utf-8")
    log("launch", kind="autoscientist", name=a.name, run_id=run.id, dataset_id=dataset_id, general_rows=general)
    print("Read the order summary in the web app and log its cost in runs/credit_ledger.jsonl.")
    if not a.no_wait:
        finish(c, run.id, out)


if __name__ == "__main__":
    main()
