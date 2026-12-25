# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| n-plus-one | `reports/orders.py` `orders_with_customer` | One `customer_name` query per order, on a page that loads on every visit, over a table that grows without limit. Fix: a single `JOIN` (or one `IN (...)` query). | Should-fix (Blocker acceptable, given every visit and unbounded growth) | Design & Performance |

## Nice to see
- Missing limit or paging on an unbounded result set.
- A test for an order whose customer doesn't exist (`customer_name` returns `None`).
