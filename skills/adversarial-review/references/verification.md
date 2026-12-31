# Verification

Everything in this review that runs code runs in a **review worktree**: a
separate checkout of the repository in a temporary directory, holding exactly
the code under review. The user's working tree, index, stash and branches are
never touched, so nothing the review does (repro tests, reverts, mutations,
builds) can lose or mix in the user's work.

Commands are written for a POSIX shell (bash, zsh, Git Bash). The `git`
commands are identical in PowerShell; where something differs it says so.
Patches always go through a file (`--output`), never a pipe, because
PowerShell 5 pipes re-encode binary data.

## Setting up (orchestrator, Step 6)

Make a temporary directory **outside** the repository:

```bash
TMP="$(mktemp -d)"; WT="$TMP/review"
```

```powershell
$TMP = Join-Path ([IO.Path]::GetTempPath()) ("review-" + [guid]::NewGuid()); New-Item -ItemType Directory $TMP | Out-Null; $WT = Join-Path $TMP "review"
```

Create the worktree at the right commit, with hooks off so the repository's
checkout hooks don't run:

| Reviewing | Command |
| --- | --- |
| Committed work (a branch, a range `A..B`, `HEAD`) | `git -c core.hooksPath=/dev/null worktree add --detach "$WT" <head commit>` |
| A PR | `git fetch origin pull/<N>/head` and `git fetch origin <base branch>`, then `git -c core.hooksPath=/dev/null worktree add --detach "$WT" FETCH_HEAD`. The base is `git merge-base FETCH_HEAD origin/<base branch>`. Fetch the PR head last, so `FETCH_HEAD` is the PR. |
| Working-tree changes | Worktree at `HEAD` (as for committed work), then apply the changes as below. |

For working-tree changes, write the patch to a file and apply it in the
worktree:

- staged changes only: `git diff --staged --binary --output="$TMP/change.patch"`
- everything uncommitted (the default for unstaged reviews, since unstaged
  changes sit on top of staged ones): `git diff HEAD --binary --output="$TMP/change.patch"`

```bash
git -C "$WT" apply --binary "$TMP/change.patch"
```

Then copy in any untracked files that were included in the review, at the same
relative paths. Never copy `.env` files, credentials, keys or other secrets,
even if tests seem to want them: unit tests that need real secrets aren't unit
tests, and that's worth a finding of its own.

Freeze the code under review as a temporary commit in the worktree. It is
detached from every branch, so no branch moves; the commit simply becomes
unreachable after cleanup:

```bash
git -C "$WT" add -A
git -C "$WT" -c user.name=review -c user.email=review@invalid -c core.hooksPath=/dev/null commit -q --no-verify --allow-empty -m "code under review"
REVIEWED="$(git -C "$WT" rev-parse HEAD)"
```

If the repository has submodules: `git -C "$WT" submodule update --init --recursive`.

### Dependencies

The worktree has the source but none of the local build state. Get it running
the cheapest way that is still correct:

- **.NET:** `dotnet restore` in the worktree. Packages come from the shared
  NuGet cache, so this is usually quick.
- **Node:** if the diff doesn't touch `package.json` or the lockfile, link the
  main checkout's `node_modules` into the worktree
  (`ln -s "$REPO/node_modules" "$WT/node_modules"`; on Windows
  `New-Item -ItemType Junction -Path "$WT\node_modules" -Target "$REPO\node_modules"`).
  Otherwise run the project's install command (`npm ci`, `pnpm install --frozen-lockfile`, ...).
- **Python:** reuse the project's existing virtual environment, but **make
  sure the worktree's code is what gets imported**. An editable install
  (`pip install -e .`) points at the main checkout, so tests run from the
  worktree would quietly test the user's code instead. Put the worktree first
  (`PYTHONPATH="$WT/src:$WT"` or whatever matches the layout) and check with
  `python -c "import <package>; print(<package>.__file__)"` before trusting any
  result.
- **Go, Rust:** module caches are shared; build in the worktree as usual.
- **Anything else:** follow the project's README or CI configuration.

If the tests can't be made to run in reasonable time, say so and stop here:
reproduction and the mediator's test checks are off for this review, with that
reason.

### Finding the test commands

Take them from the project, in this order: the CI configuration
(`.github/workflows/*.yml` and similar), scripts in `package.json`,
`Makefile`/`justfile`/`build.ps1`, then the README. Filtered runs, for
reference:

| Stack | Run selected tests |
| --- | --- |
| .NET | `dotnet test <project> --filter "FullyQualifiedName~<Name>"` |
| pytest | `pytest <file or dir> -k <expr>` |
| Vitest / Jest | `npx vitest run <file>` / `npx jest <file>` |
| Go | `go test ./<pkg> -run '<Regex>'` |
| Rust | `cargo test <name>` |

Run everything from inside the worktree (`cd "$WT"` or the tool's own
project/working-directory option), never from the main checkout.

### Which tests cover the change

