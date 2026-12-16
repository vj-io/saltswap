"""Shared by scripts 03 and 05: client, upload, and the credit ledger every event is logged to."""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "runs" / "credit_ledger.jsonl"


def load_env():
    """Read repo/.env (git-ignored) without overriding the environment."""
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip().removeprefix("export ").strip(), v.strip().strip("'\""))


def client():
    load_env()
    if not os.environ.get("ADAPTION_API_KEY"):
        raise SystemExit("ADAPTION_API_KEY is not set (environment or repo/.env)")
    from adaption import Adaption
    return Adaption()


def log(event, **fields):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    row = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "event": event, **fields}
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
    print(json.dumps(row, ensure_ascii=False, default=str))


def upload(c, csv, name):
    """Raw upload with the prompt / completion mapping; returns the id once rows are ingested."""
    up = c.datasets.upload_file(str(csv), name=name, processing_mode="raw",
                                column_mapping={"prompt": "prompt", "completion": "completion"})
    log("upload", dataset_id=up.dataset_id, file=str(csv), name=name)
    for _ in range(120):
        st = c.datasets.get_status(up.dataset_id)
        if st.status == "failed":
            raise SystemExit(f"ingestion failed: {st.error_data}")
        if st.row_count:
            log("ingested", dataset_id=up.dataset_id, rows=st.row_count)
            return up.dataset_id
        time.sleep(5)
    raise SystemExit(f"dataset {up.dataset_id} was not ingested in 10 minutes")
