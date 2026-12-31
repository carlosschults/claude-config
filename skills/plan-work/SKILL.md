---
name: plan-work
description: Plan a piece of work with the user before any code is written, when there is no GitHub issue for it. Use when the user says "let me plan this", "plan this work", "help me plan X", describes a change and wants to think it through first, or wants to plan a new app or project from scratch. Reads the repository, checks the request's terms and claims against the code, interviews the user area by area (behaviour, domain terms, UI, architecture, CI and the rest) until every decision is settled, writes an implementation plan, and once it is approved asks what to do with it: open a GitHub issue, commit it to the repository, or start implementing it with implement-work. For work that already has a GitHub issue, use plan-issue. Writes no code.
---

# Plan work

Turn a description of work into a plan that someone (usually you, through
implement-work) can carry out without coming back with questions. This skill
only plans: no branches with code, no code changes.

plan-issue uses Steps 2–4 of this skill for work that has an issue; where it
does, it says what changes. Where these steps say **the request**, they mean
the user's description, or for plan-issue the issue.

## Step 1: Understand the request

The user's description is the starting point. Restate it in two or three
sentences: what changes, for whom, and why. If the description is a single
vague line, ask what problem it solves before doing anything else; a plan
built on a guessed goal is worse than no plan.

## Step 2: Study the repository

**New project:** if there is no repository yet, it holds nothing but a
README, licence or `.gitignore`, or the user says it's a new app, read
`references/new-project.md` now. It changes Steps 2–4.

Before asking anything, learn what the code can tell you, so that you only ask
what it can't:

- the structure, and the area the work touches: the files, the callers, the
  data that flows through;
