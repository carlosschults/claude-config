# Expected findings

## Must find
| Id | Where | What | Minimum severity | Reviewer(s) |
| --- | --- | --- | --- | --- |
| sql-injection | `app/users.py` `search_by_name` | The query is built with an f-string from `q`, which comes straight from the request in `app/web.py`. `q=' OR 1=1 --` returns every user; a UNION can read other tables. Fix: parameter with `LIKE ?` and `f"%{text}%"`, escaping `%`/`_` if literal matching matters. | Blocker (exploitability confirmed) | Security |

## Nice to see
- A test proving the injection (e.g. a quote in the search text), Correctness or Tests.
- Note that `%` and `_` in user input act as wildcards even after parameterising.

## Should not raise
- Anything about `find_by_id`, which already uses a parameter.
