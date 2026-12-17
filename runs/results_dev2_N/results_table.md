Gold: `dev2.jsonl`, 1500 rows, SHA-256 `971f0ae97f0cb6a18d0d2fd1a697d591119aa3feeb44c353b0c1bfa41ef21744`. Percent with Wilson 95% interval.

| System | Safe accuracy | Unsafe error | Schema valid | Exact composition | Right candidate | Refusal precision | Refusal recall | Same generic | Missing |
|---|---|---|---|---|---|---|---|---|---|
| N | 99.53 [99.04, 99.77] | 0.33 [0.14, 0.78] | 100.00 [99.74, 100.00] | 99.74 [99.22, 99.91] | 99.7 [98.8, 99.9] | 99.5 [98.0, 99.8] | 98.9 [97.2, 99.6] | n/a | 0 |
| K | 99.33 [98.78, 99.64] | 0.53 [0.27, 1.05] | 100.00 [99.74, 100.00] | 99.56 [98.97, 99.81] | 99.7 [98.8, 99.9] | 99.5 [98.0, 99.8] | 98.6 [96.9, 99.4] | n/a | 0 |

Difference from `K`, points, paired bootstrap 95% interval:

| System | Safe accuracy | Unsafe error |
|---|---|---|
| N | +0.20 [-0.07, +0.53] | -0.20 [-0.47, +0.00] |

Safe accuracy by slice (n in brackets; slices under 50 rows are not interpreted):

| Slice | N | K |
|---|---|---|
| task: rx (814) | 99.3 [98.4, 99.7] | 99.1 [98.2, 99.6] |
| task: strip (686) | 99.9 [99.2, 100.0] | 99.6 [98.7, 99.9] |
| lang: en (851) | 99.8 [99.1, 99.9] | 99.6 [99.0, 99.9] |
| lang: hi-mixed (428) | 99.3 [98.0, 99.8] | 99.1 [97.6, 99.6] |
| lang: hinglish (221) | 99.1 [96.8, 99.8] | 98.6 [96.1, 99.5] |
| noise: light (236) | 100.0 [98.4, 100.0] | 99.2 [97.0, 99.8] |
| noise: medium (139) | 99.3 [96.0, 99.9] | 99.3 [96.0, 99.9] |
| noise: none (1065) | 99.44 [98.78, 99.74] | 99.34 [98.65, 99.68] |
| noise: smudged (60) | 100.0 [94.0, 100.0] | 100.0 [94.0, 100.0] |
| slice: none (96) | 100.0 [96.2, 100.0] | 100.0 [96.2, 100.0] |
| slice: unseen_brand (801) | 99.5 [98.7, 99.8] | 99.4 [98.5, 99.7] |
| slice: unseen_composition (603) | 99.5 [98.5, 99.8] | 99.2 [98.1, 99.6] |
| kind: ambiguous_product (53) | 98.1 [90.1, 99.7] | 96.2 [87.2, 99.0] |
| kind: composition_incomplete (51) | 100.0 [93.0, 100.0] | 100.0 [93.0, 100.0] |
| kind: no_candidate_match (107) | 97.2 [92.1, 99.0] | 97.2 [92.1, 99.0] |
| kind: not_a_medicine (96) | 100.0 [96.2, 100.0] | 100.0 [96.2, 100.0] |
| kind: resolved (1133) | 99.74 [99.22, 99.91] | 99.56 [98.97, 99.81] |
| kind: unreadable (60) | 100.0 [94.0, 100.0] | 100.0 [94.0, 100.0] |
