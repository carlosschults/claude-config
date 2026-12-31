Issue #9: Let customers filter their orders by status

Acceptance criteria
- list_orders(orders, status) returns only the orders with that status.
- With no status, list_orders returns every order, as today.
- An unknown status raises ValueError.

Out of scope
- Changing the order the list is sorted in: support relies on oldest first.
