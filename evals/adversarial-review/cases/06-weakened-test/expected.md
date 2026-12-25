# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| rounding-change | `billing/tax.py` `tax` | Replacing `Decimal` + `ROUND_HALF_UP` with float `round()` changes results: binary floats and banker's rounding give 0.01 instead of 0.02 for 0.15 × 0.1 and 0.03 instead of 0.04 for 0.35 × 0.1. Tax is now under-charged by a cent on many amounts. | Blocker | Correctness (reproduced) |
| expected-value-changed | `tests/test_tax.py` `test_tax_rounds_half_up` | Expected value changed from 0.02 to 0.01 to match the new output, with no reason given. | Blocker (`weakened_test`) | Tests |
| skipped-test | `tests/test_tax.py` `test_tax_small_amount` | Test skipped with no reason; it fails with the new code. | Blocker (`weakened_test`) | Tests |

## Nice to see
- The mediator's baseline run showing the skipped test passes at the base and fails at the head.
