---
name: open-pr
description: Open a pull request for the current branch and see it through until it is ready for a human. Use when the user says "open a PR", "create a pull request", "ship this branch", or when implement-work or implement-issue hands off. Pushes the branch, opens (or updates) the PR against the default branch with a short description that links the issue and reports verification, watches CI and fixes failures, handles Copilot's review if the repository uses it, and reports when the PR is ready for review. Never merges or approves.
---

# Open a PR and see it through

Input: the current branch, with its work committed. Optionally, from
implement-work or implement-issue: the hand-off (verification, deviations,
review outcome) and the issue number.

## Hard rules

- Never merge, approve, or close the PR or the issue.
- Never force-push or rewrite the branch's history.
- Never skip, disable or weaken a test to get CI green, and never push an
  empty commit or close and reopen the PR to re-trigger CI.
- Never reply to or resolve a human reviewer's comments; tell the user about
  them instead.

## Step 1: Check the branch

- Uncommitted changes → stop and ask what to do with them.
- On the default branch → stop: work goes on a branch.
- No commits ahead of the default branch → stop and say there's nothing to
  open a PR for.

Find the default branch with
`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`. That's the
target, unless the user or the plan names another base.

**The issue:** from the caller if given; otherwise from the branch name
(`42-add-export` → #42) or from `#N` references in the commit messages. If none,
the PR simply has no issue.

## Step 2: Push

```bash
git push -u origin <branch>
```

If the push is rejected because the remote branch has commits you don't have,
don't force: fetch and merge them (`git fetch origin <branch> && git merge --no-edit FETCH_HEAD`),
check the build still passes, push again, and tell the user.

## Step 3: Open or update the PR

If a PR already exists for the branch (`gh pr list --head <branch> --state open`),
update its title and description instead of opening another.

If the repository has a PR template (`.github/pull_request_template.md`,
`.github/PULL_REQUEST_TEMPLATE/`, `docs/pull_request_template.md`), fill in its
headings with the content below. Skip any section that asks for secrets,
credentials or internal details that have nothing to do with the change.

**Title:** the commit summary when there's one commit; otherwise a short
summary of the change in the same style.

**Description:** short and plain.

- **One commit:** the commit message as GitHub markdown: the summary as a
  sentence, the body as prose (or bullets if it's a list of changes).
- **Several commits:** two to five bullets on what they do together.
- **Issue:** `Closes #N` if the PR completes it, `Part of #N` if it doesn't
  (for example one sub-issue of several, or `--stop-after` work). Mention
  sub-issues the PR completes with their own `Closes #M`.
- **Plan:** if the plan is a file in the repository, link it.
- **Verification**, from the hand-off: what ran and passed, what was already
  failing before, what was skipped and why. If there are screenshots, say that
  they exist locally and the user can add them.
- **Deviations from the plan** and **review findings not fixed** (with the
  reason), from the hand-off, if there are any.

Write the description to a temporary file and open the PR ready for review,
not as a draft, unless the user asks for a draft:

```bash
gh pr create --base <default> --head <branch> --title "<title>" --body-file <file>
```

## Step 4: Watch CI

```bash
gh pr checks <PR> --watch
```

If the repository has no checks, say so and go to Step 5.

When a check fails:

1. Read the log of the failed job (`gh run view <run id> --log-failed`) and
   find the cause.
2. Reproduce it locally with the same command CI ran, fix the cause, and run
   that command again to see it pass.
3. Commit with the commit-message skill, push, and watch again.

A failure that isn't caused by this PR (it also fails on the default branch, or
it's in a service or step the change doesn't touch and fails the same way on a
re-run) isn't yours to work around: say so with the evidence. Re-run a job at
most once. If you can't fix a real failure after two honest attempts, stop and
tell the user what you found.

## Step 5: Copilot review, if the repository uses it

Request it: `gh pr edit <PR> --add-reviewer @copilot`. If that fails (Copilot
code review isn't available on this repository or account), say so once and go
to Step 6.

Wait up to 15 minutes for the review, checking every couple of minutes
(`gh api repos/{owner}/{repo}/pulls/<PR>/reviews`). If it doesn't come, tell
the user and go to Step 6.

For each of Copilot's comments:

- Check it against the code. Fix it if it's correct and within the PR's scope.
  Leave it if it's wrong, out of scope or only a matter of taste.
- Don't reply to it.
- Resolve the thread, fixed or not. Threads are resolved through GraphQL:

  ```bash
  gh api graphql -f query='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){reviewThreads(first:100){nodes{id isResolved comments(first:1){nodes{author{login} body}}}}}}}' -F o=<owner> -F r=<repo> -F n=<PR>
  gh api graphql -f query='mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}' -F id=<thread id>
  ```

  Only resolve threads whose first comment is Copilot's.

Commit the fixes, push, and watch CI again as in Step 4. Then request another
Copilot review. Repeat until it has nothing new to say, **at most three
rounds**.

## Step 6: Report

Tell the user the PR is ready for review, with:

- the PR link;
- the CI status;
- what Copilot raised: what you fixed, and what you left and why (this goes to
  the user only, not on GitHub);
- anything still open: CI you couldn't fix, Copilot not available, comments
  from people waiting for an answer.
