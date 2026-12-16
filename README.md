# SaltSwap

The same medicine is sold under many names at very different prices. The hard part is reading what a strip or a
prescription line actually says.

SaltSwap is a small open model (a LoRA for Qwen3.5-4B) that reads messy Indian medicine text and returns the exact
composition as JSON, or declines. A ledger in plain code then looks for the same composition on the Jan Aushadhi list.
The model never states a price.

> Information only, not medical advice. Check with your doctor or pharmacist before changing any medicine. Prices come
> from public lists dated 2026-12-16 and may have changed.

**Links:** model [Hugging Face](https://huggingface.co/webov/saltswap-4b) · [Kaggle](https://www.kaggle.com/models/vaibhav2105/saltswap-4b) ·
data and benchmark [Hugging Face](https://huggingface.co/datasets/webov/saltswap-instruct) ·
[reproduction notebook](https://www.kaggle.com/code/vaibhav2105/saltswap-reproduce) ·
[86-second film](https://github.com/vj-io/saltswap/releases/tag/v1.0)

## Results

Frozen test set, 600 rows from brands and compositions held out of training. Percent with Wilson 95% intervals.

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

Safe accuracy: the decision is right and, when an answer is due, the composition is exactly right. Unsafe error: the
model named a composition when it was wrong or should have declined.

**Where plain code is better.** On prescription lines the rules score 97.1% and the model 94.2% (difference 2.9 points, interval
0.0 to 5.8), and the model makes more confident mistakes there (17 of 345 rows against 3). On strip labels the model scores
96.9% and the rules 71.8%. Use the rules reader in the code repository for prescription lines and the model for labels. The
practice set had pointed the other way on prescription lines, so no combined system was planned or scored.

## How it works

```
label or prescription line ──► SaltSwap-4B ──► {"decision": "resolved", "salts": [...], "form": ...}
                                                     │  or a refusal with a reason
                                                     ▼
                                  ledger (code): exact match on salt, strength, form and release
                                                     │
                                                     ▼
                              Jan Aushadhi product and price, or the reason there is no match
```

1. `saltswap/kb.py` parses two public lists into one knowledge base with an exact match key.
2. `saltswap/seeds.py` writes prompts from it. Labels are exact by construction. Test brands and compositions never
   appear in training.
3. Adaptive Data rewords the training rows and translates part of them into Hindi, Tamil and Bangla.
4. `saltswap/gate.py` keeps a returned row only when its facts survived, and puts the known answer back.
5. AutoScientist trains three models: on our own rows alone, with the gated rows added, and with the ungated rows added.
   The dev set picks the release with `scripts/08_score.py`. It picked the first: **the released model contains no
   Adaptive Data rows.**

## Reproduce

```bash
pip install -r requirements.txt
pytest -q
make smoke            # the whole pipeline on invented fixture data
```

The notebook scores the published prediction files on a CPU, or makes them again on a GPU. It gives every column except
"Same generic", which needs the knowledge base.
To rebuild the knowledge base, download the two source files named in `NOTES.md` into `data/raw/` and run `make kb`.

## Adaption tools and credits

| Tool | Use | Credits |
|---|---|---|
| Adaptive Data | Trial, 429 rows back | 5 |
| Adaptive Data | Main run on 3,000 seeds, 4,908 rows back, 2,759 kept by the gate | 48 |
| Visualize | Charts before and after adaptation, for the trial and the main run | 0 |
| AutoScientist | Three runs on Qwen3.5-4B: gated rows, seeds only, ungated rows | 0 (challenge voucher, list price 150 each) |

Every quote and spend is in `runs/credit_ledger.jsonl`.

What Visualize changed: its charts showed the quality score falling from 9.0 to 6.8 after adaptation, while the enhanced
answers still chose the same medicine in more than nine of ten evaluated cases. So we took wording and language from
Adaptive Data and put our own known answer back in every kept row.

![Quality score before and after adaptation](docs/visualize/main_quality_before_after.jpg)
![Grade, percentile and medicine choice by language](docs/visualize/main_grade_percentile_choice_top.jpg)
![Medicine choice consistency by language](docs/visualize/main_choice_consistency_by_language.jpg)

## Limits

- Label text in training and test is generated from product lists. Real strips and prescriptions vary more.
- Languages measured: English, Hinglish and Hindi-mixed.
- The brand source lists at most two ingredients per product. The ledger refuses a match when a brand may hold a third.
- Coating is read from labels but not used for matching.
- The prescription task needs candidate products from a retriever (`saltswap/retrieve.py`).
- Not reviewed by a pharmacist. Not for clinical use.

## Licence and sources

Code: Apache-2.0. Data: CC BY-SA 4.0, derived from the
[A-Z Medicine Dataset of India](https://www.kaggle.com/datasets/shudhanshusingh/az-medicine-dataset-of-india)
(CC BY-SA 4.0) and the product and MRP list on [janaushadhi.gov.in](https://janaushadhi.gov.in), both downloaded
2026-12-16. Neither source file is included here. The Jan Aushadhi
[copyright page](https://janaushadhi.gov.in/copyright) asks for permission by email before its material is reproduced, so
download the list from the site yourself to build the knowledge base. Brand names appear as product data. Not affiliated with any manufacturer, with PMBJP, or with any pharmacy.
