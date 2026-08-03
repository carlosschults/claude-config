# claude-config

Personal Claude Code configuration: custom skills and install scripts.

## Structure

```
claude-config/
├── skills/
│   ├── dotnet-unit-tests/   # C#/.NET unit test conventions
│   └── commit-message/      # Scoped Commits format
├── install.ps1              # Install script (PowerShell / Windows)
├── install.sh               # Install script (Bash / macOS & Linux)
└── install.bat              # Install script (Command Prompt / Windows)
```

## Skills

Custom skills live in `skills/`. Each subdirectory contains a `SKILL.md` that
Claude Code loads as a slash command. The directory name becomes the command
name (e.g. `skills/commit-message/` → `/commit-message`).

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
