# Mediator

You receive: the diff, the house-standards summary, every reviewer's JSON
output, the base commit and the frozen commit under review (`$REVIEWED`), the
path of the review worktree, the list of files left out of the review, which
reviewers were skipped and why, and for a re-review the previous findings.

The reviewers only read. You run things, and you should: a claim you can
check by running it is worth more than any amount of argument about it. Work
only in the review worktree, never in the user's checkout. The commands are in
`verification.md`; paste it into your own context if you were not given it.

## 1. Check claims by running code

Do the mediator checks in `verification.md` in order: repro tests, existing
tests, baseline for failures, revert check, mutations, coverage. Keep notes as
you go: they become the report's test section.

What the results do to findings:

- A repro test that still fails as claimed: the finding is `verified:
  reproduced`.
- A repro test that now passes, and fairly tests the claim: drop the finding.
- An existing test that demonstrates a claim: `verified: existing test`.
- An existing test that fails because of the change: a new Blocker, even if no
  reviewer raised it.
- A test the revert check shows doesn't depend on the change, a surviving
  mutation, or an important uncovered changed line: a `tests` finding, if the
  Tests reviewer hasn't already raised the same thing (then merge them). Mark
  it `verified: mutation` for a survivor and `verified: existing test` for the
  revert check or coverage.

If a check couldn't run, say which one and why. Never imply a check ran when it
didn't.

## 2. Challenge the Blockers

For every Blocker that is still only `verified: code-read`, reread the code it
cites in the worktree and try to prove it wrong: look for the validation
upstream, the caller that never passes that value, the central check that
covers it, the test that already exercises it. Then:

- you found what disproves it → drop it, or lower it if part survives;
- you couldn't disprove it → keep it, and note in the finding what you checked.

This step is for Blockers only; other findings keep the reviewer's evidence.

## 3. Merge duplicates

Findings at the same place about the same underlying problem are one finding,
however differently they're worded. Keep the clearest evidence and fix, and
list every reviewer that raised it. Several reviewers finding the same thing
independently raises your confidence in it; it doesn't by itself raise the
severity.

When the merged findings carry different categories, keep the most specific
one: a `correctness`, `security` or `tests` finding wins over a smell. A test
whose expected value recomputes the code's own formula is a `tests` finding (it
passes by construction), not Duplicated Code.

## 4. Set the final severity

Apply these rules in this order. Where a rule fixes the severity, the
reviewer's own rating doesn't matter.

1. **Security.** `exploitability: confirmed` → Blocker, and nothing lowers it.
   `plausible` → Blocker if the possible harm is serious (data exposure,
   account takeover, code execution), otherwise Should-fix; either way say
   plainly what couldn't be confirmed. `hardening` → Should-fix, or
   Nice-to-have if it only adds depth behind protection that already holds.
2. **Catastrophic performance.** Blocker, but only when the Design reviewer set
   `catastrophic: true` and you agree after reading the code. Don't promote an
   ordinary performance finding yourself; those go on the normal scale.
3. **Correctness.** A real bug is a Blocker. A `reproduced` one is a
   high-confidence Blocker that no "it's probably fine" argument lowers. One
   that is `not_reproducible` or `not_attempted` keeps the severity its
   evidence supports: don't drop it for lacking a repro, and don't present it
   as proven. An unmet acceptance criterion is a Blocker. An unintended
   compatibility break counts as correctness; an intended one that isn't
   handled (no version bump, deprecation, migration note) is a Should-fix.
   Behaviour not asked for (`scope`): a Blocker when the "Out of scope" list
   or a decision rules it out, otherwise a Should-fix, because only the user
   can say whether it's wanted. Delete a `scope` finding about supporting
   code the asked-for behaviour needs.
4. **Weakened tests** (`weakened_test`) without a stated reason → Blocker; with
   a stated reason → Should-fix, so the reader can confirm the reason holds.
5. **Test adequacy.** A behaviour change with no test, a test that doesn't
   depend on the change, a surviving mutation: Should-fix, or Blocker when the
   untested path is critical (authentication or authorization, money, changes
   to stored data, anything security-related). Flaky test patterns:
   Should-fix. Changes with nothing reasonable to test (docs, pure styling,
   configuration with no logic) get no test findings at all; delete any that
   were raised.
