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

Not downloaded yet.

## Calibration (T-020)

Not run yet. Account balance before any run: 1,250 credits (Plans & Credits page, 16 December 2026).

## Visualize finding (T-024)

Not done yet.

## Model choice (T-042)

Not made yet.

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
- The download helper needs SDK 0.9.0 or later; docs/07 says 0.7.0.
- Another entrant's AutoScientist adapter names `togethercomputer/Qwen3.5-4B`, which is not public, as its base.
  `10_release_check.py` fixes the name, and `--load` fails if any adapter weight does not land on the base.
