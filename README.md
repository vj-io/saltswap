# SaltSwap

The same medicine is sold under many names at very different prices. The hard part is reading what a strip or a
prescription line actually says.

SaltSwap is a small open model (a LoRA for Qwen3.5-4B) that reads messy Indian medicine text and returns the exact
composition as JSON, or declines. Code checks hold the answer against the text. A ledger in plain code then looks for
the same composition on the Jan Aushadhi list. The model never states a price.

> Information only, not medical advice. Check with your doctor or pharmacist before changing any medicine. Prices come
> from public lists dated 2026-12-16 and may have changed.

**Links:** model [Hugging Face](https://huggingface.co/webov/saltswap-4b) · [Kaggle](https://www.kaggle.com/models/vaibhav2105/saltswap-4b) ·
data and benchmark [Hugging Face](https://huggingface.co/datasets/webov/saltswap-instruct) ·
[reproduction notebook](https://www.kaggle.com/code/vaibhav2105/saltswap-reproduce) ·
[film](https://github.com/vj-io/saltswap/releases/tag/v2.0)

## Results

### Largest final test (19 December 2026)

40,000 new generated rows about products held out of training, and 2,449 new rows that other language models wrote for
held-out products. No part of this system had seen either set. Both were locked before any system answered them and
scored once, with the released checks (this package). Percent with Wilson 95% intervals.

| Generated rows | Safe accuracy | Unsafe error | Rows wrong |
|---|---|---|---|
| **SaltSwap-4B + checks** | 99.97 [99.94, 99.98] | 0.02 [0.01, 0.04] | 14 of 40,000 |
| SaltSwap-4B, model alone | 99.42 [99.34, 99.49] | 0.35 [0.29, 0.41] | 233 of 40,000 |
| Rules + checks, no model | 96.37 [96.18, 96.55] | 0.45 [0.39, 0.52] | 1,452 of 40,000 |
| Rules alone | 88.14 [87.82, 88.46] | 4.96 [4.75, 5.17] | 4,742 of 40,000 |

| Outside rows | Safe accuracy | Unsafe error | Rows wrong |
|---|---|---|---|
| **SaltSwap-4B + checks** | 98.90 [98.40, 99.24] | 0.65 [0.40, 1.06] | 27 of 2,449 |
| SaltSwap-4B, model alone | 98.98 [98.50, 99.31] | 0.82 [0.53, 1.26] | 25 of 2,449 |
| Rules + checks, no model | 69.58 [67.73, 71.37] | 0.61 [0.37, 1.01] | 745 of 2,449 |
| Rules alone | 59.90 [57.95, 61.83] | 2.37 [1.84, 3.05] | 982 of 2,449 |

On the outside rows the model alone gets two more rows right than the model with checks; the checks still cut confident
wrong answers. A newer, unreleased version of the checks, the one planned for this test, was also scored on both sets: 99.98% on the generated rows and
98.73% on the outside rows. It is not released, because it gained nothing measurable and lost a little on the outside rows.
The reproduction notebook covers the 6,000-row test below.

### Earlier final test (17 December 2026)

Final test: 6,000 new generated rows about products held out of training; the composition is new as well in 2,374 of them. It was locked before any
system answered it, and scored once. Percent with Wilson 95% intervals.

| System | Safe accuracy | Unsafe error | Rows wrong |
|---|---|---|---|
| **SaltSwap-4B + checks** | 99.92 [99.81, 99.96] | 0.02 [0.00, 0.09] | 5 of 6,000 |
| SaltSwap-4B, model alone | 99.37 [99.13, 99.54] | 0.28 [0.18, 0.45] | 38 of 6,000 |
| Rules + checks, no model | 96.15 [95.63, 96.61] | 0.47 [0.32, 0.67] | 231 of 6,000 |
| Rules alone | 87.08 [86.21, 87.91] | 5.33 [4.79, 5.93] | 775 of 6,000 |

**This is the second final test.** The first one was scored with the previous version of the checks. Then the checks were changed on practice rows only, and new test rows were written and locked:

| First final test | Safe accuracy | Unsafe error | Rows wrong |
|---|---|---|---|
| Generated rows, previous checks | 99.88 [99.76, 99.94] | 0.05 [0.02, 0.15] | 7 of 6,000 |
| Generated rows, released checks | 99.88 [99.76, 99.94] | 0.05 [0.02, 0.15] | 7 of 6,000 |
| Generated rows, model alone | 99.35 [99.11, 99.52] | 0.23 [0.14, 0.39] | 39 of 6,000 |
| Outside rows, previous checks | 98.75 [98.22, 99.13] | 0.77 [0.49, 1.22] | 29 of 2,327 |
| Outside rows, released checks | 98.75 [98.22, 99.13] | 0.77 [0.49, 1.22] | 29 of 2,327 |
| Outside rows, model alone | 98.45 [97.87, 98.88] | 1.12 [0.76, 1.63] | 36 of 2,327 |

On the final test the new checks are no better than the previous ones: 5 and 5 generated rows wrong, 19 and 18 outside rows wrong.

The first 1,500 rows of that first final test were also given to the first version and to the base model:

| System | Safe accuracy | Unsafe error | Rows wrong |
|---|---|---|---|
| SaltSwap-4B, model alone | 99.20 [98.61, 99.54] | 0.27 [0.10, 0.68] | 12 of 1,500 |
| First version, model alone | 95.40 [94.22, 96.35] | 3.33 [2.54, 4.37] | 69 of 1,500 |
| Qwen3.5-4B with six worked examples | 73.33 [71.04, 75.51] | 8.87 [7.53, 10.41] | 400 of 1,500 |

Safe accuracy: the decision is right and, when an answer is due, the composition is exactly right. Unsafe error: the
system named a composition when it was wrong or should have declined.

**Text our generator did not write.** Other language models wrote labels and lines for held-out products, and one more
model checked them. These rows were locked too, and scored once.

| System | Safe accuracy | Unsafe error | Rows wrong |
|---|---|---|---|
| **SaltSwap-4B + checks** | 99.18 [98.72, 99.47] | 0.48 [0.27, 0.85] | 19 of 2,308 |
| SaltSwap-4B, model alone | 98.79 [98.25, 99.16] | 0.95 [0.63, 1.44] | 28 of 2,308 |
| Rules + checks, no model | 68.11 [66.18, 69.98] | 0.91 [0.60, 1.39] | 736 of 2,308 |
| Rules alone | 57.97 [55.95, 59.97] | 3.03 [2.41, 3.81] | 970 of 2,308 |

**What to make of it**

- "Model alone" is the adapter. "Model + checks" is the adapter with `saltswap/checked.py` around it. Use it with the checks.
- On prescription lines the checks apply the same matching rule that wrote the answers of the generated test. There the score
  shows that the rule is applied without a mistake, not that every doctor's writing is read. The second table is the fairer one.
- The first version of this model scored 95.3% on an earlier 600-row test. That test and all its results stay in the data repository.

## How it works

```
label or prescription line ──► SaltSwap-4B ──► {"decision": "resolved", "salts": [...], "form": ...}
                                                     │  or a refusal with a reason
                                                     ▼
                                  checks (code): the answer against the printed text and the ingredient list
                                                     ▼
                                  ledger (code): exact match on salt, strength, form and release
                                                     │
                                                     ▼
                              Jan Aushadhi product and price, or the reason there is no match
```

1. `saltswap/kb.py` parses two public lists into one knowledge base with an exact match key.
2. `saltswap/seeds.py` writes prompts from it. Every answer is known before its question is written. No test
   product appears in training, and part of the compositions is held out too.
3. Adaptive Data rewords training rows and translates part of them.
4. `saltswap/gate.py` keeps a returned row only when its facts survived, and puts the known answer back.
5. `scripts/20_other_writers.py` has other models write labels and lines, so that training and test do not share one style.
6. AutoScientist trains the versions. Practice rows pick the release with `scripts/08_score.py`, by a rule written down first.
7. `saltswap/checked.py` holds the model's answer against the text.

## Versions trained

| Run | What changed | Practice rows safe, model alone | with checks |
|---|---|---|---|
| B | 3,000 rows of our generator, the platform's default settings (first version) | 95.62% of 2,124 | 99.48% |
| A | the same plus 2,511 rows from Adaptive Data that passed the gate | 92.96% of 1,747 | 98.97% |
| C | the same plus 4,413 rows from Adaptive Data, no gate | 2.83% of 247 | 72.47% |
| D | 16,000 new rows of our generator; from here rank 64 and learning rate 0.0002 | 96.22% of 1,747 | 99.48% |
| E | D plus 2,512 gated Adaptive Data rows | 97.93% of 2,124 | 99.86% |
| H | 49,000 rows of our generator | 98.57% of 1,747 | 99.71% |
| K | 67,438 rows: generator and gated Adaptive Data rows | 98.56% of 2,987 | 99.90% |
| L | K plus 99,893 more generator rows | 99.01% of 2,124 | 99.91% |
| N (released) | 88,994 rows: K's kinds plus rows written by other language models | 99.30% of 2,987 | 99.93% |
| P | 104,103 rows: more rows of every kind | 99.20% of 2,987 | 99.90% |
| Q | 109,655 rows: all outside rows so far, each given twice | 99.23% of 2,987 | 99.90% |
| S | Q's rows, half the learning rate, four epochs | 99.16% of 2,987 | 99.87% |
| T | R's rows, half the learning rate, four epochs | 98.99% of 1,487 | 99.80% |
| R | 123,455 rows: outside rows of nine writers, each given twice | 99.16% of 2,987 | 99.77% |

Practice rows: 1,500 generated rows, 247 reworded rows and 1,240 rows of other writers (377 and 863), all about products held out of training; early runs saw only a part of them.
The release was chosen by a rule written before the last runs: fewest wrong rows with the checks, then the highest score of the model alone. The checks were shaped on these rows, so the practice figures flatter them; the tests above do not.
The last column was measured with the previous version of the checks.
AutoScientist's own win rate was never used to choose.

## Reproduce

```bash
pip install -r requirements.txt
pytest -q
make smoke            # the whole pipeline on invented fixture data
```

The notebook scores the published prediction files on a CPU, or makes them again on a GPU. To rebuild the knowledge base,
download the two source files named in `NOTES.md` into `data/raw/` and run `make kb`.

## Adaption tools and credits

| Tool | Credits, first account | Credits, second account |
|---|---|---|
| Adaptive Data | 770 | 103 |
| Hosted models | 14 | 8 |
| AutoScientist, 14 runs | 0 (voucher; list price 150 each) | at most 150 each (list price; the API gives no quote) |
| Visualize | 0 | 0 |

Two accounts were used; the organisers gave the second one.

Every quote and spend is in `runs/credit_ledger.jsonl`.

What Visualize changed: in the first round its charts showed the quality score falling from 9.0 to 6.8 after adaptation, while the enhanced
answers still chose the same medicine in more than nine of ten evaluated cases. So we take wording and language from
Adaptive Data and put our own known answer back in every kept row.

![Quality score before and after adaptation](docs/visualize/main_quality_before_after.jpg)
![Grade, percentile and medicine choice by language](docs/visualize/main_grade_percentile_choice_top.jpg)
![Medicine choice consistency by language](docs/visualize/main_choice_consistency_by_language.jpg)

## Limits

- No photo of a real strip and no real prescription was tested. All text is generated, by our code or by language models.
- Languages measured: English, Hinglish and Hindi-mixed.
- The checks know the ingredient names on the two public lists. A name outside them is kept as the model read it.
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
