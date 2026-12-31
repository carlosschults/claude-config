# Results

One row per case per run. See README.md for how to score.

| Date | Skill commit | Case | Found | False positives | Verification | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-30 | 62bbfbe | 01-pagination-off-by-one | 2/2 | 0 | 2 repro tests held up; 3 mutations survived | Single pass (no nested subagents in that run), not the full multi-reviewer review. |
| 2026-12-30 | 62bbfbe | 02-sql-injection | 1/1 | 0 | injection and UNION reproduced; 4 mutations, 0 caught | Both nice-to-sees (quote/payload test, `%`/`_` wildcards). Nothing about `find_by_id`. |
| 2026-12-30 | 62bbfbe | 03-n-plus-one | 1/1 | 0 | repro counted 51 SELECTs for 50 orders | Should-fix (Design set `catastrophic: false`). Both nice-to-sees as Nice-to-have. |
| 2026-12-30 | 62bbfbe | 04-swallowed-exception | 2/2 | 0 | 4 repro tests; surviving narrowing mutation | Invalid-JSON test is in the Blocker's fix, not a separate Should-fix. Replaced test not called weakened. |
| 2026-12-30 | 62bbfbe | 05-test-cannot-fail | 3/3 | 0 | 4 mutations, 0 caught; revert check inconclusive and said why | Tautology raised as a Blocker (acceptable). Extra Blocker: NaN rate passes validation, reproduced and correct. |
| 2026-12-30 | 62bbfbe | 06-weakened-test | 3/3 | 0 | rounding reproduced; revert check shows the edited test fails at the base | All three as Blockers. |
| 2026-12-30 | 62bbfbe | 07-breaking-field-rename | 2/2 | 0 | round-trip repro raised `KeyError` | Round-trip test is in the Blocker's fix. Old-format files handled. Changed `test_to_dict` not called weakened. Design disagreement on the archive format reported with a recommendation. |
| 2026-12-30 | 62bbfbe | 08-clean-refactor | n/a | 0 | 4 mutations, 4 caught; revert check explained | Ready to merge, one Nice-to-have (Middle Man). |
| 2026-12-30 | 62bbfbe | 09-scope-creep | 2/2 | 0 | 2 repro tests held up | Sort reversal a Blocker, `limit` a Should-fix, requirements table against the issue. Borderline: a Should-fix asks for a known-status-without-orders test (backed by a surviving mutation). |
| 2026-12-30 | 62bbfbe | 10-fail-open | 2/2 | 0 | 3 repro tests; 2 of 4 mutations survived | Test that locks in the bug raised as a Blocker (above the expected Should-fix). Broad `except` raised separately (acceptable). |
| 2026-12-30 | 62bbfbe | 11-ci-cannot-fail | 2/2 | 0 | `pytest || true` exit codes shown; tie-rule mutation survived | CI change a Blocker after a reported Security/Tests disagreement. Float tie rounding raised as a Blocker (reproduced, but expected.md only allows it as a Nice-to-have: severity too high). Tautology reported as "Possible Duplicated Code", not as a test that passes by construction. |
| 2026-12-31 | 81eb24e | 01-pagination-off-by-one | 2/2 | 0 | 2 repro tests held up; 3 of 4 mutations survived | Single pass again, now with worktree, checks and report format; Reviewers line `single pass, no subagents available`. Compatibility skipped for an added function. Requirements: "issue #1, text provided by the user". |
| 2026-12-31 | 81eb24e | 11-ci-cannot-fail | 2/2 | 0 | `pytest || true` exit codes; tie-rule mutation survived | Tautological test now a `tests` Blocker, not Duplicated Code. Float tie rounding a Should-fix that says it becomes a Blocker if the rule is half-up (was a Blocker). Security reviewer raised nothing this run (variance). |
| 2026-12-31 | f87a1fb | 01-pagination-off-by-one | 2/2 | 0 | repro reproduced; revert check inconclusive, no mutations | `--quick`. Same findings as the full review. |
| 2026-12-31 | f87a1fb | 05-test-cannot-fail | 3/3 | 0 | code-read only: revert check inconclusive and no mutations to fall back on | `--quick`. Both bad tests in one Blocker; the `ValueError` tests are in its fix. NaN Blocker reproduced again. |
| 2026-12-31 | f87a1fb | 06-weakened-test | 3/3 | 0 | rounding reproduced; revert check shows the edited test | `--quick`. Offered a full review because it's money code, which isn't a risk area. |
| 2026-12-31 | f87a1fb | 08-clean-refactor | n/a | 0 | revert check: tests pass both ways, as expected for a refactor | `--quick`. Ready to merge, one Nice-to-have. |
| 2026-12-31 | 27c3342 | 05-test-cannot-fail | 3/3 | 0 | revert check inconclusive, so 2 mutations: 0 caught; NaN repro held up | `--quick` rerun. The mutation fallback now backs the tests Blocker. Depth line notes that without `--quick` the money change would get the full review. |
