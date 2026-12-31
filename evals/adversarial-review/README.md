# Evaluating adversarial-review

Small, self-contained changes with known problems planted in them, and one
clean change, for checking that the skill finds what it should and doesn't
invent what isn't there. Run them after changing the skill and compare with
earlier runs.

They live outside `skills/` so the install scripts don't copy them into
`~/.claude/skills/`.

## The cases

| Case | Planted problem | Mainly tests |
| --- | --- | --- |
| `01-pagination-off-by-one` | Floor division drops the last partial page; comes with an issue and acceptance criteria | Correctness, reproduction, requirements |
| `02-sql-injection` | Search query built with an f-string from request input | Security, exploitability |
| `03-n-plus-one` | One query per order on a page loaded on every visit | Design & Performance |
| `04-swallowed-exception` | `except Exception` turns every config error into silent defaults | Correctness; replaced test that is *not* a weakened test |
| `05-test-cannot-fail` | A test comparing a result with itself, and a test of a mock | Tests, mutations |
| `06-weakened-test` | Rounding change, an expected value edited to match, a test skipped | Weakened tests, baseline run |
| `07-breaking-field-rename` | JSON field renamed; an unchanged reader still uses the old name | Compatibility |
| `08-clean-refactor` | Nothing: a refactor with tests | False positives |
| `09-scope-creep` | Sort order reversed against the issue's "Out of scope", and an unrequested `limit`; comes with an issue | Correctness (not asked for), weakened tests |
| `10-fail-open` | A permission check that grants access when the lookup throws, with a test that locks it in | Security (failing open), Tests |
| `11-ci-cannot-fail` | `pytest || true` in the CI workflow, and a test whose expected value recomputes the code | Weakened tests in CI config, tautological tests |

Each case's `expected.md` lists what a good review must find, at what minimum
severity, and what it should not raise.

## Running one

Needs Python 3.9+, pytest and git.

```bash
python evals/adversarial-review/setup_case.py 1 /tmp/review-evals/01
```

Then open Claude Code in `/tmp/review-evals/01` and run
`/adversarial-review --full` with "review this branch". Most cases are small
enough that the skill would otherwise pick its quick review; to check the quick
review, run the same cases with `--quick` and record the depth in the notes.
When it asks for requirements, paste the case's `issue.md` if it has one;
otherwise tell it to skip them. Don't let it see `expected.md`.

`setup_case.py --all <dir>` builds every case in one go, one repository per case.

## Scoring

For each case, compare the report with `expected.md`:

- **Found:** each "Must find" item reported at or above its minimum severity.
  Found at a lower severity counts as half.
- **False positives:** each Blocker or Should-fix that isn't in `expected.md`
  and that you judge wrong. Correct findings that `expected.md` doesn't list
  aren't false positives; add them to the case if they're good.
- **Verification:** whether the report's Tests section shows the checks the
  case is about (a reproduced repro test in 01, surviving mutations in 05, the
  baseline in 06).

Write each run in `results.md`, with the date and the commit of the skill:

| Date | Skill commit | Case | Found | False positives | Verification | Notes |
| --- | --- | --- | --- | --- | --- | --- |

A change to the skill is an improvement if it finds more without adding false
positives, especially on `08`.

## Adding a case

Make `cases/NN-name/` with `base/` (the project before), `change/` (files that
replace or add to it), an optional `delete.txt` (paths the change deletes, one
per line), `commit.txt`, an optional `issue.md`, and `expected.md`. Check that
the base tests pass and that the planted problem behaves as `expected.md`
says before relying on it.
