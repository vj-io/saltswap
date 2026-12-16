"""Can a stranger load this adapter on the public base and get a valid answer?"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.normalize import canon_salt  # noqa: E402
from saltswap.prompts import strip_prompt  # noqa: E402
from saltswap.schema import extract_json, validate  # noqa: E402

PROMPT = strip_prompt("Each film coated tablet contains: Paracetamol IP 650 mg\nStore below 30°C.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adapter", required=True, help="unpacked checkpoint folder")
    p.add_argument("--base", default="Qwen/Qwen3.5-4B")
    p.add_argument("--fix", action="store_true", help="rewrite the base name in adapter_config.json")
    p.add_argument("--load", action="store_true", help="load with PEFT and answer one prompt")
    a = p.parse_args()
    folder = Path(a.adapter)
    cfg_path = folder / "adapter_config.json"
    if not cfg_path.exists():
        full = sorted(x.name for x in folder.glob("*.safetensors"))
        sys.exit(f"FAIL: no adapter_config.json in {folder} (weights: {full}). If these are full weights, "
                 "publish as a full model repo and say so in the card.")
    if not (folder / "adapter_model.safetensors").exists():
        sys.exit("FAIL: adapter_model.safetensors is missing")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    named = cfg.get("base_model_name_or_path")
    if named != a.base:
        if not a.fix:
            sys.exit(f"FAIL: adapter names base {named!r}, not {a.base!r}; rerun with --fix")
        cfg["base_model_name_or_path"] = a.base
        cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        print(f"fixed base name: {named!r} -> {a.base!r}. Run --load to prove the weights fit it.")
    if a.load:
        from hf_model import generate, load
        text = generate(*load(a.base, str(folder)), [[{"role": "user", "content": PROMPT}]])[0]
        print("answer:", text)
        obj = extract_json(text)
        if obj is None or validate(obj):
            sys.exit(f"FAIL: answer is not schema-valid: {validate(obj)}")
        if [(canon_salt(s["name"]), s["strength"], s["unit"]) for s in obj["salts"]] != [("paracetamol", 650, "mg")]:
            sys.exit("FAIL: wrong composition for the check prompt")
    print("PASS" if a.load else "PASS (files only; not loaded)")


if __name__ == "__main__":
    main()
