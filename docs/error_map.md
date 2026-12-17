# What goes wrong, why, and what fixes it

## Where the first model (B) goes wrong

66 mistakes of the model alone on the 1,500 rows of `dev2`, and what is left after each version of the code checks.

| | Prescription lines (814) | Labels (686) | Safe |
|---|---|---|---|
| B alone | 45 | 21 | 95.6% |
| B + checks 1 | 27 | 18 | 97.0% |
| B + checks 2 | 0 | 8 | 99.5% (written after reading these rows, so not evidence; `dev3` is) |

On a prescription line the job is a rule ("one product left: answer; several: ask") and code applies a rule exactly. On a damaged
label the job is reading, and there the rules alone fail 173 of 686 while the model fails 21.

## The map

Everything here comes from training rows and practice rows (`dev`, `dev2`). No test row was read to write it.

```mermaid
flowchart LR
  subgraph Errors
    E1[Near-miss brand accepted]
    E2[Long or rare ingredient name shortened]
    E3[SR, LA or enteric-coated missed]
    E4[Damaged label misread]
    E5[Refuses less when the instruction is worded another way]
    E6[Composition copied wrongly from the list]
  end
  subgraph Causes
    C1[Few close look-alikes in training]
    C2[528 of 1,511 ingredient names seen]
    C3[3 gastro-resistant rows in 3,000]
    C4[About 60 training steps, loss near 0]
    C5[One fixed instruction]
    C6[A model is copying what code can read]
  end
  subgraph Fixes
    F1[train2 and train3: half the rows hold the closest look-alikes]
    F2[train2 and train3: rows spread evenly over ingredient names]
    F3[train2 and train3: rows spread over forms and release types]
    F4[Explicit recipe: rank 64, batch 8, thousands of steps]
    F5[Instruction wordings from hosted models, code builds the prompt]
    F6[Adaptive Data on the prescription line alone, checked by code]
    F7[Brand check and rule R6 in code]
    F8[Composition read from the chosen line in code]
    F9[Clean labels read by rules]
    F10[Misread name looked up in the ingredient list]
  end
  E1 --> C1 --> F1
  E1 --> F7
  E2 --> C2 --> F2
  E2 --> F10
  E3 --> C3 --> F3
  E4 --> C4 --> F4
  E4 --> F9
  E5 --> C5 --> F5
  C5 --> F6
  E6 --> C6 --> F8
```

## Every tool in the Adaption SDK (0.21.0), and what we did with it

| Tool | Used | What for, or why not |
|---|---|---|
| `datasets.upload_file`, `get_status`, `wait_for_completion`, `download` | yes | Every set goes up raw, so our answers stay exact |
| `datasets.adapt` (rephrase, translate) | yes | Round 1: whole prompts. Round 2: the prescription line alone |
| `datasets.adapt` (preference pairs) | trial, 1 credit | The platform writes both answers. 0 of 60 "chosen" answers were right or in our format |
| `datasets.get_evaluation` | yes | Quality scores before and after, with our own gate beside them |
| `datasets.adapt` (expand) | trial only | 100 similar rows in round 1. They have no known right answer, so code cannot check them and they are not trained on |
| `datasets.augment`, `invent` | no | The same reason: an invented medicine row cannot be checked |
| `datasets.localize` | no | Rewrites content for a region; our rows are already Indian products and names must not change |
| `datasets.extend_trajectories` | no | For multi-turn chats; every task here is one question and one answer |
| `datasets.index`, retrieval | no | The candidates come from the public price lists by code, which also has to be exact |
| `autoscientist.recommend_hyperparams` | yes | Free. It advised 1 epoch at 1e-5 for our rows |
| `autoscientist.create`, `get`, `download` | yes | Every model here |
| `autoscientist` alignment (DPO) | no | Accepts only pairs made on the platform, and the trial shows they would teach wrong strengths |
| `autoscientist` warm start | no | Needs our adapter on Hugging Face first |
| `chat.completions` | yes | Other wordings for the two instructions, from three hosted models |
| `responses`, `stacks`, `tools` | no | For hosting an assistant with connectors. The released model runs on its own, and checks must run in our code |
