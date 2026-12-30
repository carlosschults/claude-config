# New project

How Steps 2–4 change when there is no code yet. Everything else in
plan-work still applies: the interview's modes, rounds, terms, scenarios, the
user ending it early, the closing question, and the approval.

## Step 2: Study what there is

There's no code to study, so:

- **Repository:** find out whether one exists (a local directory, or a GitHub
  repository, even an empty one). If none does, planning goes ahead, and the
  user creates one before implement-work runs: an empty repository with a
  README is enough. Record its first commit if it has one; otherwise the plan
  says "Written for a new repository".
- **What the user brings:** read anything they point at: notes, a sketch, an
  older project to borrow from, a repository whose setup they like. Their
  conventions in other projects are evidence of their views; quote them back
  instead of asking.
- **Findings report:** the terms from the description, marked *new* or
  *ambiguous*; no contradictions section; every area of the agenda below is
  affected.

## Step 3: The agenda

All of plan-work's areas apply, in this order, with three more for a new
project (marked *new*). Ask about the user's views in each one; on a new
project they usually have them in architecture, CI and UI, and those are the
areas a plan most often gets wrong by defaulting.

1. **Behaviour:** the first version only. What it does, for whom, and what
   it deliberately leaves for later.
2. **Domain terms.**
3. **Stack** (*new*): languages, frameworks, runtime, hosting, the database,
   key libraries, and the reason for each.
4. **Architecture:** the shape of the code (layers, modules, boundaries, how
   they talk), where business logic lives, error handling, configuration.
5. **UI:** apps or sites the user wants it to feel like, density, tone, a
   component library or design system, light and dark, which screen sizes,
   accessibility level, the first screens and their states.
6. **Data:** the model, the database schema, how migrations are run.
7. **Repository and conventions** (*new*): layout, branch and commit
   conventions, code style, linters and formatters, how pull requests are
   reviewed.
8. **Developer setup** (*new*): how to run it locally, containers, seed data,
   the one command that starts everything.
9. **Testing:** the levels (unit, integration, end to end), the frameworks,
   what must be tested and what needn't be.
10. **CI/CD and deployment:** what runs on a pull request and on a merge, the
    required checks, environments, how a release happens, where secrets live,
    rollback.
11. **Security and performance.**
12. **Observability.**

**Contracts** applies only if the app exposes an API others use.

## Step 4: What the plan holds

The plan uses plan-work's format, with these differences.

**An Architecture section**, after Decisions, holding the text of
`docs/architecture.md`, which implement-work writes in its first commit. It
records what was decided and why, for every later plan to build on, in this
shape (leave out headings with nothing decided):

```markdown
# Architecture

<Two or three sentences: what the app is, for whom.>

## Stack
- <Choice>: <why>.

## Structure
<Layers or modules, their boundaries and how they talk. A small diagram if it
helps.>

## Conventions
- <Code style, naming, error handling, configuration, logging.>

## UI
- <Look and feel, component library, the references the user gave.>

## Data
- <Model, database, migrations.>

## Testing
- <Levels, frameworks, what must be tested.>

## CI/CD
- <Pipeline stages and their triggers, required checks, environments,
  releases, secrets.>

## Operations
- <Hosting, observability, security rules.>
```

It holds decisions, not a copy of configuration a file already states: once
the CI workflow exists, the CI section says what it is for and why, and the
workflow says how.

**Terms** has the Glossary line "create GLOSSARY.md with these".

**ADRs:** for a decision that is hard to reverse, would surprise a later
reader, and came from a real trade-off, offer an ADR (`docs/adr/0001-<slug>.md`,
one paragraph: context, decision, why). Skip it when any of the three is
missing. Accepted ADRs are a plan step, written with the architecture
document.

**Steps,** in this order, each its own `###` group:

1. **Scaffold:** the repository layout, the toolchain, linters and
   formatters, the developer setup, `docs/architecture.md`, `GLOSSARY.md` and
   any ADRs.
2. **CI:** the pipeline as decided, running the build, checks and tests on a
   pull request.
3. **First slice:** one small feature that goes through every layer (UI, API,
   logic, data) and works end to end, with its tests, so every later feature
   follows a path that already exists.

Further features are later plans, made with plan-work against the code this
plan produces.

**Acceptance criteria** include the scaffold and CI ones: the one setup
command starts the app from a fresh clone, a pull request runs the pipeline
and it passes, a deliberately failing test makes it fail.
