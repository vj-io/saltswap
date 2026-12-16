---
base_model: Qwen/Qwen3.5-4B
library_name: peft
license: apache-2.0
language: [en, hi]
tags: [lora, india, medicines, information-extraction, structured-output, adaption, autoscientist]
datasets: [webov/saltswap-instruct]
---

# SaltSwap-4B

A LoRA adapter for `Qwen/Qwen3.5-4B` that reads Indian medicine text (strip labels and prescription lines, in English,
Hinglish and Hindi-mixed text) and returns the exact composition as one JSON object, or declines.

It does not output prices, product codes or advice. A separate ledger in plain code uses the composition to find the
same medicine on the Jan Aushadhi list.

**Information only, not medical advice.**

- Code: [github.com/vj-io/saltswap](https://github.com/vj-io/saltswap)
- Data and benchmark: [webov/saltswap-instruct](https://huggingface.co/datasets/webov/saltswap-instruct)
- Reproduction notebook: [Kaggle](https://www.kaggle.com/code/vaibhav2105/saltswap-reproduce)
- Built for the Adaptive Intelligence Challenge with Adaptive Data, AutoScientist and Visualize.

## Use

```python
import torch
from peft import PeftModel
from transformers import AutoModelForMultimodalLM, AutoTokenizer

base = "Qwen/Qwen3.5-4B"
tok = AutoTokenizer.from_pretrained(base)
model = AutoModelForMultimodalLM.from_pretrained(base, dtype=torch.float16, device_map="auto")
model = PeftModel.from_pretrained(model, "webov/saltswap-4b").eval()

prompt = """[SaltSwap v1 | task=strip]
Read the medicine label text. Return one JSON object with the exact composition. If it cannot be read reliably, refuse.
TEXT:
<<<
Each film coated tablet contains: Telmisartan IP 40 mg. Excipients q.s.
>>>"""
text = tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                               add_generation_prompt=True, enable_thinking=False)
ids = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)
out = model.generate(**ids, max_new_tokens=256, do_sample=False)
print(tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True))
```

Use the exact prompt formats and check the output before using it. Both are in the code repository
(`saltswap/prompts.py`, `saltswap/schema.py`).

## Output

```json
{"decision":"resolved","reason":null,"candidate_id":null,
 "salts":[{"name":"telmisartan","strength":40,"unit":"mg"}],
 "form":"tablet","release":"plain","per":null,"sig":null}
```

`decision` is `resolved`, `needs_clarification` (`ambiguous_product`) or `refuse` (`no_candidate_match`,
`not_a_medicine`, `unreadable`, `composition_incomplete`).

## Results

Frozen test set: 600 rows from brands and compositions held out of training. Greedy decoding. Percent with Wilson 95%
intervals.

[PASTE results_table.md HERE]

[FILL differences]

**Safe accuracy**: the decision is right and, when an answer is due, the composition and the candidate are exactly right.
**Unsafe error**: the model named a composition when it was wrong or should have declined.

## Training data

3,000 generated rows: 1,317 strip labels and 1,683 prescription lines, in English, Hindi-mixed and Hinglish text. 2,270
have an answer, 730 call for a refusal or a question back. Every label comes from the public product lists the prompt
was written from. The same generator wrote the training and the test rows.

**No Adaptive Data rows are in this model.** They were tried in two other runs and scored lower on the practice set, so the
rule written down before scoring picked this one. Those rows are published in the dataset.

## How Adaption was used

- **AutoScientist** trained three versions from the same start recipe. This one ran 3 iterations and ended at rank 64,
  alpha 128, learning rate 2e-4, 3 epochs.
- **Adaptive Data** reworded the 3,000 rows and translated part of them into Hindi, Tamil and Bangla: 4,908 rows came
  back, 2,759 passed the gate. A kept row gets its known answer back.
- **Visualize** showed the quality score falling from 9.0 to 6.8 after adaptation while the medicine choice mostly held.
  That is why only wording and language were taken from the platform.

| Trained on | Practice set, 300 rows | Reworded requests, 247 rows | Platform win rate |
|---|---|---|---|
| Own rows only (this model) | 98.0 [95.7, 99.1] | 94.3 [90.7, 96.6] | 56.6 |
| Own rows + gated rows | 96.0 [93.1, 97.7] | 94.3 [90.7, 96.6] | 43.1 |
| Own rows + the same rows, ungated | 95.3 [92.3, 97.2] | 2.8 [1.4, 5.7] | 56.6 |

Safe accuracy in percent with Wilson 95% intervals. What this shows:

- The added rows did not raise the score. The three runs ended on different recipes and iteration counts, so this is not
  proof about the data alone.
- Training on the platform's free-form answers broke the output format as soon as a request was worded differently.
  Putting the known answer back prevented that. On the fixed wording the gate made no measurable difference.
- The reworded requests cover products from the training rows. They test wording and language, not new medicines.
- The platform's win rate did not track these scores. Each is measured on its own run's data.

## Limitations

- Label text in training and test is generated from product lists. Real strips and prescriptions vary more.
- Languages measured: English, Hinglish and Hindi-mixed. Other languages are unmeasured.
- The brand source lists at most two ingredients per product, so generated labels of three-salt brands can be incomplete.
- Coating is read from labels but not used for matching.
- Prices used by the ledger date from 2026-12-16 lists and are indicative.
- The prescription task needs candidate products supplied by a retriever.
- Not reviewed by a pharmacist. Not for clinical use.

## Versions

Prompt 1, schema 1, normaliser 1.1.0, generator 1.2.1.
Test set SHA-256 `8057066badb22beb4f1a07ea4039d535b1b3a8d66e3ad5d13c5a15bc8c629845`.

## Licence and credits

Adapter: Apache-2.0. Base model: Qwen3.5-4B, Apache-2.0. Training data: CC BY-SA 4.0. Not affiliated with any
manufacturer, with PMBJP, or with any pharmacy.
