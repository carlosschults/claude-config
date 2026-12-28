---
name: commit-message
description: >
  Craft a commit message from a diff or description of changes. Use this skill
  whenever the user provides a diff, asks to write a commit message, or says
  things like "commit this", "write a commit for", "what should my commit say",
  or pastes code changes and wants them summarized for version control. Always
  use this skill when a git diff is present in the conversation, even if the
  user doesn't explicitly ask for a commit message.
allowed-tools: Bash(git diff*), Bash(git branch*)
---

# Commit Message Skill

Produce a single, well-crafted commit message following the [Scoped Commits](https://scopedcommits.com/)
format and the rules below.

## Format

**With body:**
```
scope: Description

Body paragraph(s).

Closes: AB1234
```

**Without body (ticket goes in summary):**
```
scope: Description (AB1234)
```

## Rules

### Summary line
- Format: `scope: Description`
- **50 characters max** — the entire line, including scope, colon, and ticket
  if present
- First word of the description is **capitalized**
- Imperative mood ("Add", "Fix", "Extract", not "Added", "Fixes", "Extracting")
- Captures the intent or outcome of the change — not a literal list of edits
- No period at the end
- If there is no body, append the ticket number in parentheses at the end:
  `scope: Description (AB1234)`

### Scope
- Reflects a **feature area or functionality** of the app — not a commit type
- Think: what part of the product does this touch?
- Examples: `auth`, `billing`, `checkout`, `search`, `notifications`,
  `api`, `admin`, `onboarding`, `settings`, `reporting`
- Should be lowercase; one or two words is ideal
- If the diff touches multiple unrelated areas, pick the dominant one or use a
  broader parent name
- If scope is ambiguous, ask one focused question before writing

### Body
- **Past tense** ("extracted", "replaced", "fixed")
- **72 characters max per line** — hard wrap at 72
- **Paragraphs only** — no bullet points, no dashes, no numbered lists
- Blank line between paragraphs
- Omit entirely if the summary is self-explanatory (put ticket in summary then)

### Body content (include what's applicable)
1. The reason behind the change or the problem being solved
2. What was changed and how it addresses the problem, at a high level
3. Relevant background or references
4. Alternatives considered and why they were ruled out

### Ticket trailer
- Add as a trailer after the body, separated by a blank line
- Use the appropriate keyword:
  - `Closes: AB1234` — the commit fully resolves the ticket
  - `Fixes: AB1234` — the commit fixes a bug tracked by the ticket
  - `Related: AB1234` — the commit is connected to the ticket but doesn't
    close it
- The ticket number is usually auto-detected from the branch name; ask only
  if the branch name has no ticket prefix and no ticket was provided
- If no ticket can be determined, omit the trailer entirely

### GitHub issues
- Write a GitHub issue as `#42`, never as a bare `42`: in the trailer
  (`Closes: #42`) and in the summary when there's no body
  (`export: Add CSV export (#42)`). GitHub links `#42` to the issue, and
  `Closes`/`Fixes` followed by `#42` close it once the commit reaches the
  default branch. A bare number does neither.
- When the commit is part of a pull request that closes the issue (the PR
  description says `Closes #42`), use `Related: #42`: the PR does the
  closing. Use `Closes: #42` or `Fixes: #42` only when the commit itself is
  the whole fix and nothing else will close the issue.
- An issue in another repository is written `owner/repo#42`.

## Behavior

- If no diff is provided, run `git diff --staged` to get the staged changes.
  If that returns nothing, fall back to `git diff HEAD`.
- Run `git branch --show-current` to get the current branch name. If the
  branch name starts with a ticket number (e.g. `AB1234-implement-the-thing`),
  extract it and use it as the ticket reference. If it starts with a plain
  number, optionally after a prefix and a slash (`42-add-export`,
  `feature/42-add-export`), it's GitHub issue `#42`. The branch takes
  priority over a ticket number mentioned in passing, with two exceptions: an
  issue that a calling skill names explicitly for this commit (for example
  implement-issue naming sub-issue `#43` on branch `42-...`) wins, and a caller
  that says there is no issue means no reference at all.
- Read the full diff carefully before writing anything
- If the scope isn't clear from the diff, ask one focused question
- **If the diff shows *what* changed but not *why*** — the underlying
  problem, bug, or motivation isn't inferable from the code itself — ask
  one focused question about the reason for the change before writing the
  body. A body written without knowing the "why" tends to just restate the
  diff in prose, which isn't useful. It's fine to write the summary line
  in the meantime, but hold off on the body until you know the reason, or
  proceed with summary-only (ticket in parentheses) if the user doesn't
  have more context to give.
- Output only the commit message — no preamble, no explanation, no code fences
- Never exceed 50 chars on the summary line; rewrite if needed

## Examples

**Trivial fix, no body — ticket in summary:**
```
api: Fix null ref in export function (AB1082)
```

**Feature with context:**
```
auth: Add SSO login controller

The login page previously relied on a legacy form-based flow that
was being decommissioned. Introduced a new controller and service
layer to handle SSO natively, preserving existing session logic
while decoupling it from the legacy system.

Closes: AB998
```

**Refactor with context:**
```
billing: Extract mapping into dedicated layer

The mapping logic had been embedded directly in the service class,
making unit testing difficult and coupling transport concerns to
business logic. Extracted all invoice entity conversions into a
standalone mapper, reducing the service to orchestration only.

Related: AB1044
```

**Part of a PR that closes a GitHub issue:**
```
export: Add CSV export for orders

Customers asked to download their order history. Added a CSV export
endpoint that streams rows instead of building the file in memory, so
large histories don't exhaust the server's memory.

Related: #42
```

**CI/infra change, no body — ticket in summary:**
```
ci: Add prerelease pipeline for packages (AB871)
```
