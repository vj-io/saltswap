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

**Information only, not medical advice. Check with your doctor or pharmacist before changing any medicine. Prices come from public lists dated 2026-12-16 and may have changed.**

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

| System | Safe accuracy | Unsafe error | Schema valid | Exact composition | Right candidate | Refusal precision | Refusal recall | Same generic | Missing |
|---|---|---|---|---|---|---|---|---|---|
| rules | 86.3 [83.4, 88.9] | 6.5 [4.8, 8.8] | 98.7 [97.4, 99.3] | 84.7 [81.1, 87.7] | 98.8 [96.6, 99.6] | 80.7 [74.0, 86.1] | 94.9 [89.8, 97.5] | 79.1 [73.5, 83.9] | 0 |
| base_zero | 30.3 [26.8, 34.1] | 4.0 [2.7, 5.9] | 49.5 [45.5, 53.5] | 32.6 [28.5, 37.0] | 21.3 [16.8, 26.7] | 56.1 [47.3, 64.6] | 50.4 [42.1, 58.6] | 32.3 [26.7, 38.6] | 0 |
| base_few | 72.5 [68.8, 75.9] | 9.7 [7.6, 12.3] | 93.5 [91.2, 95.2] | 76.7 [72.6, 80.3] | 75.6 [70.0, 80.4] | 66.2 [58.3, 73.3] | 71.5 [63.5, 78.4] | 77.4 [71.7, 82.3] | 0 |
| saltswap_ungated | 92.7 [90.3, 94.5] | 5.5 [3.9, 7.6] | 99.8 [99.1, 100.0] | 94.6 [92.2, 96.3] | 97.7 [95.0, 98.9] | 95.3 [90.2, 97.9] | 89.8 [83.6, 93.8] | 94.5 [90.8, 96.7] | 0 |
| saltswap_gated | 93.2 [90.9, 94.9] | 3.8 [2.6, 5.7] | 99.8 [99.1, 100.0] | 93.3 [90.7, 95.2] | 94.2 [90.6, 96.4] | 88.3 [82.0, 92.5] | 93.4 [88.0, 96.5] | 91.9 [87.7, 94.8] | 0 |
| saltswap | 95.3 [93.3, 96.8] | 4.0 [2.7, 5.9] | 100.0 [99.4, 100.0] | 95.7 [93.4, 97.2] | 97.3 [94.5, 98.7] | 97.0 [92.6, 98.8] | 94.9 [89.8, 97.5] | 96.6 [93.4, 98.3] | 0 |

`saltswap` is the released model. `saltswap_gated` and `saltswap_ungated` add Adaptive Data rows with and without the gate.
`base_zero` is the base model given the output format, `base_few` the base model given six solved examples, `rules` plain code.

Difference from `saltswap` in points, with paired bootstrap 95% intervals:

| System | Safe accuracy | Unsafe error |
|---|---|---|
| rules | -9.0 [-12.2, -5.8] | +2.5 [+0.2, +5.0] |
| base_zero | -65.0 [-68.8, -61.2] | +0.0 [-2.0, +2.0] |
| base_few | -22.8 [-26.5, -19.3] | +5.7 [+3.2, +8.2] |
| saltswap_ungated | -2.7 [-4.7, -0.8] | +1.5 [+0.0, +3.0] |
| saltswap_gated | -2.2 [-4.0, -0.5] | -0.2 [-1.3, +1.0] |

**Where plain code is better.** On prescription lines the rules score 97.1% and the model 94.2% (difference 2.9 points, interval
0.0 to 5.8), and the model makes more confident mistakes there (17 of 345 rows against 3). On strip labels the model scores
96.9% and the rules 71.8%. Use the rules reader in the code repository for prescription lines and the model for labels. The
practice set had pointed the other way on prescription lines, so no combined system was planned or scored.

**Safe accuracy**: the decision is right and, when an answer is due, the composition and the candidate are exactly right.
**Unsafe error**: the model named a composition when it was wrong or should have declined.
Schema valid: the JSON follows the schema. Exact composition and right candidate count only rows that have one. Refusal
precision and recall count refusals and questions back. Same generic: the ledger reaches the right Jan Aushadhi product.

Targets set before the build:

| Target | Result | Met |
|---|---|---|
| Safe accuracy at least 20 points above the base model with examples | +22.8 | yes |
| Unsafe error below 2% and below every baseline | 4.0%; below rules and the base model with examples, level with `base_zero`, which rarely gives a valid answer | **no** |
| Schema-valid output at least 99% | 100.0% | yes |
| Refusal recall at least 90% | 94.9% | yes |
| Above the rules on strip labels with medium print damage | +65.9 points (50.0 to 79.5), 44 rows | yes, on fewer than 50 rows |
| Adaptive Data rows improve on our own rows alone | -2.2 points (-4.0 to -0.5) | **no** |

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
  Putting the known answer back prevented that. On the fixed test wording the gate did
  not change safe accuracy measurably (+0.5 points, -1.2 to 2.2) and cut confident wrong answers by 1.7 points (0.3 to 3.0).
- The reworded requests cover products from the training rows. They test wording and language, not new medicines.
- The platform's win rate did not track these scores. Each is measured on its own run's data.

## Limitations

- About 1 answer in 25 is confidently wrong. Check every answer against the pack.
- Prescription lines: the plain-code rules reader is more accurate (see Results).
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