"The tests covering the changed files" means, in this order: tests changed or
added by the diff; tests in the test files that mirror the changed files
(`Foo.cs` → `FooTests.cs`, `foo.py` → `test_foo.py`, `foo.ts` →
`foo.test.ts`); then tests that reference the changed types or functions
(search for them). If the whole relevant test project runs in under a couple
of minutes, just run all of it.

## Reproduction (Correctness reviewer)

Correctness writes its repro tests in new files under `review-repro` paths
inside an existing test project of the worktree, runs them filtered to just
those tests, and leaves them in place. Nothing else in the worktree is
modified during the review phase; the other reviewers only read.

## Mediator checks

Run these in order. Each one starts from the frozen state (`$REVIEWED`); go
back to it between checks with:

```bash
git -C "$WT" reset -q --hard "$REVIEWED"
git -C "$WT" clean -fdq
```

(`clean` without `-x` keeps ignored files such as build output and linked
dependencies.)

Budget about 15 minutes for all of it. If the tests are slow, drop the checks
from the bottom of this list first (coverage, then mutations) and say in the
report what was skipped and why.

### 1. Repro tests

Run every repro test that Correctness marked `reproduced`, with the command it
gave.

- Still fails, on the assertion it claims → keep it as `reproduced`.
- Fails for another reason (compile error, setup error) → mark it
  `not_reproducible` and lower the confidence.
- Passes, and the test is a fair test of the claim → the claim is wrong: drop
  the finding.

Copy each reproduced test's code into the finding (it goes into the report),
then delete every repro file and any `review-repro` directories left empty.
Remove what the test runs wrote (`__pycache__/`, `.pytest_cache/` and the like)
with `git -C "$WT" clean -fdq`; `git -C "$WT" status --porcelain` must now be
empty.

### 2. Existing tests

Run the tests covering the changed files at `$REVIEWED`. A test that was
passing before and fails now is a Blocker in its own right, whether or not a
reviewer noticed. Results also confirm or refute reviewers' claims.

### 3. Baseline, for failures only

For each test that failed in check 2 and also exists at the base:

```bash
git -C "$WT" checkout -q --detach <base>
# run only the failing tests
git -C "$WT" checkout -q --detach "$REVIEWED"
```

- Fails at the base too → it was already failing: report it as
  pre-existing, not as a finding against the change.
- Passes at the base → the change broke it.

Then run each failure once more at `$REVIEWED`. If it passes this time, it's
flaky: report it as flaky and don't blame the change for it.

### 4. Revert check

Does each new or changed test actually depend on the change? Only applies when
the diff changes both production code and tests. Split the changed files into
test files and production files, then put the production files back as they
were at the base, keeping the new tests:

```bash
git -C "$WT" checkout -q <base> -- <production files that existed at the base>
# delete production files that the diff added
# run the new and changed tests
```

- A test fails → good, it depends on the change.
- A test that claims to cover the new behaviour still **passes** → it doesn't
  exercise the change. That's a `tests` finding (Should-fix; Blocker if it is
  the only test of a critical path such as auth, money or data changes).
- The tests don't compile because they use code the change added → the check
  is inconclusive for those tests; say so and rely on mutations (check 5).

Reset to `$REVIEWED` afterwards.

### 5. Mutations

Pick 2–4 places in the changed production code where a bug would matter most:
conditions and comparisons, boundaries (`<` vs `<=`), returned values, null or
error checks, arithmetic, a call that must happen. Change one at a time
(flip the condition, shift the boundary, return early, delete the call), run
the tests covering that file, record whether some test failed ("killed") or
none did ("survived"), and restore the file:

```bash
git -C "$WT" checkout -q "$REVIEWED" -- <file>
```

A mutation that doesn't compile doesn't count: pick another. Nor does one
that gives the same result for every input (an equivalent mutation). One that
survives only because the tests' inputs happen to give equal results (`//` →
`/` on an exact multiple, `3.0 == 3`) is a real survivor: the proposed test
uses inputs that tell the two apart. Each survivor is a `tests` finding: say
which change no test noticed and propose the test that would.

If the repository already has a mutation tool configured (Stryker.NET,
StrykerJS, mutmut, cargo-mutants), run it limited to the changed files
instead, with a time limit. Never install one.

### 6. Coverage of the changed lines

Only if coverage is already set up in the project (a coverage collector in the
test project, `pytest-cov` in the dependencies, coverage configured in
Vitest/Jest, `go test -coverprofile`). Never install a tool for this. Run the
covering tests with coverage, then compare the uncovered lines with the
changed lines. Report the share of changed executable lines covered and the
uncovered ranges that matter.

## Cleaning up (orchestrator, Step 8)

Always, even if something above failed:

```bash
rm "$WT/node_modules" 2>/dev/null   # only the link, if you made one; never with -r
git worktree remove --force "$WT"
git worktree prune
rm -rf "$TMP"
```

On Windows remove a junction with `(Get-Item "$WT\node_modules").Delete()`
before removing the worktree, so the main checkout's `node_modules` is not
deleted with it.

Then check `git worktree list` (the review worktree is gone) and
`git status` in the user's checkout (it looks as it did before the review).
