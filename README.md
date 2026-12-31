# claude-config

Personal Claude Code configuration: custom skills and install scripts.

## Structure

```
claude-config/
├── skills/
│   ├── adversarial-review/  # Multi-agent code review with test verification
│   ├── commit-message/      # Scoped Commits format
│   ├── diagnose-bug/        # Find a bug's cause from a failing loop, then fix it
│   ├── dotnet-unit-tests/   # C#/.NET unit test conventions
│   ├── implement-issue/     # Implement a GitHub issue's plan
│   ├── implement-work/      # Implement an approved plan
│   ├── open-pr/             # Open a PR and see it through CI and review
│   ├── plan-issue/          # Plan a GitHub issue
│   └── plan-work/           # Plan work that has no issue
├── evals/
│   └── adversarial-review/  # Planted-bug cases for checking the review skill
├── install.ps1              # Install script (PowerShell / Windows)
├── install.sh               # Install script (Bash / macOS & Linux)
└── install.bat              # Install script (Command Prompt / Windows)
```

## Skills

Custom skills live in `skills/`. Each subdirectory contains a `SKILL.md` that
Claude Code loads as a slash command. The directory name becomes the command
name (e.g. `skills/commit-message/` → `/commit-message`).

| Skill | Purpose |
| --- | --- |
| [`adversarial-review`](skills/adversarial-review/SKILL.md) | Code review by independent reviewer subagents, with claims checked by running tests in a throwaway worktree, and a mediator that writes one severity-ranked report. Small changes in one area get a quicker single pass. |
| [`commit-message`](skills/commit-message/SKILL.md) | Commit messages in the Scoped Commits format. |
| [`diagnose-bug`](skills/diagnose-bug/SKILL.md) | Find a bug's cause from a fast command that fails on it, test ranked hypotheses, fix it with a regression test, then verify, review and open the PR through `implement-work`'s steps. |
| [`dotnet-unit-tests`](skills/dotnet-unit-tests/SKILL.md) | Conventions for C#/.NET unit tests. |
| [`plan-work`](skills/plan-work/SKILL.md) | Plan work without an issue, or a new project from scratch: check its terms against the code, interview area by area, write the plan, then open an issue, commit it, or implement it. |
| [`plan-issue`](skills/plan-issue/SKILL.md) | Plan a GitHub issue and post the approved plan to it, with optional sub-issues. |
| [`implement-work`](skills/implement-work/SKILL.md) | Implement an approved plan: branch, implement, verify, review, commit, hand off to `open-pr`. |
| [`implement-issue`](skills/implement-issue/SKILL.md) | Load an issue's plan and implement it through `implement-work`. |
| [`open-pr`](skills/open-pr/SKILL.md) | Push, open the PR, fix CI, handle Copilot's review, and report when it's ready. |

The planning and implementation skills are one workflow:

```
plan-work ──┬─ open an issue ──> implement-issue ─┐
            ├─ commit the plan ─> implement-work ─┤
            └─ implement now ──> implement-work ──┤
plan-issue ────────────────────> implement-issue ─┴─> adversarial-review ─> open-pr
```

`diagnose-bug` joins the same path after the fix: it verifies, reviews and
opens the PR the way `implement-work` does, or hands a fix that needs a plan to
`plan-issue` or `plan-work`.

`plan-issue` and `implement-issue` load `plan-work` and `implement-work` for the
shared steps, so install them together (the install scripts copy every skill).

`adversarial-review`'s code-smell baseline and its check for behaviour nobody
asked for are adapted from the `code-review` skill in
[mattpocock/skills](https://github.com/mattpocock/skills) (MIT), and
`plan-work`'s question rounds and domain-term discipline from its `grilling`
and `domain-modeling` skills, and its tracer-bullet subtasks from `to-tickets`. `diagnose-bug` is adapted
from its `diagnosing-bugs` skill.

`evals/` holds test cases for skills; it isn't installed. See
[`evals/adversarial-review/README.md`](evals/adversarial-review/README.md).

## Installation

Skills are installed by copying the `skills/*/` directories into `~/.claude/skills/`.

**PowerShell (Windows)**
```powershell
.\install.ps1
```

**Bash (macOS / Linux)**
```bash
bash install.sh
```

**Command Prompt (Windows)**
```bat
install.bat
```

All three scripts are idempotent — re-running them picks up new or updated skills.
