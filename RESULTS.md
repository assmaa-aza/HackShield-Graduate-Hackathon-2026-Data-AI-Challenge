# VeriClaim prototype results

Measurements below are from the repository's four official synthetic cases, run locally in deterministic offline mode. They describe only this four-case development pack and are not a population-level accuracy or fraud-performance estimate.

| Claim | Expected decision / route | Actual decision | Correct | Time | Notes |
|---|---|---|---|---|---|
| CLM-SYN-001 | covered / automatic | covered | yes | 109.275 ms | C-01 and C-05 are present; low heuristic risk. |
| CLM-SYN-002 | undetermined / human review | needs_human_review | yes | 26.455 ms | No repair estimate; C-03 drives review; no fraud signal. |
| CLM-SYN-003 | undetermined / fraud review | needs_human_review | yes | 186.396 ms | Declared 9,800 vs shared estimate 1,850 EUR; high heuristic band; review, no accusation. |
| CLM-SYN-004 | not_covered / automatic | not_covered | yes | 18.455 ms | Decision cites verified exclusion C-02. Shared estimate is not used for mechanical-claim consistency. |

One local run on Python 3.14.6; per-case time covers deterministic processing and report object construction (not process startup or disk writing). Total measured pipeline time: 340.581 ms. These timings are a single run and are not a latency benchmark. `python -m unittest discover -s tests -v`: 9 tests passed, 0 failed (1.937 s test-suite wall time in the successful run).

Operational expected disposition matched: 4/4 when the dataset's `undetermined` coverage label is interpreted as human review. Literal coverage-token match: 2/4, because the two expected `undetermined` cases are represented with the required output token `needs_human_review`.

## Heuristic and assumptions

- Amount mismatch contributes 0.6; date mismatch contributes 0.4. Bands: low <0.3, medium 0.3–<0.6, high >=0.6. These are prototype rules, not calibrated fraud probabilities.
- Collision repair evidence is considered missing when no estimate amount can be extracted; this routes to review under C-03.
- The synthetic claims identify dates, types, policy IDs and estimated amounts. The starter does not include a policy PDF per claim, so the bundled synthetic contract and policy JSON are used.
- The provided images are labeled SVG illustrations, not photographs. The prototype reads their textual labels and does not assess real damage imagery.
- No LLM, cloud service, cost estimate, or performance claim is included.

## Limitations and next steps

Four visible development labels are not a hidden evaluation set. Fraud precision/recall, false-positive rate, general image quality, PDF parsing quality, and real-world accuracy cannot be inferred. Next: add independently authored perturbation cases, test malformed and oversized files, and validate on a held-out synthetic set.
