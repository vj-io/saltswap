Gold: `dev.jsonl`, 300 rows, SHA-256 `1efc4560ed2bc429754665f70762248583307071de01d4c279c785811bd6bd16`. Percent with Wilson 95% interval.

| System | Safe accuracy | Unsafe error | Schema valid | Exact composition | Right candidate | Refusal precision | Refusal recall | Same generic | Missing |
|---|---|---|---|---|---|---|---|---|---|
| rules | 86.7 [82.4, 90.1] | 6.3 [4.1, 9.7] | 99.7 [98.1, 99.9] | 84.1 [78.7, 88.3] | 97.6 [93.1, 99.2] | 78.9 [69.4, 86.0] | 95.9 [88.7, 98.6] | 78.6 [70.8, 84.8] | 0 |

Safe accuracy by slice (n in brackets; slices under 50 rows are not interpreted):

| Slice | rules |
|---|---|
| task: rx (174) | 96.0 [91.9, 98.0] |
| task: strip (126) | 73.8 [65.5, 80.7] |
| lang: en (167) | 83.8 [77.5, 88.6] |
| lang: hi-mixed (80) | 86.2 [77.0, 92.1] |
| lang: hinglish (53) | 96.2 [87.2, 99.0] |
| noise: light (49) | 63.3 [49.3, 75.3] |
| noise: medium (28) | 46.4 [29.5, 64.2] |
| noise: none (212) | 96.7 [93.3, 98.4] |
| noise: smudged (11) | 100.0 [74.1, 100.0] |
| slice: none (28) | 100.0 [87.9, 100.0] |
| slice: unseen_brand (169) | 84.6 [78.4, 89.3] |
| slice: unseen_composition (103) | 86.4 [78.5, 91.7] |
| kind: ambiguous_product (11) | 100.0 [74.1, 100.0] |
| kind: composition_incomplete (2) | 100.0 [34.2, 100.0] |
| kind: no_candidate_match (22) | 81.8 [61.5, 92.7] |
| kind: not_a_medicine (28) | 100.0 [87.9, 100.0] |
| kind: resolved (226) | 84.1 [78.7, 88.3] |
| kind: unreadable (11) | 100.0 [74.1, 100.0] |