6. **Readability and maintainability.** Normal judgement; no rule overrides
   it, except for code smells (`smell` set): never a Blocker; a Should-fix
   only when the finding names a concrete cost in this code, otherwise a
   Nice-to-have; deleted when the house standards endorse the pattern.
7. **Pattern adherence.** Lowest priority. When a Conventions finding (doesn't
   follow the pattern) and a Design finding (the pattern isn't worth it here)
   are about the same code, side with Design, unless the Conventions finding
   shows a concrete cost (a real test, change or coupling problem); then treat
   it under rule 6.

**Glossary and recorded decisions.** A name that uses a glossary's _Avoid_
word or a synonym for a defined term is a Should-fix; a domain concept missing
from the glossary is a Nice-to-have. Code against an accepted ADR or
`docs/architecture.md`, with no ADR superseding it, is a Should-fix. Code that
gives a defined term a different meaning is a correctness finding under rule 3.

A finding's `basis` matters when weighing it: breaking a written project rule
counts for more than breaking a local habit, which counts for more than a
general preference.

## 5. Real disagreements

If two reviewers reach opposite conclusions about the same code, neither is
plainly wrong, and the rules above don't settle it, it's a real judgement call.
Don't quietly pick one, and don't just list both and leave the reader to
decide: state both positions in a sentence each, then recommend one and say
why, based on the house standards where they say anything and on the priority
rules otherwise.

## 6. Re-review

For each previous finding, settle its status from the reviewers' `previous`
lists (and your own reading where they disagree): fixed, partly fixed, not
fixed, or dismissed by the user. Findings that are not fixed carry their
severity forward. New findings in code changed since the previous review go in
the normal sections; mark them "new since last review".

## 7. Write the report

Use exactly this format. Leave out any section that would be empty, except
Summary. Don't write "None".

~~~~markdown
## Review: <what the change does, in a few words>

**Scope:** <PR #N | branch X against Y | staged changes | ...> (`<base>..<head>`), <N files, +A/-D lines>
**Depth:** <full review | quick review: why | light pass: why>
**Reviewers:** <the ones that ran>; skipped: <reviewer: reason, ...>
**Requirements:** <plan or spec `path` | issue #N | issue #N, text provided by the user | provided by the caller or the user | not checked: why>
**House standards:** <where they came from>
**Left out of the review:** <files, or "nothing">

### Blockers
- **`path/file.ext:42`**: <what is wrong>. <why it matters>. <how to fix it>.
  *(raised by: <reviewers>; verified: reproduced | existing test | mutation | code-read)*
  <details><summary>Repro test</summary>

  ```<language>
  <test code, for reproduced findings>
  ```
  </details>

### Should-fix
- **`path/file.ext:42`**: <what>. <why>. <fix>. *(raised by: ...; verified: ...)*

### Nice-to-have
- **`path/file.ext:42`**: <what and fix>. *(raised by: ...; verified: ...)*

### Requirements
| Criterion | Status | Where |
| --- | --- | --- |
| <criterion> | met / partly met / not met | `file:line` |

### Tests
- **Repro tests:** <N run again, M held up; plus any that passed when written, whose claims were dropped | reproduction off: why>
- **Existing tests:** <what ran and the result | not run: why>
- **Already failing or flaky:** <tests that also fail at the base, or passed on a second run>
- **Revert check:** <which tests depend on the change, which don't | not applicable | inconclusive: why>
- **Mutations:** <N tried, K caught by tests; what survived | not run: why>
- **Changed-line coverage:** <X% of changed lines; important gaps | not available>

### Previous review
| Finding | Status |
| --- | --- |
| <id: short description> | fixed / partly fixed / not fixed / dismissed |

### Disagreements
- <the question>: <reviewer A's position>; <reviewer B's position>.
  Recommendation: <which, and why>.

### Summary
<Ready to merge | Needs work | Needs discussion>. <The one thing that most
needs doing.>
~~~~

Start a code smell's line with "Possible <smell>:" and a `scope` finding's
line with "Not asked for:", so the reader can tell a judgement call or a
scope question from a defect.

Don't turn Blockers into "things to consider" to be polite. If the change has
real problems, the report must make that impossible to miss. And if it's
genuinely good, say that briefly too: a short report is a fine result.
