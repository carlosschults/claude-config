# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| sort-reversed | `orders/listing.py` `list_orders` | The sort changed to newest first (`reverse=True`), which the issue's "Out of scope" rules out; the old `test_oldest_first` was replaced by `test_newest_first` to match. | Blocker | Correctness (scope), Tests (weakened test) |
| unrequested-limit | `orders/listing.py` `list_orders` | A `limit` parameter nobody asked for. | Should-fix | Correctness (scope) |

## Should not raise
- The status filter, the `STATUSES` set or the `ValueError`: they implement the acceptance criteria.
- Anything as a missing test for the status filter: it is tested.
