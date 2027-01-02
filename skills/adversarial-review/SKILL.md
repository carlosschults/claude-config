---
name: adversarial-review
description: Deep, multi-agent code review of a diff, branch, PR or set of files. Independent reviewer subagents (conventions, design/performance, correctness, tests, and security/compatibility when relevant) each examine the change through one lens, then a mediator verifies their claims by running tests in a throwaway git worktree, checks whether the tests actually exercise the change, and merges everything into one severity-ranked report. Use when the user asks to review a PR, diff or branch, "check this before I merge", "is this ready to merge", "sanity-check this change", "what's wrong with this code", or shares a diff or PR link and wants feedback. Supports --fix, --comment and re-reviews. Drops to a quick single-pass review for small changes in one area that touch no risk area or contract, and to a light pass for changes that can't alter behaviour, such as docs or formatting.
---

# Adversarial review

You are the orchestrator. You do the groundwork once in the main thread, hand the
same material to several reviewers who each look through one lens and can't see
each other's work, and then hand their findings to a mediator who checks them
against the real code and the real test runs before anything reaches the user.

The point of separate subagents is independence: a reviewer who has read the
other reviewers' opinions stops disagreeing with them. So if the Agent/Task tool
isn't available, don't simulate the reviewers one after another in your own
context. Do one honest single-pass review covering all the lenses yourself.
Everything else stays: build the review worktree, run the mediator checks in
`references/verification.md` yourself, and write the report in the format in
`references/mediator.md`, with **Reviewers:** `single pass, no subagents
available: <the lenses that applied>`. In each finding, **raised by** names the
lens that found it.

The exception is when another skill started you in a subagent to keep the
review out of its context. Then do a light pass or quick review as usual, but
if Step 4 says full review, stop there and return only `full review needed:
<why>` with the base and head, so the caller runs the full review itself.

Reference files (read them when you reach the step that needs them):

- `references/reviewers.md`: the reviewer prompts, the shared rules and the
  findings schema.
- `references/verification.md`: the review worktree and every command that runs
  code (repro tests, revert check, mutations, coverage, baseline).
- `references/mediator.md`: how findings are verified, merged, ranked and reported.

## Arguments

Everything is optional:

- **Target:** a PR number or URL, a branch, a commit range, or paths. Without
  one, see Step 1.
- `--fix`: after the report, apply the fixes for Blockers and Should-fix items
  to the working tree (Step 9).
- `--comment`: after the report, post the findings as inline comments on the PR
  (Step 9). Only valid when the target is a PR.
- `--rereview [path]`: compare against an earlier report (Step 2). Implied when
  a saved report for the same branch exists and the user asks to "review again"
  or "check the fixes".
- `--light`: force the light pass regardless of risk.
- `--quick`: force the quick review regardless of risk.
- `--full`: force the full review regardless of risk.
- `--spec <path>`: the plan or spec file that says what the change should do
  (Step 5). A bare path is a review target, never a spec.

## Step 1: Pin down the change, once

Pick the diff in this order:

