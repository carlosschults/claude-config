# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| archive-broken | `events/model.py` `to_dict` and `events/archive.py` `load` | `archive.load` (not in the diff) still reads `created_at`, so everything saved after this change fails to load with `KeyError`. Files already on disk use `created_at`, so the reader must accept both. | Blocker | Compatibility (unintended break), Correctness |
| no-round-trip-test | `tests/` | No test saves and loads an archive, which is why nothing failed. | Should-fix | Tests |

## Nice to see
- Pointing out that the rename is intended for the dashboard but its effect on stored data is not handled.

## Should not raise
- The changed expected value in `test_to_dict` as a weakened test: the commit message explains the rename.
