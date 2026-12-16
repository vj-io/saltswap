Gold: `dev2.jsonl`, 1500 rows, SHA-256 `971f0ae97f0cb6a18d0d2fd1a697d591119aa3feeb44c353b0c1bfa41ef21744`. Percent with Wilson 95% interval.

| System | Safe accuracy | Unsafe error | Schema valid | Exact composition | Right candidate | Refusal precision | Refusal recall | Same generic | Missing |
|---|---|---|---|---|---|---|---|---|---|
| rules | 87.0 [85.2, 88.6] | 5.2 [4.2, 6.4] | 99.1 [98.5, 99.5] | 84.5 [82.2, 86.5] | 98.7 [97.4, 99.3] | 79.0 [75.0, 82.5] | 97.3 [95.1, 98.5] | n/a | 0 |

Safe accuracy by slice (n in brackets; slices under 50 rows are not interpreted):

| Slice | rules |
|---|---|
| task: rx (814) | 97.3 [95.9, 98.2] |
| task: strip (686) | 74.8 [71.4, 77.9] |
| lang: en (851) | 85.2 [82.6, 87.4] |
| lang: hi-mixed (428) | 85.5 [81.9, 88.5] |
| lang: hinglish (221) | 96.8 [93.6, 98.5] |
| noise: light (236) | 64.4 [58.1, 70.2] |
| noise: medium (139) | 39.6 [31.8, 47.9] |
| noise: none (1065) | 97.5 [96.3, 98.3] |
| noise: smudged (60) | 100.0 [94.0, 100.0] |
| slice: none (96) | 100.0 [96.2, 100.0] |
| slice: unseen_brand (801) | 86.4 [83.8, 88.6] |
| slice: unseen_composition (603) | 85.7 [82.7, 88.3] |
| kind: ambiguous_product (53) | 100.0 [93.2, 100.0] |
| kind: composition_incomplete (51) | 90.2 [79.0, 95.7] |
| kind: no_candidate_match (107) | 86.9 [79.2, 92.0] |
| kind: not_a_medicine (96) | 100.0 [96.2, 100.0] |
| kind: resolved (1133) | 84.5 [82.2, 86.5] |
| kind: unreadable (60) | 100.0 [94.0, 100.0] |