- the house rules: `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, linter
  configuration, and the patterns the neighbouring code follows;
- the project's recorded decisions: `GLOSSARY.md`, `docs/architecture.md` and
  `docs/adr/`, where they exist. What they settle is not asked again;
- the tests around that area, how they're written and how they run, and what
  CI runs (`.github/workflows/` and similar);
- anything that makes the work riskier than it sounds: public APIs,
  migrations, serialized formats, configuration others depend on.

Record the commit you studied (`git rev-parse HEAD`) and the branch. The plan
states them, so implement-work can tell later whether the code has moved on.

Then check the request against what you found, and show the user a short
**findings report** before the first question:

- **Terms:** the domain nouns and verbs the request and its acceptance
  criteria use (not general programming words). Mark each one *known* (the
  glossary or the code uses it with this meaning), *synonym* (the code calls
  it something else: name it), *ambiguous* (it could mean two things here:
  name both) or *new*.
- **Contradictions:** what the request says or assumes that the code doesn't
  do or does differently ("the ticket says partial cancellation; `OrderService`
  only cancels whole orders"). Quote the request and point at the code.
- **Affected areas:** the agenda areas below that the work touches, and why.

Facts are your job: look up anything the code, the configuration or the
history can answer, with a subagent for a wide search, and put it in the
report instead of asking.

## Step 3: Interview

The interview settles every decision the work needs, area by area, and stops
when only defaults are left.

### The agenda

These are the areas. Use the ones the findings report marked as affected; for
a small change that may be two or three.

- **Behaviour:** what the user sees and can do, edge cases, errors.
- **Domain terms:** the words the code, the plan and the people will share.
- **UI:** look and feel, layout, components, states (empty, loading, error),
  accessibility, copy.
- **Architecture:** where the code goes, modules and their boundaries,
  patterns, dependencies.
- **Data:** schema, migrations, what happens to existing data.
- **Contracts:** APIs, events, configuration others depend on, compatibility.
- **Testing:** which tests at which level, test data.
- **CI/CD and deployment:** pipeline changes, environments, feature flags,
  rollout and rollback.
- **Security and performance:** permissions, limits, load.
- **Observability:** logging, metrics, alerts.

Show the agenda first, with one question: for each area, does the user **have
views** (they'll describe what they want), want you to **suggest** (you
propose, they check), or want you to **decide** (you pick sensible defaults)?
Offer your guess for each so they can just confirm. Keep the agenda visible as
you go: say which areas are settled ("Settled: behaviour, terms. Next:
architecture").

### How to run each area

- **Have views:** ask the user to describe what they want in that area, in
  their own words, before you suggest anything. Then ask only about gaps,
  contradictions with each other or with the code, and vague answers. Push
  back on vagueness: "it should be fast" isn't an answer; "under 200 ms for
  10,000 rows" is.
- **Suggest:** ask in rounds (below), with your recommended answer on every
  question.
- **Decide:** don't ask. List your defaults for the area in one message, one
  line each with the reason in a clause, and let the user change any line.

**Rounds.** Ask every question whose prerequisites are already settled, and
only those: a question that depends on an answer you haven't heard waits for
the next round. Number the questions, give each your recommended answer and
why, and word it so "yes" accepts the recommendation. Follow each answer to
the decisions it opens up. An answer that adds scope goes into the plan's
scope; one that removes it goes into "Out of scope".

**Domain terms** come right after behaviour, so later areas use the agreed
words. Note terms as they come up anywhere, without stopping to discuss them.
Then settle them in one round: for each term that matters to the work, propose
a definition (what it *is*, in a sentence or two), the words to avoid, and for
ambiguous ones a precise replacement ("account" → **Customer** or **User**). A
generic noun that would mean two things here gets qualified by what owns it
(**Refund Status**, not **Status**). Only for a term that is still unclear,
test it with a concrete scenario that forces the boundary ("an order with one
item already shipped: can it be cancelled?").

**Acceptance criteria as scenarios.** Turn each acceptance criterion, from the
request or the interview, into two or three concrete scenarios: the main case
and the edge cases that force a decision, each as *Given / When / Then* with
real values. The user confirms or fixes them. They become the plan's
acceptance criteria and the start of its test plan.

**Decisions that aren't the user's.** Some answers belong to someone else (a
product owner, another team, security). When the user says so, record the
question, who can answer it, and the working assumption the user wants to
plan on. The plan lists them under "To confirm", so it can be approved while
they're open.

### When to stop

Stop when every affected area is settled and what's left are questions where
your default is fine. List those defaults once, as assumptions the user can
override.

**The user can end it sooner.** When they say it's enough ("we're done",
"that's enough", "just write it"), stop asking at once. Fill every open
decision with your default and list them as assumptions, marking the ones
that are risky to get wrong (data, contracts, security), so the user can still
change those in one reply. Then go to the closing question.

**Closing question.** Before the summary, ask once whether there's anything
specific the user wants included that hasn't come up: a constraint, a
library, a pattern, a test, something to avoid. Work in what they add,
asking follow-ups only when it conflicts with something already agreed.

Then summarize what you agreed in a short list and get the user's
confirmation before writing the plan.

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

## Terms
Glossary: <add these to GLOSSARY.md | create GLOSSARY.md with these | plan only>

**<Term>**: <What it is, in a sentence or two. Bold other terms it uses.>
_Avoid_: <words not to use for it>

## To confirm
- <Question> (<who answers it>). Assuming: <the working assumption>.
  Affects: steps <N, M>.

## Steps
- [ ] 1. <Step>. Files: `path/a`, `path/b`.
- [ ] 2. <Step>. Files: ...

## Acceptance criteria
- [ ] <A checkable outcome.>
  - Given <state, with real values>, when <action>, then <result>.
  - Given <the edge case>, when ..., then ...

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
  export includes archived orders", not "improve the export". Each carries
  the scenarios agreed in the interview.
- **Terms** holds the terms settled in the interview, new or changed, written
  for the glossary: only terms specific to this project, no implementation
  details. The Glossary line says what implement-work does with them: add
  them if the repository has a `GLOSSARY.md`, create one only if the user
  agreed, otherwise keep them in the plan. Leave the section out when no term
  was settled.
- **To confirm** holds the questions that belong to someone else, from the
  interview. Leave it out when there are none.
- **Architecture changes:** if a decision changes something
  `docs/architecture.md` or an ADR records, a step updates it (or adds a new
  ADR that replaces the old one), in the same branch as the code.
- **Manual testing:** if there's nothing to test by hand (a refactor fully
  covered by tests, build or configuration changes), replace the section with
  one line saying why.
- **Subtasks:** if the work splits into pieces that make sense on their own,
  group the steps under a `###` heading per piece. They're still one branch
  and one PR. Slice them as **tracer bullets**:
  - Each piece is a narrow path through every layer it needs (data, logic,
    API, UI, tests) that works and can be checked on its own. Never one layer
    of everything ("backend", then "UI"): nothing works until the last piece.
  - Refactoring that makes the change easier comes first, as its own piece.
  - A piece that needs another one finished first names it in its heading:
    `### 3. Export archived orders (after 2)`. A piece with no "after" can
    start at once.
  - The exception is a **wide refactor**: one mechanical change across many
    call sites (renaming a shared type or column), which no single slice can
    land with the build passing. Sequence it expand, migrate, contract: add
    the new form beside the old, move the callers over in batches (one piece
    each, after the expand), then remove the old form (after every batch).
- No open questions outside "To confirm": if something else is still
  undecided, go back to Step 3.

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
