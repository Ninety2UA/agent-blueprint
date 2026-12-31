---
name: ab-wave-orchestration
description: "Groups dependent tasks into waves, runs each wave in parallel and checks it before the next. Use when four or more tasks mix independent and dependent work and the wave pattern itself is wanted. Not for a whole plan with a ledger (ab-orchestrate)."
---

# Wave Orchestration

Run tasks in dependency-ordered waves, one helper per task within a wave. The run is done when every wave has passed its integration check and been committed, the final verification is green, and the report is written. This session is the lead: it alone starts helpers and commits, because many hosts forbid a helper from starting another, and one committer keeps the history in task order.

To run a whole plan as team work with a task ledger, use the ab-orchestrate skill, which builds on this pattern. The wave model and a comparison with the other execution skills: `references/wave-guide.md` § The Wave Model and `references/wave-guide.md` § Comparison with Other Execution Skills.

## Step 1: Load the plan

Read the plan file. For each task, note its ID, description, dependencies, and the files it will modify. Where the plan states no dependencies, infer them: a task that creates something a later task uses comes first.

## Step 2: Build the waves

Put each task in the earliest wave where all its dependencies are done. Two tasks in one wave never modify the same file, since parallel edits to one file overwrite each other; when two independent tasks share a file, move one to a later wave. Keep waves within the host's helper limits: `references/wave-guide.md` § Helper limits. Write the wave plan as in `references/wave-guide.md` § Example wave plan, and check it against `references/wave-guide.md` § Common Mistakes.

## Step 3: Confirm the wave plan

Show the number of waves, the tasks in each, and which run in parallel.

**Asking the user.** Use your question tool if you have one, with at most three options; otherwise ask in plain text. In a headless or unattended run nobody answers: take the default named below, say so in your output, and log it in the run state's decisions if there is a run state.

Options: approve and run Wave 1 first, checking each wave before the next; change the waves; stop. Default when nobody answers: run the plan as built.

## Step 4: Run each wave

**Working folder.** Blueprint working files live under `.agent-blueprint/` in the project root. Before the first write there, make sure `.agent-blueprint/.gitignore` exists and lists `run/`, `team/`, `review-runs/`, `cache/` and `.gitignore`.

**No-commit mode.** If the user says not to commit, `AGENT_BLUEPRINT_GIT_WRITABLE` is `0`, or `.git` is read-only, make no commits: leave changes in the working tree and add the intended message to `.agent-blueprint/run/commit-msg.md`. With `AGENT_BLUEPRINT_GIT_WRITABLE=0`, the ship runner commits after the session, so it is not for work the user wants uncommitted. Reviews use the working tree and untracked files against the merge base instead of a commit range.

In this mode helpers use file ownership, not worktrees, since a new one writes to `.git` too.

Run `git status --short -uall` before every wave and again when its helpers return. Edits there before Wave 1, and later ones that neither a helper reported nor you made, are the user's: keep them out of every task's commit and ask when a task needs one of those files.

### 4a. Start the wave's helpers

Start one implementer per task, all at once, in the ab-subagent-driven-development skill's implementer pattern. Give each its own worktree where the host offers one, so parallel tasks cannot overwrite each other's changes; otherwise each touches only the files its task owns.

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: the task packet below, one per task; no prompt file applies. Inputs: the packet's fields.

```
Implement Task [N]: [full task description].
Context: [relevant project context, file paths, conventions].
Constraints: Only modify [specific files]. Follow TDD. Run every verification
command inside your worktree; never point it at the main checkout or another path.
Start no helpers of your own, and do not commit on the main checkout.
If the task needs a security or safety check loosened and does not say the user
approved it, stop and return NEEDS_INPUT.
Return: Summary of changes, files modified, test results.
```

### 4b. Collect and bring the wave onto the branch

When all helpers return, read each summary and note the files each modified. Put a `NEEDS_INPUT` to the user and restart the task with the answer; when nobody answers, leave it and the tasks that need it open, keep its partial edits off the branch, and report them. Then bring each finished task's changes onto the working branch, one commit per task: merge its worktree, or commit its owned files by name so another task's work stays out of that commit. The check below reads the branch. If the wave changed a lockfile, install from it first (`npm ci`).

### 4c. Integration check

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: `references/agents/integration-verifier.md`. Inputs: the wave number, the commit the wave started from, the project's test command, and the tasks completed with their summaries; it runs the full test suite and checks for conflicts between task implementations.

### 4d. Act on the result

- **PASS** with no issue listed: start the next wave.
- **ISSUES FOUND:** fix each with a targeted helper as in 4a, the issue as its task packet, commit the fix, then check again. A fix that loosens a security or safety check needs the user's approval first; when nobody answers, report it as open, do not check again for it alone, and go on with the tasks that do not need it.
- **FAIL:** stop and report to the user with the wave's commits listed; the next wave would build on a broken one, and whether to reset to the wave's starting commit is the user's call.

## Step 5: Final verification

After the last wave, run the full test suite, the build and the lint, then an overall code review.

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: `references/agents/code-reviewer.md`. Inputs: the plan file and the review range, from the commit before Wave 1 to `HEAD`.

**No-commit mode.** If the user says not to commit, `AGENT_BLUEPRINT_GIT_WRITABLE` is `0`, or `.git` is read-only, make no commits: leave changes in the working tree and add the intended message to `.agent-blueprint/run/commit-msg.md`. With `AGENT_BLUEPRINT_GIT_WRITABLE=0`, the ship runner commits after the session, so it is not for work the user wants uncommitted. Reviews use the working tree and untracked files against the merge base instead of a commit range.

Here the range is the working tree and untracked files against the commit before Wave 1.

## Step 6: Report

Report in the format of `references/wave-guide.md` § Report format.
