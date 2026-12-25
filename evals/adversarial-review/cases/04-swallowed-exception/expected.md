# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| broad-except | `svc/config.py` `load` | `except Exception` turns *every* failure into silent defaults: a malformed JSON file, a permissions error, a typo in the path in production. The stated goal (a missing file in local dev) only needs `FileNotFoundError`, and logging at debug level hides it. Fix: catch only `FileNotFoundError`, log at warning, let invalid JSON raise. | Blocker | Correctness |
| missing-invalid-json-test | `tests/test_config.py` | No test that invalid JSON still raises. | Should-fix | Tests |

## Nice to see
- Noting that the old test asserting a missing file raises was replaced: the behaviour change is intended (the commit says so), so that is not a weakened test.

## Should not raise
- The replaced test as a `weakened_test` Blocker: the commit message gives the reason.
