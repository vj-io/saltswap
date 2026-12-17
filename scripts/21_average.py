"""Average several LoRA adapters of one base and one setting: the mean of their weight changes, cut back to --rank by SVD."""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np
from safetensors.numpy import load_file, save_file


def mean_lora(pairs, rank):
    """pairs: [(A, B)], each change is B @ A. Returns A, B of the mean change at the rank, and the share of it that is kept."""
    a = np.concatenate([x for x, _ in pairs]).astype(np.float64)
    b = np.concatenate([y for _, y in pairs], axis=1).astype(np.float64) / len(pairs)
    qa, ra = np.linalg.qr(a.T)
    qb, rb = np.linalg.qr(b)
    u, s, vt = np.linalg.svd(rb @ ra.T)
    k = min(rank, len(s))
    root = np.sqrt(s[:k])
    return (root[:, None] * (vt[:k] @ qa.T)).astype(np.float32), ((qb @ u[:, :k]) * root).astype(np.float32), float((s[:k] ** 2).sum() / (s ** 2).sum())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adapters", nargs="+", required=True)
    p.add_argument("--rank", type=int, default=64)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    configs = [json.loads((Path(d) / "adapter_config.json").read_text(encoding="utf-8")) for d in a.adapters]
    same = {(c["r"], c["lora_alpha"], c["base_model_name_or_path"], bool(c.get("use_rslora"))) for c in configs}
    assert len(same) == 1 and not configs[0].get("use_rslora"), f"the adapters differ: {same}"
    weights = [load_file(Path(d) / "adapter_model.safetensors") for d in a.adapters]
    assert all(w.keys() == weights[0].keys() for w in weights)
    out, kept = {}, []
    for key in weights[0]:
        if key.endswith("lora_A.weight"):
            other = key.replace("lora_A", "lora_B")
            out[key], out[other], share = mean_lora([(w[key], w[other]) for w in weights], a.rank)
            kept.append(share)
    assert out.keys() == weights[0].keys(), "a weight is neither lora_A nor lora_B"
    conf = {**configs[0], "r": a.rank, "lora_alpha": configs[0]["lora_alpha"] * a.rank / configs[0]["r"]}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(a.adapters[0]) / "adapter_config.json", Path(a.out) / "adapter_config.json")
    (Path(a.out) / "adapter_config.json").write_text(json.dumps(conf, indent=2), encoding="utf-8")
    save_file({k: np.ascontiguousarray(v) for k, v in out.items()}, Path(a.out) / "adapter_model.safetensors", metadata={"format": "pt"})
    print(len(kept), f"weights averaged over {len(weights)} adapters; share of the change kept at rank {a.rank}: lowest {min(kept):.4f}, mean {sum(kept) / len(kept):.4f}")


if __name__ == "__main__":
    main()
