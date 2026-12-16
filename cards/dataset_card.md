---
license: cc-by-sa-4.0
language: [en, hi, bn, ta]
task_categories: [text-generation]
tags: [india, medicines, structured-output, synthetic, benchmark]
configs:
- config_name: train
  data_files: train/train_gated.jsonl
- config_name: seeds
  data_files: train/seeds_train.jsonl
- config_name: reworded
  data_files:
  - split: test
    path: checks/reworded.jsonl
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
| `checks/` | `reworded.jsonl` (247 rows): known products under new wording and in other languages |
| `saltbench/` | `test_frozen.jsonl` (600 rows), `dev.jsonl` (300 rows), predictions of every system in the model card |

Code, scorer and rules baseline: [github.com/vj-io/saltswap](https://github.com/vj-io/saltswap).
Model: [webov/saltswap-4b](https://huggingface.co/webov/saltswap-4b).

**SaltBench is a public test set. Do not train on it.**

## Row format

```json
{"id":"…","task":"strip|rx","prompt":"…","completion":"{…schema v1…}",
 "meta":{"kind":"…","lang":"…","noise":"…","slice":"…","origin":"seed|seeded"}}
```

## How it was built

1. A knowledge base was parsed from two public lists: 240,814 branded products and 1,580 Jan Aushadhi products after
   filtering. Each product has a match key of salts, strengths, form and release class.
2. A generator wrote prompts (label text, prescription shorthand, print damage, Hindi and Hinglish phrasing) and took
   every label from the knowledge base.
3. Adaptive Data reworded the 3,000 training rows and translated part of them into Hindi, Tamil and Bangla: 4,908 rows
   came back.
4. A gate kept a returned row only when its label text, numbers and candidate list had survived, so the known answer
   still held. 2,759 of 4,908 rows passed (56.2%). Dropped: 1,325 without the task header, 725 with a changed candidate
   list, 59 without the prescription line, 36 with a lost number, 4 without the label text. In 2,605 of the kept rows
   the returned answer was replaced by the known one.
5. The platform's charts showed its quality score falling from 9.0 to 6.8 after adaptation, while most returned answers
   still named the same medicine. Our own check agrees: the medicine usually survived and the answer format did not (234
   of 4,908 returned answers match in our format). So Adaptive Data was used for the wording of a request and its
   language, never for the answer.
6. The benchmark comes straight from the generator, on products held out by a hash of the composition (10%) and of the
   brand family (15%). It never passed through Adaptive Data or the gate.

## Composition

| | Train, gated | Train seeds | Dev | Test |
|---|---|---|---|---|
| Rows | 5,511 | 3,000 | 300 | 600 |
| Strip labels / prescription lines | 2,501 / 3,010 | 1,317 / 1,683 | 126 / 174 | 255 / 345 |
| Answer due / refusal or clarification due | 4,200 / 1,311 | 2,270 / 730 | 226 / 74 | 463 / 137 |
| English / Hindi-mixed / Hinglish source text | 3,146 / 1,407 / 958 | 1,719 / 755 / 526 | 167 / 80 / 53 | 344 / 140 / 116 |
| Unseen composition / unseen brand / no product | – | – | 103 / 169 / 28 | 239 / 325 / 36 |

The gated training file holds 2,999 seeds (one prompt occurred twice) and 2,512 reworded or translated rows. A further
247 gated rows, from every tenth seed, are kept apart to test new wording and are in no training file. The released model
[webov/saltswap-4b](https://huggingface.co/webov/saltswap-4b) was trained on `seeds_train.jsonl` alone, which scored best on
the practice set. Its card compares the three runs.

## Sources and licence

- [A-Z Medicine Dataset of India](https://www.kaggle.com/datasets/shudhanshusingh/az-medicine-dataset-of-india),
  CC BY-SA 4.0, downloaded 2026-12-16.
- Product and MRP list of PMBJP (Jan Aushadhi), [janaushadhi.gov.in](https://janaushadhi.gov.in), downloaded 2026-12-16.
  The list itself is not included. 309 of the 3,000 training rows and 36 of the 300 practice rows describe a composition
  that came from it. Its [copyright page](https://janaushadhi.gov.in/copyright) asks for permission by email before its
  material is reproduced, and for the source to be acknowledged. Check that page before you reuse the list.

Released under CC BY-SA 4.0. Brand names appear as product data. Not affiliated with any manufacturer or with PMBJP.

## Limitations

- Label text is generated. A label carries a real brand name with the composition the public list gives. That list stops
  at two ingredients, so a generated label can differ from the real product. Do not use rows as product information.
- Coating is not recorded for brands. Liquids assume a 5 ml basis when the source gives none.
- No personal data and no real prescriptions.
