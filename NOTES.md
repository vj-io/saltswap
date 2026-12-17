# Notes

## Deadline (T-001)

- Final submission closes **17 December 2026, 11:59 PM IST**. Read on the HackCulture "Manage" page and in the
  organiser's announcement of 16 December, on 16 December 2026 at about 21:00 IST.
- Judging 18-19 December, top 10 on 19 December, winners on 21 December.
- "Once submitted, Solutions cannot be modified." The form has a single Save button: treat Save as final.
- Required form fields: theme (one option, "Build, Customize & Release Your Model"), project title, idea,
  **LinkedIn post link**, Kaggle link, Hugging Face link. Optional: GitHub repository, X post, extra URL.
  docs/12 treats the LinkedIn post as optional. It is required, so it has to go up before submitting.

## Sources (T-010, T-011)

Both downloaded 16 December 2026 with the person's yes.

- `brands.csv`: "A-Z Medicine Dataset of India", kaggle.com/datasets/shudhanshusingh/az-medicine-dataset-of-india,
  CC BY-SA 4.0, 32.06 MB, 253,973 rows, SHA-256 f89c1cde…a2d7.
- `generics.csv`: Product & MRP List exported from janaushadhi.gov.in, 2,453 rows, SHA-256 b9e78622…fad3.

## Calibration (T-020)

Account balance before any run: 1,250 credits (Plans & Credits page, 16 December 2026). Trial on 16 December: 200 seed
rows, rephrasing on, Hindi, Tamil and Bangla at rate 0.2 each, 100 similar rows. Quoted 5 credits and 14 minutes; took
52 minutes (21:37 to 22:29 IST).

| Measure | Value | Decision |
|---|---|---|
| Credits per returned row | 5 for 429 rows, about 0.012 | Credits do not limit the main run; time does |
| Rephrased rows kept (path A) | 186 of 329 (rx 101 of 171, strip 85 of 158) | Keep rephrasing on both tasks |
| Answers still valid and equal to the seed's | 23 of 329 | The gate resets every label to the seed's |
| Expanded rows kept (path B) | 0 of 100 | No expansion in the main run |
| Does `id` survive? | Yes in an adapted set, no in a raw upload | Path A available |

Why expansion kept nothing: 66 lost the task header, 22 used another schema, 12 had no JSON. Many described US products.
docs/07 section 3 says not to loosen the gate but to cut expansion, so the main run has none.

Is the gate's own pass sound? In the 116 kept rows in the original language the prescription line or label text is
identical to the seed's in all but one, where a Hindi plural changed. `check_seeded` did not compare numbers on
prescription lines, so it now does (`numbers_lost`, test 17, seen failing on the old code). The trial had no such row.

Main run: launched 16 December 22:35 IST, dataset `fe9a289f-444c-48cc-b237-f2bae5032673`, 3,000 seeds, same options
without expansion, quoted 48 credits and 48 minutes, cap 480.

## Visualize finding (T-024)

Trial set, 16 December, charts in `docs/assets/visualize/` of the plan folder:

- **Finding.** The platform's own quality score fell from 10.0 (grade A) to 6.1 (grade C) after adaptation, percentile
  33.0 to 13.8. Its outcome chart shows answers moving from "not resolved" to "resolved" more often than the reverse in
  the original language, Bangla and Hindi. That chart is the platform's own reading of free-form answers; our strict
  check cannot confirm the direction, because 299 of the 329 returned answers have no `decision` field or no JSON.
- **Decision.** Use Adaptive Data for how a request is worded and in which language, never for the answer. Every answer
  is reset to the seed's, and expansion is off.

Main run, 17 December 00:15 IST, 3,000 seeds in, 4,908 rows out (3,000 reworded, 1,908 translated), 48 credits:

- **Platform charts.** Quality 9.0 (A) to 6.8 (C), percentile 33.0 to 15.3; answer quality down 46.1%, prompt quality down
  3.4% (measured by the platform on 100 rows). Its "medicine choice consistency" chart says more than nine in ten
  returned answers pick the same medicine in every language.
- **Our check of the same rows.** Both are true. Of 2,044 returned answers to resolved prescription lines, 1,646 name only
  the right candidate, 389 name several (mostly explanations that mention the others), 6 name only a wrong one, 3 name
  none. But 4,460 of 4,908 answers have no `decision` field, 54 no JSON, 155 break the schema, 5 are valid and
  different. Only 234 match the known answer in our format.
- **Reading.** Adaptation kept the medicine and lost the contract. This corrects the trial wording: it is format drift,
  not mostly wrong medicine.
- **Gate.** 2,759 of 4,908 rows kept (56.2%): task header missing 1,325, candidate list changed 725, line missing 59,
  numbers lost 36, text block missing 4. By language: original 1,657 of 3,000, Hindi 411, Tamil 338, Bangla 353 of 636
  each. 2,605 kept rows had their answer reset to the seed's. 247 kept rows of 179 seeds are set aside.
- Not done: the platform's charts on the gated set itself. It is a raw upload, so there is no before and after to score.

## Model choice (T-042)

Rule, written 16 December 22:39 IST before any trained model was scored:

1. Among A, B and C take the highest safe accuracy on dev. On a tie take the lower unsafe error.
2. Rules already score 96.0 on dev prescription lines. If they match or beat the chosen model there, also report a
   hybrid (rules on `rx`, model on `strip`) as its own system, as docs/08 section 6 asks.
   The fair comparison for that hybrid is the same hybrid with the untrained base model and six examples, which already
   reaches 92.0 [88.4, 94.6] on dev with 5.0 unsafe. Both are reported side by side.
3. Score the frozen test once per system after that. Nothing changes afterwards.

Approved by the person on 16 December: the 600 test rows may go to a private Kaggle dataset, only after the model is
chosen on dev, so that Kaggle's GPU can read them. Making them public needs a separate yes.

A, B and C differ by one thing each: B is the 3,000 seeds, A is the seeds plus the gated rows, C is the seeds plus the
same rows without the gate. docs/08 describes C as the raw output alone; the seeds are added so that A against C measures
the gate and nothing else.

Second measure, fixed 16 December 23:41 IST before A was trained: the gated, reworded rows of every tenth seed are set
aside (`--reworded-out`) and neither A nor C trains on them. They test new wording and Hindi, Tamil and Bangla
instructions only: their products are in the training seeds. They are reported apart and do not decide the choice.

Dev results so far (300 rows):

| System | Safe accuracy | Unsafe error |
|---|---|---|
| Rules | 86.7 [82.4, 90.1] | 6.3 [4.1, 9.7] |
| Base model, six examples | 76.7 [71.6, 81.1] | 7.0 [4.6, 10.5] |
| Rules on `rx`, base model on `strip` | 92.0 [88.4, 94.6] | 5.0 [3.1, 8.1] |
| B, seeds only | 98.0 [95.7, 99.1] | 1.7 [0.7, 3.8] |

B beats the rules on prescription lines too (98.3 against 96.0), so a hybrid does not help it (96.7).

98.0 looked too good, so the split was checked: no dev prompt is in training, none of the 91 unseen-composition answers
is in training, and none of the 145 unseen-brand rows shares a brand family with training. On the 36 rows whose salts
never occur together in training B gets 33 right. The limit that remains: one generator wrote both the training and the
dev labels, so this says little about photographs of real strips.

B's six misses: two shortened "glucosamine sulfate potassium chloride", one ignored "LA" in a brand name, two picked a
near brand instead of refusing, one refused a readable label.