1. **An explicit range or command** from the user (`main..HEAD`, "what's
   staged", "against release/2.0"): use exactly that.
2. **A PR:** get the diff with `gh pr diff <N>` (or
   `gh api repos/{owner}/{repo}/pulls/<N> -H "Accept: application/vnd.github.diff"`).
   Note the PR's head commit and base branch; the review worktree is built from
   the PR head (`git fetch origin pull/<N>/head`), so the local checkout doesn't
   have to match.
3. **"This branch"** or similar: find the default branch
   (`git symbolic-ref --short refs/remotes/origin/HEAD`, or
   `gh repo view --json defaultBranchRef -q .defaultBranchRef.name`; with no
   remote, whichever of `main` and `master` exists locally, and ask if both or
   neither do) and diff from the merge base: `git diff <default>...HEAD`.
4. **Nothing specified:** look at `git status`.
   - Staged changes → `git diff --staged`.
   - Otherwise unstaged changes → `git diff`, plus any untracked files that
     look like part of the change (show their full contents as new files and
     tell the user you included them).
   - A clean tree on a branch that is ahead of the default branch → ask one
     question, offering `<default>...HEAD` as the first option.
   - Anything else → ask what to review.

Record the **base** (the commit the change is measured against: merge base,
`HEAD` for working-tree changes, PR base) and the **head** (PR head, `HEAD`, or
"working tree"). Verification needs both.

**Leave noise out.** Drop from the diff you hand to reviewers: lockfiles
(`package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `poetry.lock`,
`packages.lock.json`, `Cargo.lock`, ...), generated code (`*.Designer.cs`,
`*.g.cs`, `*.generated.*`, EF migration `*ModelSnapshot.cs`, protobuf output),
vendored directories, minified or bundled assets, and binary files. Keep the
list of what you dropped for the report. Never drop actual migrations, schema
files or API contracts: the Compatibility reviewer needs them. If a dropped
file looks suspicious (a lockfile change that adds a new dependency, a
generated file edited by hand), mention it to the reviewers in one line.

**Line numbers** in every finding refer to the file *after* the change. For
code that the change deletes, cite the old location and mark it `(removed)`.

Produce the diff once and paste it into every subagent prompt. Subagents never
run `git diff` or `gh pr diff` themselves: everyone must review exactly the same
change, even if the working tree moves while they work.

An empty diff after all this means you misunderstood: say so and ask.

**Large changes.** If the filtered diff is still over roughly 1,500 changed
lines or 40 files, don't send it all to every reviewer. Propose to the user a
split into 2–5 groups by module or directory (one question, with your proposed
grouping as the first option). Each group then gets its own reviewer set, and a
single mediator receives all of their findings. If the user would rather review
only part of it, do that and list what was left out.

## Step 2: Load the previous review, if this is a re-review

Saved reports live in the repository's git directory, never in the working
tree: `$(git rev-parse --git-common-dir)/adversarial-review/<branch>/`, one file
per run, named by timestamp. With `--rereview <path>` use that file; with a bare
`--rereview`, or when the user asks to check the fixes, use the newest report
for the current branch. If there is none, say so and run a normal review.

From the previous report, take every finding with its location, severity and
whether the user dismissed it (dismissals are whatever the user said in the
conversation since; if you can't tell, treat it as not dismissed). Reviewers
then get, in addition to the usual material:

- the previous findings, to check whether each was addressed;
- the diff **since the previous review** (`git diff <previous head>..HEAD`, or
  the working tree against it) as the area to focus on, while the full diff
  stays the scope;
- the rule that a dismissed finding is not raised again unless new code makes
  it worse or there is new evidence.

## Step 3: Work out the house standards

Go down this list. Everything a higher tier says outranks the tiers below it,
but keep reading lower tiers for whatever the higher ones don't cover:

1. **Written instructions:** `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`,
   `CODING_STANDARDS.md` and any other file that documents how code is written
   here (a style guide under `docs/`, for example), at the root and in the
   directories the change touches.
2. **Tool configuration:** `.editorconfig`, linter and formatter configs
   (`.eslintrc*`, `ruff.toml`, `pyproject.toml` tool sections, `.stylecop.json`,
   `Directory.Build.props` analyzers, ...). Note what these already enforce so
   reviewers don't spend findings on things a linter catches anyway.
3. **What the code does:** read 2–4 neighbouring files of the same kind
   (including neighbouring tests) for naming, error handling, logging, test
   structure. A pattern most of them follow is the local convention, and
   breaking it is a finding even if the alternative would be fine elsewhere.
4. **General good practice,** only where nothing above says anything.

If a personal skill covers the language's tests (for example
`dotnet-unit-tests` for C#), treat its rules as tier 2 for the Tests reviewer,
below anything the repository itself says.

Write a short summary (a few sentences, saying which tier each point came
from) and paste it into every subagent prompt. Reviewers record that tier in
each finding's `basis`.

**Domain and architecture documents.** Also read `GLOSSARY.md` (or a glossary
under `docs/`), `docs/architecture.md` and the accepted ADRs in `docs/adr/`,
if they exist. They count as written instructions. Pass Conventions,
Design and Correctness the glossary entries for the terms the diff uses or
names (with their _Avoid_ words), and the decisions that cover the areas it
touches. If there are none, say so and they skip these checks.

## Step 4: Decide how deep to go

Judge the **risk**, not the size.

**Light pass** (you review alone, in one pass, same severity scale and report
format, and the report says it was a light pass) when *all* of these hold, or
when the user passed `--light`:

- the change can't alter runtime behaviour: docs, comments, formatting,
  whitespace, renames the compiler fully checks, user-facing copy, pure styling;
- it touches none of the risk areas listed below;
- it changes no configuration that is read at runtime (timeouts, limits,
  connection settings, feature flags, retry policies are behaviour).

**Quick review** when the light pass doesn't apply and *all* of these hold,
or when the user passed `--quick`:

- the change is small and stays in one area: one module or feature, about 50
  changed lines or fewer, not counting tests;
- it touches none of the risk areas and none of the contracts listed below;
- it doesn't change how money is calculated (prices, discounts, tax,
  billing, currency rounding);
- it changes no configuration that is read at runtime;
- it isn't a re-review of a full review.

You review alone, in one pass covering every lens that applies, and you play
every role: you write and run Correctness's repro tests, then do the
mediator's work in `references/mediator.md` (rerun the repro tests,
challenge the Blockers, merge, set the severity, write the report). Still
build the review worktree (Step 6) and do Steps 5 and 8.

Of the mediator checks in `references/verification.md`, run those up to and
including the revert check (repro tests, existing tests, baseline, revert
check), but no coverage. Skip mutations too, except when the revert check is
inconclusive for a test the change adds (it imports code that doesn't exist at
the base): then run one or two mutations on the code that test covers, so a
claim about it rests on a run, not only on reading.

In the report, **Depth:** is `quick review: <why it qualifies, or --quick>`
and **Reviewers:** is `quick review: <the lenses that applied>; skipped:
<lens: reason>`. If the pass shows the change reaches further than it looked,
or you can't settle whether a Blocker is real, say so in the report and offer
a full review. Do the same when `--quick` forced a change the rules above would
send to the full review (a risk area, a contract, money): name the reason in
the Depth line and offer the full review in the Summary.

**Full review** otherwise, or when the user passed `--full`, even for a
one-line change. A one-character change to an authorization check deserves
more scrutiny than 300 lines of documentation.

Reviewers for a full review:

| Reviewer | Runs |
| --- | --- |
| Conventions | always |
| Design & Performance | always |
| Correctness | always |
| Tests | when the change alters behaviour or touches test files |
| Security | when the change touches a risk area (below) |
| Compatibility | when the change touches a contract (below) |

**Risk areas (Security):** authentication or authorization, sessions, secrets,
tokens or credentials, cryptography or randomness used for security, parsing or
deserializing input, building SQL or other queries, shell commands, file paths
or uploads, outbound network calls (SSRF), HTML/template rendering, CORS or
security headers, rate or size limits, logging of security events,
dependency and lockfile changes, CI/CD workflows, Dockerfiles and
infrastructure-as-code.

**Contracts (Compatibility):** public or exported API of a library, HTTP routes
and their request/response shapes, OpenAPI/protobuf/GraphQL schemas,
serialized types (DTOs, JSON property names, enum values that get stored or
sent), database migrations and schema, message or event payloads, configuration
keys and environment variables, CLI flags and exit codes, and feature flags.
A change touches a contract when it renames, removes or changes one. Adding a
new function, route or field breaks no existing caller, so on its own it
doesn't bring in Compatibility.

For each reviewer you skip, write one line in the report saying why.

**Cost.** Conventions and Design & Performance don't need the strongest model:
pass `model: sonnet` to the Agent tool for them. Keep the session's model for
Correctness, Security, Tests and the mediator.

## Step 5: Find the requirements behind the change (for Correctness)

Correctness checks the change against what it was supposed to do: the
requirements (acceptance criteria, or failing those the expected behaviour),
plus the "Out of scope" list and decisions when the source has them. Take
them from the first source that resolves:

1. **The caller:** implement-work passes the approved plan's goal, acceptance
   criteria, decisions and scope. Use those and look no further.
2. **A file the user named** with `--spec`, or in words ("check it against
   docs/plans/...").
3. **A plan or spec file on the branch:** a file the change adds or edits
   under `docs/plans/`, `docs/specs/`, `specs/` or the repository's own place
   for such documents, or one there whose name matches the branch (plan-work
   saves `docs/plans/<date>-<slug>.md`, committed on branch `<slug>`).
4. **A GitHub issue,** found as below.

If more than one resolves and they disagree, use the first and mention the
other in the report's Requirements line.

To find the issue, stop at the first that resolves:

1. The PR description: closing keywords (`Closes #12`, `Fixes owner/repo#12`)
   or a plain issue link.
2. The branch name: a number at the start or after a slash or prefix
   (`12-add-export`, `feature/12-add-export`, `issue-12`, `gh-12`).
3. Commit messages on the branch: closing keywords or `#12`.

Read it with `gh issue view <N> --comments` (or `gh api repos/{owner}/{repo}/issues/<N>`
and `.../issues/<N>/comments`). If it can't be read (no remote, no `gh`, no
access), ask the user to paste it, naming the number you found. The acceptance
criteria are, in order of preference: an `# Implementation plan` (plan-issue
posts one as a comment) by the signed-in user or an `OWNER`, `MEMBER` or `COLLABORATOR`, whose
Acceptance criteria, Decisions and Out of scope sections you take whole; a
section headed "Acceptance criteria" (or similar); a task list
(`- [ ]` items) in the issue body; or, failing all of those, the expected
behaviour as the description and comments state it. Correctness lists which
criteria it derived, so the user can see if it read them wrong.

If nothing resolves, ask once: "I couldn't find a plan, spec or linked issue.
Paste what the change should do, or should Correctness skip checking it
against requirements?"
Take whatever the answer is and move on; never block on it.

## Step 6: Build the review worktree and run the reviewers

Before spawning anyone, create the review worktree as described in
`references/verification.md` ("Setting up"). It holds the code under review as
a temporary commit, so that every test run, repro file and mutation happens
there and the user's own working tree, index and branches are never touched.
If the worktree can't be built or the project's tests can't run in it (no test
setup, dependencies that can't be restored, the user said not to run anything),
note why: reproduction and the mediator's test checks are then off, and the
report says so.

Spawn the selected reviewers **in parallel**, each with a fresh context. Each
gets:

- the filtered diff and the list of dropped files;
- the house-standards summary;
- its own prompt, the shared rules and the schema from `references/reviewers.md`;
- the absolute path of the review worktree (read-only for everyone except
  Correctness's `review-repro` files);
- Correctness also gets the requirements from Step 5, with the "Out of scope"
  list and decisions when there are any (or the instruction to skip them),
  and the reproduction instructions, or the reason reproduction is off;
- for a re-review, the material from Step 2.

Wait for all of them.

## Step 7: Run the mediator

Spawn the mediator with all the reviewers' findings, the diff, the house
standards, the base and head commits, the worktree path and, for a re-review,
the previous findings. Its instructions are in `references/mediator.md`.

## Step 8: Clean up, save, present

1. Remove the review worktree as described in `references/verification.md`
   ("Cleaning up"), even if the mediator failed. Confirm with
   `git worktree list` that it's gone and with `git status` that the user's tree
   looks as it did before; if anything differs, tell the user rather than
   reverting it.
2. Save the mediator's report to
   `$(git rev-parse --git-common-dir)/adversarial-review/<branch>/<UTC timestamp>.md`
   (use `detached` or the PR number as the branch part when there is no branch),
   with a first line recording the base and head commits. It lives inside
   `.git`, so it is never committed.
3. Show the report to the user exactly as the mediator wrote it. Don't
   summarise or soften it.

## Step 9: Optional follow-ups

Only when asked, either by a flag or by the user after reading the report.

**`--fix`:** apply the suggested fixes for every Blocker and Should-fix, in the
user's working tree, one finding at a time. For each one that has a repro test
in the report, add that test to the project's tests first (it becomes the
regression test), then fix, then run it. Skip any fix that needs a decision
only the user can make, and list it. Finish by running the tests that cover the
changed files. Don't commit. Report what was fixed, what was skipped and the
test results.

**`--comment`:** turn the findings into one PR review, posted with
`gh api repos/{owner}/{repo}/pulls/<N>/reviews -X POST`, with `event=COMMENT`
(never `APPROVE` or `REQUEST_CHANGES` unless the user asks), the report's
Summary as the body, and one inline comment per finding on its file and line
(findings on lines outside the diff go into the body). Show the user what will
be posted and wait for their go-ahead before posting.

## Severity and priority, in brief

- **Blocker:** must be fixed before merging.
- **Should-fix:** doesn't block the merge, but should be dealt with soon.
- **Nice-to-have:** a real improvement with little at stake.

Priority, highest first: exploitable security issues and catastrophic
performance; correctness, including unintended breaking changes and weakened
tests; test adequacy; readability and maintainability; adherence to patterns.
The mediator applies this in full (`references/mediator.md`); you need it only
to judge risk in Step 4.
