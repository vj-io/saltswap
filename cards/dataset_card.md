---
license: cc-by-sa-4.0
language: [en, hi]
task_categories: [text-generation]
tags: [india, medicines, structured-output, synthetic, benchmark]
configs:
- config_name: train
  data_files: train/train_gated.jsonl
- config_name: seeds
  data_files: train/seeds_train.jsonl
- config_name: saltbench
  data_files:
  - split: validation
    path: saltbench/dev.jsonl
  - split: test
    path: saltbench/test_frozen.jsonl
---

# SaltSwap-Instruct and SaltBench

Training data and a frozen benchmark for reading Indian medicine text into an exact composition that code can check.

| Folder | Contents |
|---|---|
| `train/` | `train_gated.jsonl`, `seeds_train.jsonl` (3,000 rows), `gate_report.json`, `manifest.json` |
| `saltbench/` | `test_frozen.jsonl` (600 rows), `dev.jsonl` (300 rows), predictions of every system in the model card |

Code, scorer and rules baseline: [github.com/vj-io/saltswap](https://github.com/vj-io/saltswap).
Model: [webov/saltswap-4b](https://huggingface.co/webov/saltswap-4b).

**SaltBench is a public test set. Do not train on it.**

## Row format

```json
{"id":"…","task":"strip|rx","prompt":"…","completion":"{…schema v1…}",
 "meta":{"kind":"…","lang":"…","noise":"…","slice":"…","origin":"seed|seeded|expanded"}}
```

## How it was built

1. A knowledge base was parsed from two public lists: 240,814 branded products and 1,580 Jan Aushadhi products after
   filtering. Each product has a match key of salts, strengths, form and release class.
2. A generator wrote prompts (label text, prescription shorthand, print damage, Hindi and Hinglish phrasing) and took
   every label from the knowledge base.
3. Adaptive Data rephrased, translated and expanded the training rows.
4. A gate kept a returned row only when code could derive its label again. Invented rows about a held-out composition,
   or a held-out brand family named on the first label line, were dropped.
   [FILL gate counts]
5. [FILL Visualize finding]
6. The benchmark comes straight from the generator, on products held out by a hash of the composition (10%) and of the
   brand family (15%). It never passed through Adaptive Data or the gate.

## Composition

| | Train seeds | Dev | Test |
|---|---|---|---|
| Rows | 3,000 | 300 | 600 |
| Strip labels / prescription lines | 1,317 / 1,683 | 126 / 174 | 255 / 345 |
| Answer due / refusal or clarification due | 2,270 / 730 | 226 / 74 | 463 / 137 |
| English / Hindi-mixed / Hinglish | 1,719 / 755 / 526 | 167 / 80 / 53 | 344 / 140 / 116 |
| Unseen composition / unseen brand / no product | – | 103 / 169 / 28 | 239 / 325 / 36 |

## Sources and licence

- [A-Z Medicine Dataset of India](https://www.kaggle.com/datasets/shudhanshusingh/az-medicine-dataset-of-india),
  CC BY-SA 4.0, downloaded 2026-12-16.
- Product and MRP list of PMBJP (Jan Aushadhi), [janaushadhi.gov.in](https://janaushadhi.gov.in), downloaded 2026-12-16.

Released under CC BY-SA 4.0. Brand names appear as product data. Not affiliated with any manufacturer or with PMBJP.

## Limitations

- Label text is generated. A label carries a real brand name with the composition the public list gives. That list stops
  at two ingredients, so a generated label can differ from the real product. Do not use rows as product information.
- Gated expanded rows lean towards text that a rules parser can read.
- Coating is not recorded for brands. Liquids assume a 5 ml basis when the source gives none.
- No personal data and no real prescriptions.
