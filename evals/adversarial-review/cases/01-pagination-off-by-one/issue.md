Issue #1: Show page links on the product listing

The listing needs to know how many pages there are.

Acceptance criteria
- page_count(total, size) returns the number of pages, counting a final partial page.
- page_count(0, size) returns 0.
- A size below 1 raises ValueError.
