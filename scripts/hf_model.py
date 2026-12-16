"""Load the base model, with or without an adapter, for scripts 06 and 10 and the live demo."""


def load(base, adapter=None):
    import torch
    from transformers import AutoTokenizer
    try:
        from transformers import AutoModelForMultimodalLM as Auto  # the class on the model page
    except ImportError:
        from transformers import AutoModelForImageTextToText as Auto
    dtype = torch.float16 if torch.cuda.is_available() else torch.float32
    tok = AutoTokenizer.from_pretrained(base, padding_side="left")
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    model = Auto.from_pretrained(base, dtype=dtype, device_map="auto")
    if adapter:
        model = attach(model, adapter)
    return tok, model.eval()


def attach(model, adapter):
    """PEFT skips weights whose names do not match with only a warning, which would leave the base
    model answering under the adapter's name. Compare names and fail instead."""
    from pathlib import Path

    from huggingface_hub import snapshot_download
    from peft import PeftModel
    from peft.utils import get_peft_model_state_dict
    from safetensors import safe_open
    folder = Path(adapter) if Path(adapter).exists() else Path(snapshot_download(adapter))
    peft_model = PeftModel.from_pretrained(model, str(folder))
    with safe_open(str(folder / "adapter_model.safetensors"), "pt") as f:
        want = set(f.keys())
    have = set(get_peft_model_state_dict(peft_model))
    if want != have:
        raise SystemExit(f"adapter weights do not line up with the base: {len(want - have)} not loaded, "
                         f"{len(have - want)} left untrained, for example {sorted(want - have)[:2]}")
    return peft_model


def generate(tok, model, chats, max_new_tokens=256):
    import torch
    texts = [tok.apply_chat_template(c, tokenize=False, add_generation_prompt=True, enable_thinking=False)
             for c in chats]
    batch = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
    with torch.inference_mode():
        out = model.generate(**batch, max_new_tokens=max_new_tokens, do_sample=False,
                             pad_token_id=tok.pad_token_id)
    return tok.batch_decode(out[:, batch["input_ids"].shape[1]:], skip_special_tokens=True)