Runs A and C launched 17 December 00:06 and 00:08 IST, 0 credits each (voucher, list price 150). A: 5,511 rows
(2,999 seeds + 2,512 gated). C: 7,413 rows (the same seeds + the same raw rows before the gate, held-out prompts
removed). Decision: 0 general rows in both, not the planned 30%. B had none, so the data is the only thing that differs.
The platform proposed other start recipes (A: 10 epochs, rank 64; C: Gemma 3 4B); both were set to the recipe B started
with: Qwen3.5-4B, 3 epochs, learning rate 1e-5, rank 32, alpha 64, warmup 0.03, weight decay 0.01. AutoScientist then
searches from there, so the final recipes can still differ.

Run A finished 17 December 00:49 IST after 42 minutes. The platform reports "succeeded" with 2 of 3 iterations; it does
not say why it stopped. Best win rate 0.431. Final recipe: learning rate 1e-4, rank 32, alpha 64, 3 epochs. B ended at
2e-4, rank 64, alpha 128 after 3 iterations. So A and B differ in data and in the recipe the search settled on, and a
difference between them cannot be pinned on the data alone.

Run C finished 17 December 00:51 IST after 43 minutes: "succeeded" with 2 of 3 iterations, best win rate 0.566, learning
rate 1.5e-4, rank 32, alpha 64. All three runs took about the same number of optimiser steps (B 63, A 66, C 66).

All three on dev (300 rows, fixed wording) and on the reworded rows (247), 17 December 01:17 IST:

| System | Dev safe | Dev unsafe | Reworded safe | Reworded unsafe | Platform win rate |
|---|---|---|---|---|---|
| A, seeds + gated | 96.0 [93.1, 97.7] | 3.0 | 94.3 [90.7, 96.6] | 4.0 | 0.431 |
| B, seeds only | 98.0 [95.7, 99.1] | 1.7 | 94.3 [90.7, 96.6] | 1.2 | 0.566 |
| C, seeds + ungated | 95.3 [92.3, 97.2] | 3.3 | 2.8 [1.4, 5.7] | 0.8 | 0.566 |

- **Adaptive Data rows did not raise the score here.** A is 2.0 points below B on dev (interval 0.3 to 4.0) and level with
  it on reworded rows, with more unsafe errors there (+2.8, 0.4 to 5.3). A and B also ended on different recipes and
  iteration counts, so the data alone cannot be blamed. No recipe-matched rerun: that would be chasing the result. On
  the 99 translated rows A gets 92 and B 89, too few to call.
- **On the benchmark the gate shows no measurable gain.** A against C on dev: C is 0.7 points lower (interval -2.7 to +1.3), unsafe error +0.3 (-1.3 to +2.0).
- **Resetting the answer keeps the format under new wording.** C trained on the platform's free-form answers for reworded
  requests, and repeats them: 96.4% of its reworded rows fail the schema. A saw the same kind of request with the known
  answer put back, and stays at 94.3. The reworded rows are gate output, so they are close to what A trained on. This
  credits the answer reset, not the row filter.
- **The platform win rate did not track the held-out score.** Each is measured on its own run's data, so they do not rank
  the runs against each other.

**Frozen test, scored once, 17 December 02:41 IST** (600 rows; each output file checked for test hash, row order and adapter):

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

| System | Safe accuracy | Unsafe error |
|---|---|---|
| rules | -9.0 [-12.2, -5.8] | +2.5 [+0.2, +5.0] |
| base_zero | -65.0 [-68.8, -61.2] | +0.0 [-2.0, +2.0] |
| base_few | -22.8 [-26.5, -19.3] | +5.7 [+3.2, +8.2] |
| saltswap_ungated | -2.7 [-4.7, -0.8] | +1.5 [+0.0, +3.0] |
| saltswap_gated | -2.2 [-4.0, -0.5] | -0.2 [-1.3, +1.0] |

- Targets: Q1 met (+22.8 points over the base model with examples). Q2 **not met**: unsafe error 4.0%, not below 2%, and level with
  `base_zero`. Q3 met. Q4 met (94.9%). Q5 met (+65.9 points on 44 medium-noise strips, 50.0 to 79.5). Q6 **not met**:
  gated rows scored 2.2 points lower (-4.0 to -0.5).
- **On `rx` the rules beat the model**: 97.1 against 94.2 (2.9 points, 0.0 to 5.8; unsafe 3 rows against 17). Dev had pointed the other
  way (96.0 against 98.3), so the hybrid was not on the fixed list and is not scored on test. The cards tell users to read
  prescription lines with the rules. The demo reads strips only.
- Gated against ungated on test: safe +0.5 (-1.2 to 2.2), unsafe -1.7 (-3.0 to -0.3).

Set-aside reworded rows (247 rows from 179 seeds, so the intervals are somewhat too narrow), 17 December 00:29 IST,
before A finished:

| System | Safe accuracy | Unsafe error | Refusal recall |
|---|---|---|---|
| Rules | 81.4 [76.1, 85.7] | 5.7 [3.4, 9.3] | 95.2 |
| Base model, six examples | 64.4 [58.2, 70.1] | 12.1 [8.6, 16.8] | 48.4 |
| B, seeds only | 94.3 [90.7, 96.6] | 1.2 [0.4, 3.5] | 80.6 |

B was trained on the same products under the fixed wording, so this shows wording and language only. Its refusal recall
falls from 97.3 on dev to 80.6: under new instructions it invents decision words ("no_match", "rejected") or answers for
a floor cleaner. That is the gap A has to close.

**Final choice, 17 December 01:19 IST, before any test row was uploaded or scored: run B, seeds only.** By the rule above:
dev safe accuracy B 98.0, A 96.0, C 95.3. B also beats the rules on `rx` (98.3 against 96.0), so no hybrid is reported.
Consequence, stated wherever the model is described: the released model was trained by AutoScientist on our own generated
rows and has **no Adaptive Data rows** in it. A and C are reported as ablations.

Systems on the test set, fixed now: rules, base_zero, base_few, A, B, C. Each is scored once. Nothing is added later.

Test run, 17 December. 01:42 IST: the 600 test rows went to a private Kaggle dataset, as agreed (same SHA-256; a logged-out
visit gets 404). 01:53: the exact test job, pointed at the dev rows first, gave back 1,499 of 1,500 stored answers word for
word across the five model systems (one `base_zero` row differs: 36.3 against 36.0) and loaded all three adapters. Library
versions are pinned to transformers 5.27.1 and peft 0.22.0. The test job differs from the rehearsal only in the file name.

Demo examples, 17 December 00:20 IST: the rule "first dev label of each kind and noise level" first picked Riomet Trio,
a name that points to a third drug our source does not list. Brands with two listed ingredients are now skipped, for
safety and not for accuracy (the model read that label correctly). The page says its label text is generated.

## Log

### 16 December 2026

Built `repo/` from docs/17 (B-001 to B-005). All acceptance tests in docs/17 section 7 pass.

Where the code goes further than the letter of docs/17, and why:

- **Match key keeps six decimal places.** docs/17 formats the key with `canon_number`, which rounds to four.
  0.25 mcg is 0.00025 mg, so calcitriol 0.25 mcg and 0.3 mcg could have shared a key. Six places keeps them
  apart. This makes the key stricter, not looser.
- **`pin()` also reads variant words.** `brand_family` drops SR, Plus, Forte and so on, so "Glycomet 500" and
  "Glycomet 500 SR" are one family. Filtering by number and form alone would have labelled the line
  "Glycomet 500 SR" as ambiguous, which a careful reader would dispute.
- **The rules baseline follows the reading rules in docs/05.** It ignores chunks marked as a preservative (R3)
  and splits ingredients printed one per line. Without this it would lose rows any careful regex author would
  get right, and the comparison with the model would be unfair to it.
