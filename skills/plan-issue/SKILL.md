---
name: plan-issue
description: Plan the implementation of an existing GitHub issue. Use when the user gives an issue number or link (e.g. "#42", "plan issue 42", a github.com/.../issues/42 URL) and wants to plan how to do it. Reads the issue and its comments, studies the repository, interviews the user until every decision is settled, posts the approved plan to the issue as a comment, and offers to split it into sub-issues. Writes no code. For work without an issue, use plan-work.
---

# Plan an issue

Input: an issue number or URL. If none was given, ask for it. This skill only
plans: implementing is implement-issue.

The interview and the plan format are the plan-work skill's. Load plan-work
and follow its Steps 2–4 where Step 3 below says so.

## Step 1: Read the issue

```bash
gh issue view <N> --comments
```

(or `gh api repos/{owner}/{repo}/issues/<N>` and `.../issues/<N>/comments`).
If `gh` fails or isn't signed in, say so and ask the user to paste the issue.
Never guess what an issue says.

Take from it: the problem, any acceptance criteria (a section with that name,
or a task list), constraints, and decisions already made in the comments. The
newest word wins when comments contradict the description; mention the
contradiction in the interview.

## Step 2: Check for an existing plan

If the body or a comment already contains a `# Implementation plan` heading,
show the user which one (link and date) and ask whether to revise it or start
again. Revising means the interview focuses on what has changed since: new
comments, code changed since its "Written against" commit.

## Step 3: Plan it

Follow plan-work's Steps 2–4 with these differences:

- The issue is the work description: no restating step is needed, but say in
  one or two sentences what you understand the issue to ask for.
- The issue's acceptance criteria are the starting point for the plan's
  Acceptance criteria. Don't drop one without the user agreeing; add any the
  interview produces.
- Add a line under the plan's title: `Issue: #<N>`.

Stop for the user's explicit approval, as plan-work says.

## Step 4: Post the plan

After approval, post the plan as a comment on the issue:

```bash
gh issue comment <N> --body-file <file with the plan>
```

Then read the comment back and check it rendered: headings, the checkboxes,
code blocks. Don't commit the plan to the repository unless the user asks.

## Step 5: Offer sub-issues

If the plan has subtasks (`###` groups of steps) that each make sense on their
own, offer to create them as sub-issues. Skip the offer for small plans where
they would be noise.

If the user agrees, propose the list (a title and a one-line description each)
and wait for approval. Then, for each:

1. Create it: `gh issue create --title "<title>" --body "<description>, part of #<N>"`.
2. Link it as a sub-issue of #N. The API takes the sub-issue's numeric id, not
   its number:
   ```bash
   ID=$(gh api repos/{owner}/{repo}/issues/<sub-issue number> -q .id)
   gh api repos/{owner}/{repo}/issues/<N>/sub_issues -X POST -F sub_issue_id=$ID
   ```
   If the repository doesn't support sub-issues, leave the issues created and
   add a task list to #N instead (`- [ ] #<number>` per sub-issue, in a
   comment).

Sub-issues are for tracking. The whole issue still ships as one branch and one
PR.

## Step 6: Next step

Ask whether to start implementing now. If yes, use the implement-issue skill
with #N. Otherwise, stop.
