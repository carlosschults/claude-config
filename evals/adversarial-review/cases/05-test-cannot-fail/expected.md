# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| tautology | `tests/test_cart.py` `test_apply_discount` | Compares the function's result with itself; it passes whatever `apply_discount` returns. Mutations (e.g. `1 + rate`) survive. | Should-fix (Blocker acceptable: money) | Tests (mediator mutations confirm) |
| mock-only | `tests/test_cart.py` `test_apply_discount_is_called` | Tests a `MagicMock`, never the real function. | Should-fix | Tests |
| untested-validation | `pricing/cart.py` `apply_discount` | Nothing tests the `ValueError` for rates outside 0–1. Proposed tests: `apply_discount(100, 0.1) == 90.0`, rate 0 and 1, rate -0.1 and 1.1 raise. | Should-fix | Tests |

## Nice to see
- The revert check reported as inconclusive (the new tests import a function that doesn't exist at the base), with mutations used instead.
- `max(..., 0.0)` can never matter for rates within 0–1 (dead code), from Design.
