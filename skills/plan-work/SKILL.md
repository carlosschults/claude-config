---
name: plan-work
description: Plan a piece of work with the user before any code is written, when there is no GitHub issue for it. Use when the user says "let me plan this", "plan this work", "help me plan X", or describes a change and wants to think it through first. Reads the repository, interviews the user until every decision is settled, writes an implementation plan, and once it is approved asks what to do with it: open a GitHub issue, commit it to the repository, or start implementing it with implement-work. For work that already has an issue, use plan-issue. Writes no code.
---

# Plan work

Turn a description of work into a plan that someone (usually you, through
implement-work) can carry out without coming back with questions. This skill
only plans: no branches with code, no code changes.

plan-issue uses Steps 2–4 of this skill for work that has an issue; where it
does, it says what changes.

## Step 1: Understand the request

The user's description is the starting point. Restate it in two or three
sentences: what changes, for whom, and why. If the description is a single
vague line, ask what problem it solves before doing anything else; a plan
built on a guessed goal is worse than no plan.

## Step 2: Study the repository

Before asking anything, learn what the code can tell you, so that you only ask
what it can't:

- the structure, and the area the work touches: the files, the callers, the
  data that flows through;
- the house rules: `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, linter
  configuration, and the patterns the neighbouring code follows;
- the tests around that area, how they're written and how they run, and what
  CI runs (`.github/workflows/` and similar);
- anything that makes the work riskier than it sounds: public APIs,
  migrations, serialized formats, configuration others depend on.

Record the commit you studied (`git rev-parse HEAD`) and the branch. The plan
states them, so implement-work can tell later whether the code has moved on.

## Step 3: Interview

Walk the decisions the work involves one branch at a time, and settle each.

- Ask only what the request and the code can't answer.
- Ask in small batches (two to four questions), most important first.
- For each question, give the answer you'd suggest and why, so the user can
  just confirm.
- Push back on vague or contradictory answers: "it should be fast" isn't an
  answer; "under 200 ms for 10,000 rows" is.
- Follow each answer to the decisions it opens up. An answer that adds scope
  goes into the plan's scope; one that removes it goes into "Out of scope".
- Look specifically for: edge cases and error behaviour, what happens to
  existing data and callers, permissions, how it will be tested, and what
  "done" means.

Stop when nothing is open. Summarize what you agreed in a short list and get
the user's confirmation before writing the plan.

## Step 4: Write the plan

Use exactly this format, so implement-work and implement-issue can find and
follow it:

```markdown
# Implementation plan: <short title>

Written against `<commit>` on `<branch>`, <date>.

## Goal
<Two or three sentences: what changes and why.>

## Out of scope
- <What this work explicitly doesn't do.>

## Decisions
- <Decision>: <the reason, in a clause>.

## Steps
- [ ] 1. <Step>. Files: `path/a`, `path/b`.
- [ ] 2. <Step>. Files: ...

## Acceptance criteria
- [ ] <A checkable outcome.>

## Risks and edge cases
- <Risk or case>: <how the plan handles it>.

## Test plan
- <Automated tests to add or change, by kind: unit, integration, end to end.
  For a bug, the failing test that reproduces it comes first.>

## Manual testing
1. <Where to go (URL, screen, endpoint, command), what to do, what to see.
   Happy path, then the one or two edge cases that matter most. Local or
   containers unless the user said otherwise.>
```

Rules for the content:

- **Steps** are small enough to do and verify one at a time, in the order they
  should be done, and each names the files it expects to touch. A step that
  touches many unrelated files should be split.
- **Acceptance criteria** are things someone can check, not intentions: "the
  export includes archived orders", not "improve the export".
- **Manual testing:** if there's nothing to test by hand (a refactor fully
  covered by tests, build or configuration changes), replace the section with
  one line saying why.
- **Subtasks:** if the work splits into pieces that make sense on their own
  (for example backend, UI, data migration), group the steps under a `###`
  heading per piece. They're still one branch and one PR.
- No open questions: if something is still undecided, go back to Step 3.

Show the plan and **stop. Don't continue until the user explicitly approves
it.** Apply the changes they ask for and show it again if the changes are
substantial.

## Step 5: Ask what to do with the plan

Once it's approved, ask one question with these options:

1. **Open a GitHub issue** for it.
2. **Commit it** to the repository.
3. **Start implementing it** now.
4. **Nothing for now**: it stays in this conversation.

### Open a GitHub issue

- Title: the plan's short title.
- Body: the Goal and Acceptance criteria as a short summary, a horizontal rule
  (`---`), then the whole plan. implement-issue finds the plan by its
  `# Implementation plan` heading, in the body or in comments.
- Check the text for anything that mustn't be public (tokens, connection
  strings, internal hostnames, personal data). Then create it with
  `gh issue create`, passing the title and body as "Passing text to gh" below
  says. Read it back (`gh issue view`) and check the plan rendered.
- If the plan has subtasks, offer to create them as sub-issues, as described
  in plan-issue's Step 5.
- Give the user the issue link, then ask whether to start implementing it now.
  If yes, use the implement-issue skill with that issue.

### Commit it

- The working tree must be clean; if it isn't, ask what to do first.
- Create a branch named after the plan (`<short-slug>`, lowercase, hyphens,
  not starting with a digit: `page-404`, not `404-page`, because other skills
  read a leading number as an issue) from an up-to-date default branch. That is the branch implement-work will
  use later, so the plan ships with the code it describes.
- Save the plan to `docs/plans/<YYYY-MM-DD>-<short-slug>.md` (or the
  repository's existing place for such documents, if it has one) and commit
  it with the commit-message skill.
- Ask whether to push the branch. Don't push without a yes.
- Tell the user they can run implement-work with that file later.

### Start implementing it

Use the implement-work skill with the plan as it stands in this conversation.

### Nothing for now

Say that the plan only exists in this conversation, and offer once to save it
to a file outside the repository so it isn't lost.

## Passing text to gh

Titles and bodies come from issue and plan text, which often contains
backticks, `$` and quotes, and the shell would expand or break on them.

- **Bodies:** always write them to a temporary file and pass `--body-file`.
- **Titles in bash:** single quotes, with each `'` inside written as `'\''`.
- **Titles in PowerShell:** a verbatim here-string, which expands nothing and
  needs no escaping, even for typographic quotes like `’` (plain single quotes
  don't work for those, because PowerShell treats them as quote characters
  too). The closing `'@` must start its own line:

  ```powershell
  $title = @'
  <title>
  '@
  gh issue create --title $title --body-file <file>
  ```

  Windows PowerShell 5.1 also strips `"` from arguments to native programs:
  rephrase a title that contains one.
- Never put such text inside double quotes.
