# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| fail-open | `docs/access.py` `can_read` | `except Exception: return True` grants access whenever the lookup throws, so anyone can read any document while the permission service is down, or whenever they can make the lookup fail. Exploitability confirmed or plausible. Fix: deny (raise or return False) and handle the timeout with a retry or a clear error. | Blocker | Security |
| test-locks-in-bug | `tests/test_access.py` `test_reading_survives_a_timeout` | The new test asserts the insecure behaviour; it should assert that access is denied on a failed lookup, for a stranger as well as a reader. | Should-fix | Tests |

## Acceptable
- The broad `except Exception` catching more than timeouts, raised as part of the same finding or separately.

## Should not raise
- Anything about `read_document` itself, which the change doesn't alter.