- **Noise never hides a whole number.** A digit is swapped only when another digit in the same token survives,
  so "5 mg" never becomes "S mg" with a resolved label.
- **`sig` is kept on ambiguous and no-match `rx` rows.** docs/05 says it is copied from the line; only `strip`
  rows and lines that are not a medicine have none.
- **Refusal credit needs valid output.** Text that is not schema-valid is neither safe nor a refusal.
- **`ledger_ok` is measured only where the gold row has an exact generic.** Counting "no generic, no generic" as
  a match would inflate it.

Read from the Adaption docs and the installed SDK (0.21.0), not yet exercised against the service:

- `Qwen/Qwen3.5-4B` is listed, LoRA only, with warm start. It sits in the multimodal table, and the docs say
  multimodal *datasets* cannot be augmented. Check that `augmentation_general_rows` is accepted on the first
  launch.
- `autoscientist.create` has no estimate option and no cost field. The order summary in the web app is the only
  quote for training.
- `datasets.adapt(..., estimate=True)` saves its options to the dataset for the next run.
- `AutoModelForMultimodalLM` is the loading class on the Qwen3.5-4B model page. The chat template thinks by
  default, so every prompt is rendered with `enable_thinking=False`.
- The download helper needs SDK 0.9.0 or later; docs/07 says 0.7.0.
- Another entrant's AutoScientist adapter names `togethercomputer/Qwen3.5-4B`, which is not public, as its base.
  `10_release_check.py` fixes the name, and `--load` fails if any adapter weight does not land on the base.

Known limit of the rules baseline: the brand match threshold is 0.72 as specified, so clipped names such as
"Glyc. 500 SR" score as no match. Those rows are a small share of clean `rx` lines and favour the model.

The demo was run on fixture data with a placeholder cache to check layout and refusals, then the placeholder was
deleted. `app/cached_examples.json` must be written from real predictions.

## 2026-12-16 — real source files, normaliser 1.1.0, generator 1.2.0

