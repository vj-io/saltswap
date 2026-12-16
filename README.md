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
[reproduction notebook](https://www.kaggle.com/code/vaibhav2105/saltswap-reproduce)

## Results

[PASTE results_table.md HERE]

Safe accuracy: the decision is right and, when an answer is due, the composition is exactly right. Unsafe error: the
model named a composition when it was wrong or should have declined.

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

The notebook scores the published prediction files on a CPU, or makes them again on a GPU.
To rebuild the knowledge base, download the two source files named in `NOTES.md` into `data/raw/` and run `make kb`.

## Adaption tools and credits

| Tool | Use | Credits |
|---|---|---|
| Adaptive Data | Trial, 429 rows back | 5 |
| Adaptive Data | Main run on 3,000 seeds, 4,908 rows back, 2,759 kept by the gate | 48 |
| Visualize | Charts before and after adaptation, for the trial and the main run | 0 |
| AutoScientist | Three runs on Qwen3.5-4B: gated rows, seeds only, ungated rows | 0 (challenge voucher, list price 150 each) |

Every quote and spend is in `runs/credit_ledger.jsonl`.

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
2026-12-16. Brand names appear as product data. Not affiliated with any manufacturer, with PMBJP, or with any pharmacy.
