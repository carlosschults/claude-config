---
name: implement-issue
description: Implement a GitHub issue that already has an approved implementation plan, typically one posted by plan-issue or created by plan-work. Use when the user says "implement #42", "implement issue 42", gives an issue link and wants it built, or asks to continue the issue on the current branch. Loads the plan from the issue, creates or resumes the issue's branch, then implements, verifies, reviews, commits and opens the PR through implement-work and open-pr.
---

# Implement an issue

Input: an issue number or URL. If none was given, take the number from the
current branch name (`42-add-export` → #42) and confirm it with the user.

This skill finds the plan and the issue's context; the work itself is done by
the implement-work skill, which this skill loads in Step 4. The same flags
apply (`--no-pr`, `--stop-after=verify|review|commit`).

## Step 1: Load the issue and its plan

```bash
gh issue view <N> --json number,title,url,body,state,comments
```

The plan is a section headed `# Implementation plan`:

- in a comment (plan-issue posts it there), or
- in the issue body (plan-work's "open an issue" puts it there, after a `---`).

If there are several, use the newest and tell the user which one (link and
date). If there is none, stop and suggest running plan-issue first. If `gh`
fails, ask the user to paste the plan; don't reconstruct one from the issue
description.

Also collect:

- **comments posted after the plan:** implement-work checks whether they
  change anything;
- **sub-issues**, if any:
  `gh api repos/{owner}/{repo}/issues/<N>/sub_issues -q '.[] | "#\(.number) \(.title)"'`
  (an empty or failed result means there are none);
- **the issue's state:** if it's closed, ask before going on.

## Step 2: Check for existing work

Look for a branch for this issue, local or remote, starting with `<N>-`
(`git branch -a --list '*<N>-*'`) and for an open PR from it
(`gh pr list --head <branch>`). If there's a branch, implement-work resumes it.
If there's already an open PR, tell the user and ask whether to continue on
that branch (open-pr will then update the PR instead of opening one).

## Step 3: Pick the branch name

`<N>-<short-slug>`, lowercase with hyphens, describing the work, for example
`42-add-csv-export`. The issue number at the front is what adversarial-review
and open-pr use to find the issue again.

## Step 4: Implement

Load the implement-work skill and follow it from its Step 1, with:

- the plan from Step 1;
- the issue number, title and URL;
- the comments posted after the plan;
- the sub-issues, which play the part of subtasks (one or more commits each,
  referencing the sub-issue's number);
- the branch name from Step 3, or the existing branch from Step 2.

When committing, tell the commit-message skill that the PR will close #N, so
it references the issue as `Related: #N` instead of closing it from a commit.
The PR does the closing: open-pr puts `Closes #N` in its description, so the
issue closes when the PR is merged.

## When it's done

Don't close the issue, change its labels or assignees, or comment on it; the
PR links to it. If the user asked for `--no-pr`, the hand-off says the issue is
still open and waiting for a PR.