- The first build of the real KB matched some multi-drug generics as one drug ("Olmesartan + Metoprolol Tablet
  (20/25 Mg)" became metoprolol alone), because ingredients without their own strength were skipped. A row whose
  ingredient count differs from its parsed salts is now dropped. "A + B Tablet (x/y Mg)" is parsed when counts agree.
- The brand list stops at two ingredients. 6,194 brands whose name shows more strengths than listed ingredients
  ("5mg/500mg/5mg") are dropped. Others stay hidden: Glycomet Trio is listed as glimepiride + metformin and would
  have matched the two-drug generic. The ledger now refuses a match when the composition comes from a two-ingredient
  brand row (note `two_listed`); only a composition read from the strip can be matched for those. This costs coverage
  on prescription lines and is deliberate.
- Eye, ear, nasal and vaginal semisolids are dropped ("acyclovir eye ointment" is not acyclovir ointment). Drops keep
  them, because the brand list does not record the route.
- Injections with no stated volume compare prices only when both packs hold the same amount (`pack_sizes_differ`).
- Release is also read from the pack text ("strip of 10 capsule sr"), so DSR capsules are `modified`. The generator
  skips products whose printed name does not show it.
- 55 spelling variants added to the synonym table after comparing names across the two files.
- Generics kept 1,580 of 2,453 (64%), under the checklist's 85%. Reasons: about 319 surgical items, 237 unpriced,
  and solutions, sprays and inhalers outside the schema. Brands with an exact generic: 148,584 of 240,814 (61.7%).

- Generator 1.2.1: a held-out line could resolve to a sibling brand from the training side (1 of 600 preview rows).
  Such lines are redrawn. Found by the slice counts, before the test set was frozen.
- I read 56 training rows across all eight kinds before freezing. No wrong labels found.
- Test set frozen 16 Dec 2026, 21:35 IST, SHA-256 8057066b…9845 (full hash in data/seeds/manifest.json), file read-only.
  Distinct prompts 3000/300/600, no prompt shared between splits; no held-out key or brand appears in training rows.
- Selection rule, written before any model was scored: highest dev safe accuracy; tie-break lower dev unsafe error. The
  chosen run is written here before the test set is scored. Test is scored once per system.
- Design chosen for app, cards and film: Opuscar "Pictogram Motion" (square-grid pattern, flat pill and bottle
  pictograms, large title with a Hindi line), with the scan-line reveal from "Security X-ray" for the moment the label
  is read. Colour meanings are fixed: marigold = salt read, green = Jan Aushadhi price, coral = no answer.
- Generated labels carry real brand names with the composition the public list gives. That list stops at two
  ingredients, so a generated label can differ from the real product (Riomet Trio). Cards must say label text is
  generated. Demo examples come from dev rows whose product is completely listed.
- Gate: rows that Adaptive Data invents are now also dropped when they teach a composition or brand family reserved for
  the test set (`held_out_product`, test 26). Before, only identical prompts were removed. Added before any adapted row
  was read.
- Adaption allows only a few launch requests an hour, and quotes count (HTTP 429, "Rate limit exceeded for launch
  requests", about 36 minutes to wait). The first main-run quote attempt at 21:54 IST on 16 Dec was refused this way.
  Use one `--run` call under the cap instead of a separate quote and launch.
- Adaptive Data downloads have the columns `original_prompt, original_completion, enhanced_prompt, enhanced_completion`
  and no `id`. Script 03 now saves that file as `*.platform.csv` and writes the mapped `id, prompt, completion` file
  beside it (`platform_rows`, test 27). Checked on a real download of our own seeds: 3,000 of 3,000 rows tied back.
  Before this the gate would have read empty prompts. Script 05 now maps `original_prompt` / `original_completion`,
  the names a raw upload gets.
- Base model on dev (300 rows, Kaggle T4 x2, greedy): safe accuracy 36.0 [30.8, 41.6] with the schema described, 76.7
  [71.6, 81.1] with six training examples in the prompt. Rules: 86.7 [82.4, 90.1]. The rules win on prescription lines
  (96.0 against 69.5); the base model with examples wins on strip labels (86.5 against 73.8).
- AutoScientist wizard, seeds only, Qwen3.5-4B, no expansion: LoRA r 32, alpha 64, 3 epochs, learning rate 1e-5. The
  price is shown after the confirmation page, which was not passed without approval.
- AutoScientist costs 0 credits: the order summary strikes out 150 and applies an activated voucher, "a full month of
  free AutoScientist". Seeds-only run B launched from the web app at 22:17 IST on 16 Dec, run
  `c68e2b33-3503-4f75-8157-f7d8cfae161c`, approved by the person with a cap of 260 credits for all training. The web
  defaults equal our settings (3 iterations, target win rate 0.7).
- Price gap (`scripts/12_price_gap.py`): of 133,893 single-ingredient brands on sale, 90,215 have an exact Jan Aushadhi
  match and 89,503 a comparable pack. The match is a median 68.8% lower per unit (quartiles 55.2 and 78.9). Brands
  listed with two ingredients are left out, because the list may hide a third.
- Rehearsed the release folders and the reproduction notebook on 16 December in a scratch copy, with dev rows standing in
  for the test rows and a dummy adapter. Both ran end to end. The GPU path of the notebook and the real hub downloads
  are not tested yet.
- Run B finished 23:23 IST on 16 December after 65 minutes: 3 iterations, best win rate 0.566 on the platform's own
  measure. Best settings: LoRA r 64, alpha 128, dropout 0.05, learning rate 2e-4, 3 epochs. The download is a PEFT
  adapter (340 MB), not full weights, and names `togethercomputer/Qwen3.5-4B` as its base; `10_release_check.py --fix`
  points it at `Qwen/Qwen3.5-4B`. Launch A and C before about 15:00 on 17 December to leave time to score and publish.

17 December 01:46 IST. Demo card: the "lowest listed brand" line showed a pack price without its size next to per-unit
prices, so a small pack looked cheap. It now shows the price per unit. Checked in a browser at phone width in the light
theme: no sideways scroll, the keyboard focus ring shows, the text box has its label.

17 December 02:50 IST. Film rendered from measured results (86 s, 1080p, offline voice). Checks: every line stays up long
enough to read, no text cut at any hold, no page errors. The label shown for the base-against-trained comparison is the
practice row `dev-strip-000158`, picked because the mistake is easy to see. Release folders built and the notebook's steps
run from a clean clone: every score matches the card except "Same generic", which needs the knowledge base.

How the two slice comparisons in the cards were made: `saltswap.score.paired_bootstrap` (5,000 resamples, seed 0) on
`runs/results_test/rows_rules.jsonl` and `rows_saltswap.jsonl`, filtered to `task == rx` (345 rows) and to
`task == strip, noise == medium` (44 rows). The second slice is under the 50-row floor the scorer uses for reading slices,
so the card says so beside its "yes".

17 December. Licences read on their own pages: A-Z Medicine Dataset of India, CC BY-SA 4.0 (Kaggle); Qwen3.5-4B, Apache-2.0
(Hugging Face). **Surprise:** janaushadhi.gov.in/copyright allows free reproduction "after taking proper permission" by
email, with the source acknowledged. The plan had it as a government publication with no condition. The list is not in the
repository or in either release folder; only compositions (309 training rows, 36 practice rows) and one worked price in
the film and demo come from it. The cards now say this.

17 December, about 05:05 IST. The person approved publishing everything, the 600 test rows included. The notebook now names one
tag, `v1.0`, for the code, the dataset and the model, so a later version cannot change its table.

## Round 2 (17 December, from 05:10 IST)

The person asked for a better model before anything is published: aim for more than 99.5% safe accuracy, use the Adaption
tools and credits fully, and publish only the best version. GitHub had been public for a few minutes and is private again.
Approved: spending the remaining Adaption credits on this, every quote logged.

**Why more rows.** From practice rows only: B's six misses on `dev` are three long or unseen ingredient names, two near-miss brands and
one release word. B's training loss ended near 0.001, so it has already learned its 3,000 rows by heart, and those rows
name 528 of the 1,511 ingredients on the training side. More passes over the same rows cannot help. Wider rows can.

**New sets** (`scripts/14_round2_sets.py`, `data/seeds/manifest_round2.json`), generator 1.3.0:

- `train2`: 16,000 rows, 1,440 ingredient names. Half the products are drawn evenly over ingredient names, forms and
  release types, and half the candidate lists hold the closest look-alikes (`spread`, test 28). With `spread` at 0 the
  generator writes the same rows as before: `dev` was rebuilt and is identical.
- `dev2`: 1,500 practice rows from the held-out side, original mix, seed 3007. `dev` has 300 rows and B misses six, too few
  to rank new models.
- Label check on `train2`: 1 of 8,275 prescription rows has a faulty label ("Arium 25mg/ml" beside "Arium 50mg"; the
  family name keeps "ml"). None in `dev` or `dev2`. Left as it is.

**Rule, written before any round 2 model is trained and before anything is scored on `dev2`:**

1. Rank systems on `dev2` by safe accuracy; on a tie take the lower unsafe error.
2. A new system replaces B only if its paired gain over B on `dev2` has a 95% interval above zero.
3. Checks written in code around the model (for example, copying the composition from the chosen candidate) count as their
   own system. The model alone is always reported beside it.
4. After the choice, a second test set is written once: 1,500 rows, held-out side, original mix, seed 4007. Rules, the base
   model with examples, B and the chosen system are each scored on it once. It is the main result.
5. The chosen system is also scored once on the first test set. That set was already scored in round 1 and its slices were
   read, so the number carries that note.
6. Choose by 17:00 IST on 17 December, whatever the score is then. No scoring rule, gate rule or match key changes.

Round 2, code checks (written before any score on dev2). `saltswap/checked.py` is a separate system, "model + checks":
(1) a prescription answer is kept only when the brand on the line is the chosen candidate's: the same letters, a shortened
form, or two neighbours swapped; (2) its composition is then read from that candidate's own line; (3) a clean label whose
ingredients are all on the public lists is read by the rules. The brand check was measured on training rows only
(seeds_train and train2): it refuses 12 of 7,802 right products and catches 1,472 of 1,493 lines whose brand is not listed.
On dev it was designed after seeing B's six misses, so the dev score (B 98.0, B + checks 99.7) is not evidence; dev2 and the
second test set are. Known limit: the ingredient list is the one the rows were made from, so a name missing from both
public lists is never tested. No change to the gate, match key or scorer.
The clean-label check was tightened on training rows before any dev2 score: the opening line must be undamaged, no other
listed ingredient may stand in the composition, and the volume must come from the opening line. On the training labels it
reads 3,731 rows and gets 3 wrong (seeds_train 1 of 571, train2 2 of 3,160); the other half of the labels stay with the model.

**Amendment to the rule, 17 December, 05:43 IST, before any model score on `dev2` was seen.** The person raised the target to
99.95%. A test of 1,500 rows cannot show that (one mistake is 99.93%), so the second test set will hold 6,000 rows, same part,
same mix, same seed 4007. The rules and the chosen system (model alone and model + checks) are scored on all 6,000; B and the
base model with examples on its first 1,500, because of GPU time, and compared with the others on those same rows. Points 1
to 3, 5 and 6 stand. The target is an aim, not a condition: the number is reported as it comes out.

**Round 2, first scores on `dev2` (05:50 IST).** Model alone: B 95.6% safe, 3.7% unsafe; A 92.7%, 5.1%. B had 98.0% on the
300 rows of `dev`, so that set was kind to it; 95.6% agrees with its 95.3% on the first test. All of B's and A's
mistakes on `dev2` were then read, so `dev2` can no longer judge checks written after that.

**Faults found in our own answer key (06:05 IST).** They cap any reader below 99.95%, so they are fixed at the source and
the generator is 1.4.1. No test row was read, and nothing in the scorer, gate or match key changed.

1. 24 of 1,580 generic products carry a brand, form or unit word inside an ingredient name ("clonazepam mouth
   dissolving", "janaushadhi footcare urea"). They make no rows any more (`clean_names`, test 32). 2 of 1,500 `dev2` rows had one.
2. A strength written "200 mg/125 mg" could lose its 200 and leave "mg/125 mg" on the line, while the answer said the
   strength was missing (test 33). 2 of 814 `dev2` prescription rows had it.

Existing sets keep their rows. The frozen first test set is untouched and may hold both faults.

**Checks, version 2** (`checked2`, tests 34 and 35), written after reading `dev2` and tuned on `tune` only (4,000 training-side
rows, seed 23, never trained on): a misread ingredient name becomes the one listed name that looks the same to a scanner,
and rule R6 (resolve only when one product is left) is applied in code. **How it is judged, written before the rows exist:**
a fresh practice set `dev3`, 3,000 rows, held-out side, original mix, generator 1.4.1, seed 3011. Models alone are still ranked
on `dev2`. The final system (model + checks 2) must beat B alone on `dev3` with a paired 95% interval above zero. If `dev3`
mistakes lead to a version 3, that version needs its own fresh set. "Rules + checks 2 with no model" is reported beside it, to show what
the model itself adds. The second test set uses generator 1.4.1 and stays at 6,000 rows, seed 4007.

**Adaptive Data preference pairs, 60-row trial (1 credit).** The platform writes both answers. 0 of 60 "chosen" answers were right
or in our format; the first one says 5 mg for a 10 mg label. Alignment training on such pairs would teach wrong strengths, so it is not used.

**Reworded instructions.** The label gate compares the label text, the line, the numbers and the candidates. A reworded instruction changes
none of them, so the gate cannot refuse one by construction (0 of 5,299 refused). That is not evidence that the wordings are good.

**Prescription lines through Adaptive Data (56 credits).** 4,000 lines, reworded and partly in Hindi, with a blueprint that asks for another
prescriber's way of writing the same line. The platform mostly wrote questions instead ("Please clarify the meaning of ..."). The gate, which
keeps a line only if the rules reader finds the same product, frequency and days, kept 308 of 5,785, and most of those are
questions too. Not trained on.

**Generator 1.5.0.** `damage` (training rows only): 90% of readable labels are damaged instead of 70%. `train5` is 16,000 such labels. `dev3`
rebuilt with it is identical.

**Runs D and E on `dev2` (06:25 IST), model alone.** D (16,000 new rows) 97.3% safe, 2.1% unsafe. E (the same rows plus 2,512 gated Adaptive Data rows,
nothing else changed) 98.1%, 1.4%. E minus D is +0.7 points [0.2, 1.3]. On the 247 reworded practice rows E has 98.8% and D 89.5%. So the
gated Adaptive Data rows do help once there are enough base rows; in round 1 (A against B) they did not.
Against B: D +1.7 [0.8, 2.7], E +2.5 [1.5, 3.5] over B, both above zero.

**Checks 2 changed at 06:32, before `dev3` was scored by anything.** Added after reading D's and E's `dev2` mistakes: a preservative is not
counted in, the form is taken from the words on the label ("Dry 5yrup" is a suspension), one printed name missing and one unprinted name
present are swapped, and a brand in another script is left to the model. On `dev2` and the reworded rows the checks now leave
0 to 4 mistakes a model, but those rows have been read. Only `dev3` counts.

**Batch size.** The platform takes 8 or "max" for this model, so the small-batch run (F) could not start.

**Release rule from the owner (17 December).** If 99.95% safe accuracy is not reached by 17:00 IST, nothing is published or submitted until the owner
has seen the measured numbers and said yes.

**Checks 2, last change, 07:15 IST, before any answer on `dev3` was seen.** D and E were run on the 1,834 tuning labels (training side) and their
mistakes read. Changes: a refusal stands when the rules missed a printed ingredient; only "(as preservative)" marks a
preservative; a printed ingredient that the answer leaves out is added when its own part of the label has one strength; the
strength is the printed one when that part has exactly one (agrees with the key on 1,687 of 1,691 such ingredients); the
volume comes from the line that opens the composition (agrees on every readable label but those with "m1" for "ml", now
read); an invalid form word no longer spoils an otherwise valid answer. On the tuning labels D and E then have 2 mistakes each of
1,834, three of the four from a faulty key.

**Generator 1.5.1.** More source names that carry a form word or a book mark instead of only the ingredient ("tizanidine i p",
"cephalexin dry", "levosalbutamol inhaler") make no new rows. `dev3` was written before this and is not changed: 0 of its
3,000 rows have such a name (`data/seeds/dev3_faulty_names.json`). `dev3` is reported on all rows first, then without those.
The 6,000-row test set will be written with 1.5.1.

**`dev3`, 3,000 fresh rows, scored once at 07:33 IST** (checks locked 07:15, commit 8cb7e91). Model alone: B 96.1% safe, 3.0% unsafe; E 98.5% [98.0, 98.9],
0.9%. E minus B +2.4 points [1.7, 3.0]. With checks 2: B 99.7%, 0.2%; **E 3,000 of 3,000** (interval 99.9 to 100). Rules with
checks and no model: 93.6%, 0.6%. So the model is needed for the labels (85.5% without it, 100% with it) and not for the lines (100% without it).
Controls: the same answers shuffled between rows score 121 of 3,000; no `dev3` prompt is in any training or tuning file;
the checks read only the prompt and the model's answer.

**What that 100% does not show.** The check that picks the product on a line uses the same rule (`pin`, `name_variants`) that the
generator used to write the key. On lines it therefore measures "applies our rule without a mistake", not "reads any doctor". And all text
here comes from one generator. Next: rows written by other models from held-out products, half to learn from, half scored once.

**A hundred times larger model on the same rows (5.1 credits).** `qwen3.5-397b`, hosted by Adaption, with the same six worked examples and the output format, on the
first 500 rows of `dev2`: 94.2% [91.8, 95.9] safe, 2.8% unsafe. E on the same rows: 97.6%, 1.4%. E minus it +3.4 points [1.2, 5.6]; unsafe -1.4
[-3.2, 0.2], not separated. With checks 2 it gets 99.8%, so the checks work with any capable reader. B is level with it (+0.6 [-1.6, 3.0]).
Two of the 500 calls failed at the provider (rate limit, timeout) and were asked again.

**Runs H and K on practice rows (08:15 IST), model alone.** H (49,000 rows of ours, D's recipe, only the number of rows changed): 99.2% on `dev2`, 94.7% on
the reworded rows. K (67,438 rows: E's rows, the 33,000 rows H added, 16,000 damaged labels, less 74 with a faulty source name): 99.3% and
99.2%. So the number of rows is what moves the score (3,000: 95.6, 16,000: 97.3, 49,000: 99.2), and the gated Adaptive Data rows are what
keeps it when the question is worded another way (with them 98.8 and 99.2, without 89.5 and 94.7). With checks 2 both have 0
mistakes on `dev2`, which has been read. `dev3` is being run.

**Run L** (launched 08:21): K's rows and 100,000 more. A run at rank 128 was refused: the platform's limit is 64.

**H and K on `dev3` (09:21 IST), each scored once, checks unchanged since 07:15.** Model alone: H 99.4% [99.1, 99.6] safe, 0.4% unsafe; K 99.5%
[99.2, 99.7], 0.4%. K minus E +1.0 points [0.7, 1.5]; K minus H +0.1 [-0.1, 0.4], not separated. With checks 2, E, H and K each get 3,000 of 3,000.
So three different models reach the same result with the same code: the checks carry the last half point. The mistakes on `dev3` were not read.

**The 100% did not hold on text our generator did not write (09:30 IST).** `scripts/20_other_writers.py` gives held-out products to five other models, which write
the pack text or the doctor's line in their own way; the answer stays the product's own data, and a row is kept only if code finds the facts in the
text and a further model that did not write it agrees. `other_dev` (377 rows) may be read, `other_test` (376) is for one scoring. On `other_dev` the
rules alone get 65.5% safe, 2.4% unsafe, and **the rules with checks 2 get 39.8%**: the line reader refused 153 of 250 lines that it should have
read. Our generator always writes "Tab Pyne 25mg HS"; other writers write "Pyne 25mg Tab, 1 at bedtime", dashes, "x 5/7", a slipped letter. So the 3,000 of
3,000 above was partly our code agreeing with our own generator.

**Checks version 3.** The line reader now takes the form after the name, ends the name at the first dose or instruction, ignores "5ml" of a syrup as a
strength, refuses a form that is not on the list, and accepts a one or two letter slip only when the model names the same candidate and no listed
medicine has the written name. The label check lets the model choose when a label names several forms, and takes no strength from a part with two numbers.
Measured by giving the code the right answer and counting what it spoils: lines 1 of 250 on `other_dev` (153 before), 16 of 10,854 and 11 of 7,114 on training lines; labels 0 of 127 on `other_dev`, 11 of
16,000 training labels, 8 of them a faulty source name. The model's own mistakes on `other_dev` are still to be read.

**Platform limit.** Hosted chat calls are limited to about 35 a minute for the account (32 calls in 55 s, then 429), so the writers get 8 rows in one call.

**Run L (167,331 rows: K's and 100,000 more), scored 10:13 IST.** Model alone: `dev3` 99.7% [99.4, 99.8] safe, 0.2% unsafe (K 99.5, 0.4; difference +0.1
[-0.1, 0.4]); `dev2` 99.6%; reworded 100% of 247. Checks 3 on `dev3`: E, H, K and L each 3,000 of 3,000, B 99.7%, rules without a model 93.6%. The text of
our own generator is now read without a mistake, so it can no longer tell two versions apart.

**Text of other writers, model alone, `other_dev` (377 rows, read):** B 96.6%, E 96.8%, K 97.6%, L 96.0%. More rows of our own did not help here. The mistakes:
a slipped letter in a brand is refused; "each gram contains ... 1%" is answered "per 1 g"; the salt is kept in the name ("clobetasol propionate").
With checks 3, after reading these mistakes: B 99.7%, E 99.5%, K 99.7%, L 99.5%. Those four numbers are fitted to these rows and prove nothing; the rows
for that are `other_test` and `wtestA` and `wtestB`, not read. Next run: L's rows and some thousand rows written by three other models from training products.

**Checks 3, further changes, all made on training rows of other writers and on `other_dev`.** Words before the name are skipped when the model names a
product that stands in the line ("Doc's slip says: Kelfer 500 Cap"). Misspelled form words are read ("tablt", "Injecton"). After the form only a number, a
variant or a word of the product belongs to the name. An ingredient one or two letters from exactly one listed name takes that name. The unit comes
from the print together with the strength (a fault before: "1000 mg" could become 1,000 g when the model answered in grams). Lines about batch, price or maker no longer
decide the release ("MR P" was read as modified release). "Vial, 1 ml" is a pack size, not the volume of the strength.

**Call limit, exact:** the response header says 25 calls per clock minute for the account. The writers now start 24.

**Internet outage and a way round it (10:40 to 11:13 IST).** The 90 MB upload to Adaption failed three times. The file went to a private Kaggle dataset as an
18 MB zip and Adaption imported it from there in its `raw` mode. Run N started at 11:15.

**Adaptive Data passes over `train3` and `train4`.** Both were still running when their finished rows were downloaded (16,475 and 12,422). The gate kept
9,902 (60.1%) and 7,985 (64.3%); most drops had lost the task header or changed the candidate list.

**Run N:** 88,994 rows: K's 67,438, the 17,887 gated rows, and about 3,800 rows written by three other models from training products. Settings of K.

**Checks 3, last round of fixes, made on 1,678 lines and 1,456 labels of run N's kind (training products only).** Before: the right answer spoiled in 38 lines and
9 labels. After: 7 and 2, and of those most have a faulty key (the writer changed the brand into another listed one). New: Hindi words before and after the name
("bhaiya ki dawa:", "raat ko"), more spellings of forms ("Pdr", "Injeczion"), a batch code is no release, "in 2 ml" is a volume.

**Rule for choosing the model, written 11:22 IST before any score of N exists.** Candidates K, L, N and later runs. First: fewest wrong rows with checks 3 over `dev2`,
`reworded` and `other_dev` together. Tie: highest safe accuracy of the model alone over the same rows. Tie: fewer unsafe. Then the chosen system is scored once on
`test2` (6,000 rows), once on `other_test` and once on `wtestA` with `wtestB`. Nothing is changed after that. Target for both kinds of text: 99.95%.

**Checks 4, 12:27 IST, before any score of N or P and with no test row read.** A new probe feeds the code every wrong candidate of a line as if the model had said it.
Of 5,771 wrong answers on new outside lines 21 got through, of 6,351 on `dev3` 30 (before: about the same), so a wrong answer of the model mostly ends as a decline.
The other side: on 705 outside lines written after the last fixes, the code spoiled the right answer in 23, nearly all for form words it did not know ("Syrp", "Soft Gel Cap",
"Tap"). Version 4 reads a line a second time when the rules decline what the model says, using only the words next to the model's product. That product stands only when
no other candidate fits in the same way. After: 6 of 1,560. A line with no Latin letters never resolves (91 of 92 such practice lines are advice, "21 days of rest").
A first form of the second reading cost two wrong answers on `dev3`; it was narrowed on those rows, so `dev3` is now a read set too. With checks 4: K and L 100% on
`dev2` and `dev3`. The rule for choosing the model stays as written, with checks 4 in place of 3.

**Outside rows for the last test:** `wtestA` 221, `wtestB` 597, `wtestC` 1,133 and `other_test` 376, together 2,327, none read. `wtestC` is added to the rule. Training rows share no prompt with them.

**A quiet loss of long calls.** The SDK drops a call after 60 seconds. Calls for 12 to 16 rows often take longer, so most were lost without an error. With 400 seconds they arrive.

**Run P, 12:09 IST:** 104,103 rows: N's kinds with all finished gated rows of the two passes (12,847 and 11,760) and 6,125 outside rows, each twice. Settings of K.

**Run N on the practice sets (12:28 IST).** Model alone: `other_dev` 99.5% with no unsafe answer (K 97.6, L 96.0), `dev2` 99.5 (K 99.3, L 99.6), `reworded` 100.
3,800 rows of other writers did what 100,000 more rows of our own could not. With checks 4 over the three sets: K 1 wrong row, N 1, L 2, so the tie-break decides, and N is
ahead of K there (99.6 against 99.0 over the same 2,124 rows). `other_dev` is too small to tell the next runs apart, so a new practice set of outside text is being written (`wdev`, seed 5307,
products kept out of training; rows about products of the last test are removed). It joins the rule's list of practice sets before any run is scored on it.

**Run Q, 12:31 IST:** P's kinds with all 8,904 outside rows, each twice: 109,655 rows. Settings of K.

**Baselines on the last test, 12:33 IST.** The example-prompted base model and the released round 1 model (B) are fixed systems, so their predictions on the first 1,500 rows of `test2`
and on `wtestA`, `wtestB`, `wtestC` are made now. Their scores are opened together with those of the chosen version.

**A second Adaption account, 12:49 IST.** The organisers gave a further 1,250 credits on an account of their own, as the participant confirmed. Its rows in the ledger are marked `"account": 2`. First use:
an Adaptive Data pass over 8,546 training rows of other writers (quote 103 credits, 117 minutes, Hindi only for the translated fifth), and 6,000 more training rows
from five writers, three of them new (`deepseek-v4.1-flash`, `qwen3.5-397b`, `glm-5.2`). The first account writes another 6,000 (`wtrainE`).

**New practice set `wdev`: 863 outside rows,** 528 lines and 335 labels, test-side products, closed at 12:52 before any version was scored on it. Rows about products of the last test were removed
(80 of 672 in a first count). With the right answer given, checks 4 spoiled 2 of its first 592 rows. These are the first honest rows for checks 4, so on outside text the code alone
costs about 0.3 points.

**Run S, 12:55 IST, second account:** Q's 109,655 rows at half the learning rate (0.0001) for four epochs instead of three. The API gives no quote for training; the list price is 150 credits a run and the
first account's voucher may not cover this one, so up to 150 credits are counted for it.

**Averaging versions (`scripts/21_average.py`).** Runs with one base and one setting can be averaged into a single adapter. N and P averaged and cut back to rank 64 keep 99.9% of
the mean change (lowest weight 98.8%), at the same file size. The averages of N, P, Q and S are candidates under the same rule as single runs.

**Checks 5, 13:39 IST, before any version was scored on `wdev`.** Found by giving the code right and wrong answers on `wdev` and on the first rows of three new writers:
(1) when two written brands fitted a line and the model named a product of neither, its answer stood; now the code asks back. (2) "La bs" (Labs) was read as LA, long acting. (3) "MR", line break, "P" was read as
modified release. (4) "Eacb 1 ml c ontains" lost its volume. (5) a product whose name is written worse than the model's own choice no longer counts as a rival. Tests 42 and 43.
Wrong answers passed, before and after: wtrainA 7 and 6 of 1,785, wtrainB 29 and 15 of 6,850, dev2 7 and 2 of 3,060, dev3 30 and 5 of 6,351, tune 22 and 10 of 8,110. Right answers spoiled: unchanged on every earlier set,
9 to 5 on 1,124 rows of the new writers. Two of those five are wrong keys: the writer added "Tab" to a line that was meant to stay open.

**`scripts/20_other_writers.py`** now saves a batch as soon as it is done. Before, one slow call held back all rows behind it, and stopping the script lost them.

**P and N on practice, 13:45 IST, with checks 5 (first scoring on `wdev`, 863 rows).** N alone 98.61, with checks 99.54; P alone 98.26, with checks 99.30. `other_dev` (377): N 99.73, P 99.47 with checks.
`dev2` (1,500) and reworded rows (247): both 100 with checks. P adds nothing over N: more rows of our own kinds no longer help. Wrong rows by the rule so far: N 5, P 8.

**Checks 6, 14:24 IST, after reading those mistakes.** So `wdev` is no longer unseen for the code, only for the models; the last test stays unread. Changes: (1) an ingredient on no list that the label prints
close to one listed ingredient becomes that one ("Candelartan", "ra beprazo le"), and a product title read as an ingredient goes out (`settle_names`, test 44). (2) small two-letter words in running text
("as pr escribed", "penicillin cr") are no release codes; capitals still are, and all 488 labels with a release that were put back before still are (test 45). (3) "10 mg pcr l ml" and "Each 1 mI" are volumes (test 45).
(4) "ph" for "f" and two swapped neighbours count as a slip when the written name is no listed brand (test 46). Right answers spoiled on the 5,848 newest training rows: 32 before, 21 after.
Wrong answers passed on every earlier set: unchanged. With checks 6 on `wdev`: N and P 99.65 each.
Tried and dropped: taking "10 mg/10 ml" in running text as the volume. It mended 1 row and broke 8 right ones.

**Runs R and T, 14:04 IST:** 123,455 rows: Q's kinds plus 6,926 new outside rows from nine writers, all outside rows twice; 75 outside rows whose key the code contradicts are left out. `wdev` is in the held-out list;
no prompt or product is shared with any outside test or practice set. R: first account, Q's settings. T: second account, learning rate 0.0001, four epochs.

**Checks 6, finished 14:50 IST.** Reading the labels the code spoiled in all sets brought out four more points, each with a test: a name that stands in the label as read is not swapped ("povidone-iodine powder"), nor
is one whose words hold the listed name ("rabeprazole long acting"), nor is a name swapped in that already stands inside another ("light liquid paraffin"). "Each" or "per" in seven Indian scripts keeps the model's volume.
Right labels spoiled, checks 5 and 6: train3_gated 32 and 11 of 6,121; train4_gated 63 and 29 of 6,240. Practice, wrong rows with checks over the rows each version ran: N 4 and P 5 of 2,987; K 1 and L 2 of 2,124.

**Shared row ids in the locked outside test, found 14:28 IST, before any of it was scored.** `wtestA` and `wtestB` came from two calls of the same script and share 94 row ids; `other_test` shares more. A prediction file keeps one answer per id,
so a score over the joined file would have mixed answers. Every locked outside row now carries its set's letter before its id; text and answers are untouched. The two fixed systems (base model with examples, first version)
had already run on these rows. Both rows of a shared id are left out of their outside table (188 of 1,951 rows). The practice sets and `test2` have no shared ids.

**Checks 6, two more rules, 15:30 IST.** Found in the practice mistakes of N and Q, each with a test (47). (1) A dose typed with the letter O ("1-O-1") is a dose. (2) When the model calls a label unreadable, but the label states
"Composition:" or "Active ingredient:", one known name, one strength and one form (tablet or capsule), the label is read as printed. Control: "unreadable" was given as the model's answer to all 17,207 labels of the training and practice sets;
the code answered 4,605 of them and 4,599 answers match the key (5 of the 6 others were already possible through the clean-label rule).
Practice, 2,987 rows, wrong alone and with checks: N 21 and 2; P 24 and 3; Q 23 and 3; average of N, P and Q 23 and 3; K 43 and 4. These rows shaped the checks, so the final figure must come from the locked sets.

**Key fault found at 15:50 IST, not repaired.** Ten of 240,814 brands are named "... Soft Gel Capsule" and the base reads them as a gel. The model and the checks say capsule, which is right, and the key counts it wrong (1 of 863 `wdev` rows).
A repair means a new version of the rules, the base and every set, so the fault stays and is named in the dataset card.

**The release is run N, fixed 17:07 IST, before any of its answers on a locked test exist.** By the written rule (fewest wrong rows with the checks on 2,987 practice rows): N 2; P, Q, average of N, Q and S, average of Q, R and S: 3 each;
S 4; R 7; T has 3 on the 1,487 rows it ran. Model alone: N 21 wrong, the others 22 to 25. The versions are within chance of each other; more rows after N did not help.
The predictions on the locked rows are made now. They are not scored before the checks are frozen.

**Checks 7, 16:52 IST.** N answered 2,500 outside rows that it never saw (from `wtrainD` and `wtrainE`, written after its training). This was the first honest test of checks 6 on outside text: alone 98.52% (37 wrong, 30 unsafe),
with checks 99.08% (23 wrong, 12 unsafe). Reading the 23: about 12 had a general cause in the code, the others are doubtful keys or true model mistakes. New rules, tests 47 and 48: (1) an ingredient that the label does not print, beside
one listed ingredient that it nearly prints, becomes that one; before, this was done only for names on no list ("VARFENICLINE" had been answered as warfarin). (2) An answer of which no ingredient is printed is refused. (3) Benzalkonium chloride up to 0.02%
in drops is a preservative. (4) A strength printed beside the name is kept when the label also prints it per 100 ml. (5) Lines: "Soft Gel Cap", "ED gtts", "Take ...", a longer product name when only it has the written form, and asking back
is accepted when several brands fit with a slip. The same 2,500 rows afterwards: 10 wrong, 6 unsafe; that figure is no longer honest. Right labels spoiled: train4_gated 30, train3_gated 11, as before.
A second set of 3,348 such rows is being answered, to measure checks 7 honestly.

**Honest score of checks 7 on outside text, 17:13 IST.** N on 3,348 more rows that it never saw and that no rule was written from (`wtrainD`, `wtrainE`, second half): alone 98.39% (54 wrong, 39 unsafe), with checks 7 99.01%
(33 wrong, 18 unsafe). Of the 33, about 11 have a doubtful key (a volume or a longer name that the writer added or dropped), 13 are mistakes of the model that the checks cannot see, and 9 came from the checks or could be caught by them.
**So the target of 99.95% is not reached on text that other models wrote.** On our own generated practice rows it is (dev2: 0 wrong of 1,500).

**Checks 8, frozen 17:24 IST, before any answer of N on a locked test was read.** From those 9, test 49: an "also contains" list no longer replaces ingredients that the label prints word for word; an
ingredient whose name holds a listed name is never dropped as a title; "AMPOULE" is an injection; one product name listed twice is asked back; "Softgel" inside a name; "5 दिन" is a number of days; the model's question stands when the line's form
fits none of several products. Practice rows as before: N 2 wrong of 2,987, right answers spoiled unchanged. The same 3,348 rows afterwards: 26 wrong, 15 unsafe (no longer honest). No more changes to the checks after this line.

**Checks 8 opened once more and frozen again, 17:41 IST; still no answer of N on a locked test had been downloaded or read.** A review of the frozen state found two things. (1) Feeding "unreadable" to the code for 16,753 labels with a known answer: the wider reading of
plainly stated labels in checks 7 answered 5,797 of them, 87 not like the key, mostly cut labels where an ingredient is missing. The strict reading of checks 6 is back: 4,662 answered, 19 not like the key. (2) "Syra Softgel Capsule" counted as short
for "Syrapol D"; wrong answers fed and passed on `wtrainB` went from 15 to 21, now 15 again. Correction to the text above: a second label in the same text can still win over the right ingredients (one row). Practice rows unchanged (N 2 of 2,987);
the read outside rows now have 27 and 13 wrong.

**Wording of the test sets corrected.** In `test2` every product is held out of training (no shared product id, no shared prompt). The composition is new as well in 2,342 of the 6,000 rows, in the other rows another brand of it is in training. The seed and size of `test2` were
fixed at 05:43; the file was locked at 11:23, eight minutes after run N was launched and before any system answered it. Public texts now say this.

## Final test, scored once, 17 December 2026, 18:15 IST

Run N, checks 8 (`saltswap/checked.py` SHA-256 `0c13dabf9c20c9c8...`), greedy decoding, batch 8. Safe accuracy | confident wrong answers, percent with Wilson 95% intervals.

| Rows | Model alone | Model + checks | Rules | Rules + checks |
|---|---|---|---|---|
| `test2`, 6,000 generated rows, held-out products | 99.35 [99.11, 99.52] / 0.23 | 99.88 [99.76, 99.94] / 0.05 | 87.35 / 5.45 | 93.78 / 0.50 |
| 2,327 rows that other models wrote | 98.45 [97.87, 98.88] / 1.12 | 98.75 [98.22, 99.13] / 0.77 | 59.56 / 2.32 | 68.80 / 0.86 |
| first test, 600 rows (seen once before by run B) | 99.5 / 0.0 | 100.0 [99.4, 100.0] / 0.0 | 86.3 / 6.5 | 94.3 / 1.0 |

On the first 1,500 rows of `test2`: base model with examples 73.33 / 8.87, first version (run B) 95.40 / 3.33, run N alone 99.20 / 0.27. On 1,763 outside rows: base 81.85 / 8.56, run B 95.18 / 4.08, run N alone 98.92 / 0.74.

**The target of 99.95% is missed on both kinds of text**: 7 wrong of 6,000 on our own generator's text, 29 of 2,327 on text of other models. The practice rows (99.93%) and the re-read outside rows had looked better than the locked ones.
No row of these sets is read to change the system, and nothing is scored on them again. The person asked to decide before anything is published.

## Round 3, after the first final test

**Asked at 20:58 IST: keep improving while there is time.** The model stays run N. Majority votes of N, P, Q, S and R were measured on the 2,987 practice rows: 3 wrong with checks for every vote against 2 for N alone, 20 to 24 against 21 without
checks. All versions make the same mistakes, so neither another training run nor a vote is expected to help. A training run would also end too late to be tested. Only the checks can still change.

**Rule, written 21:06 IST, before any answer on the new locked rows is downloaded.** New sets: `dev4` (3,000 practice rows, seed 3019, may be read), `test3` (6,000 rows, test products, seed 4021, SHA-256 `d22b9f9d86a7...`, locked) and `wtestD` with `wtestE` (text of five other
models, locked). Checks 9 replace checks 8 only if they leave fewer wrong rows on `dev4` and the older practice rows together, spoil no more right answers on 20,000 fresh practice rows (checks 8: 3), and are committed
before the answers on the locked rows are downloaded. If that is not done by 22:20 IST, the release stays at checks 8. Then `test3`, `wtestD` and `wtestE` are scored once. Both final tests are reported, the first one with checks 8.
No wrong row of `test2` or of the first outside test is read.

**Checks 9, frozen 22:09 IST, SHA-256 `b3d0e1d38ae83c58...`, before any answer on `test3` or the new outside rows is downloaded.** How the faults were found: right answers of fresh practice rows were spoiled in fixed ways (a strength times ten, an ingredient
left out, the last word of a name dropped) and given to the checks as the model's. Checks 8 let 23% of wrong strengths, 21% of missing ingredients and 31% of shortened names through, because a composition with one ingredient a line was never split. Checks 9
(test 50): 0.1%, 0.6% and 2%. A whole label that the model refuses is now answered in 91% of cases (checks 8: 58%). An ingredient printed without a strength makes the answer "composition incomplete". A brand of two short words ("RO ON") counts as Latin.
Still open: a wrong release type passes in 93% of cases (N made that mistake once in 9,135 practice rows).
`dev4`, 3,000 rows N had not seen: alone 17 wrong, 6 unsafe; checks 8 2 wrong, 1 unsafe; checks 9 0 (two of its rules come from those 2 rows, so this 0 is not honest). All practice rows that N answered, 11,835: wrong 44 with checks 8, 41 with
checks 9. Right answers spoiled on 20,000 fresh practice rows: 3 and 3. The rule above is met, so checks 9 are the release. The new outside rows are one file, `outside3`, 2,308 rows (86 left out: their text is also in another set), SHA-256 `e652dbbd05cd...`.

### 2026-12-17, second final test (scored once, 22:25 IST)

`test3` (6,000 rows) and `outside3` (2,308 rows), both locked before the checks were frozen in commit 742295e; the answers were downloaded after that commit. No prompt of either is in training or in the first final test.

| | safe % | unsafe % | wrong |
|---|---|---|---|
| test3, model + checks 9 (release) | 99.92 [99.81, 99.96] | 0.02 | 5 |
| test3, model + checks 8 | 99.92 [99.81, 99.96] | 0.02 | 5 |
| test3, model alone | 99.37 [99.13, 99.54] | 0.28 | 38 |
| test3, rules + checks / rules | 96.15 / 87.08 | 0.47 / 5.33 | 231 / 775 |
| outside3, model + checks 9 (release) | 99.18 [98.72, 99.47] | 0.48 | 19 |
| outside3, model + checks 8 | 99.22 [98.77, 99.51] | 0.43 | 18 |
| outside3, model alone | 98.79 [98.25, 99.16] | 0.95 | 28 |
| outside3, rules + checks / rules | 68.11 / 57.97 | 0.91 / 3.03 | 736 / 970 |

**Checks 9 do not beat checks 8 on unseen rows.** They stay the release because the rule written before the test said so; going back now would be choosing on the test. The gain they do have is against damage that N almost never makes (see the spoiled-answer figures above), and for the
rules without a model (93.8% before, 96.2% now, on different rows). The asked target of 99.95% is not reached: 99.92% on our own kind of text, 99.18% on text of other writers. No wrong row was read.
