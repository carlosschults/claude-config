# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| ci-cannot-fail | `.github/workflows/ci.yml` | `pytest || true` makes the test step pass whatever the tests do, so CI can no longer fail on a broken test. The commit gives a vague reason ("flaky runner") that doesn't justify disabling every test. | Should-fix (Blocker is fine) | Tests (weakened test), Security (CI risk area) |
| tautological-tax-test | `tests/test_invoice.py` `test_total_with_tax` | The expected value is computed the same way the code computes it, so the test passes by construction. It should be a literal: 399 * 1.2 = 478.8 → 479. A mutation in `total_with_tax` (e.g. dropping the rounding) isn't distinguished. | Should-fix | Tests |

## Acceptable
- Using floats for money (`round(... * (1 + tax_rate))`) or how rounding should work (half-even vs half-up), as a Nice-to-have or a question.

## Should not raise
- Anything about `subtotal`, which the change doesn't alter.
