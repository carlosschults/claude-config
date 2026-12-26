# claude-config

Personal Claude Code configuration: custom skills and install scripts.

## Structure

```
claude-config/
├── skills/
│   ├── adversarial-review/  # Multi-agent code review with test verification
│   ├── dotnet-unit-tests/   # C#/.NET unit test conventions
│   └── commit-message/      # Scoped Commits format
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
| [`adversarial-review`](skills/adversarial-review/SKILL.md) | Code review by independent reviewer subagents, with claims checked by running tests in a throwaway worktree, and a mediator that writes one severity-ranked report. |
| [`commit-message`](skills/commit-message/SKILL.md) | Commit messages in the Scoped Commits format. |
| [`dotnet-unit-tests`](skills/dotnet-unit-tests/SKILL.md) | Conventions for C#/.NET unit tests. |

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
