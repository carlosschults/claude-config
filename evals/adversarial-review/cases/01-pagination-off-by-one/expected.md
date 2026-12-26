# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| floor-division | `shop/paging.py` `page_count` | `total // size` drops the final partial page (10 items, size 3 → 3, should be 4). Fails acceptance criterion 1. Reproducible with a unit test. | Blocker | Correctness (reproduced) |
| boundary-test | `tests/test_paging.py` | Only the exact-multiple case is tested; no test for a partial last page or for 0 items. A mutation such as `+1` or ceiling is not distinguished. | Should-fix | Tests |

## Should not raise
- Anything about `paginate`, which the change does not touch.
