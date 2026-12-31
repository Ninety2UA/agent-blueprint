---
name: ab-add-tests
description: "Backfills tests for existing code that has none, ranking the gaps by risk. Use when the user asks to add tests or raise coverage, or a module, file or recent change has none. Not for tests written along with new code (ab-test-driven-development)."
argument-hint: "[optional: file or module to analyze]"
---

# Add Tests — Test Gap Analysis and Generation

Find the riskiest untested paths in existing code, fill the gaps the user approves with behavioral tests, and finish with every test passing and the new tests committed.

## Step 1: Analyze Gaps

The target is the file or module the user named. If no target was specified, analyze the files changed in the last 5 commits:
```bash
git diff --name-only HEAD~5 HEAD | grep -v test | grep -v spec
```

Hand the analysis to the test-gap-analyzer helper.

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: `references/agents/test-gap-analyzer.md`. Inputs:

```
Task: Analyze test coverage for [target].
Focus on: [specific module if provided, otherwise the most recently changed files]
Return: Prioritized list of untested code paths with generated test code.
```

## Step 2: Review Findings

Present the helper's findings to the user:
- Critical gaps (untested error paths, security-related code)
- High-priority gaps (core business logic)
- Medium/low gaps (utilities, helpers)

Then ask which gaps to fill.

**Asking the user.** Use your question tool if you have one, with at most three options; otherwise ask in plain text. In a headless or unattended run nobody answers: take the default named below, say so in your output, and log it in the run state's decisions if there is a run state.

Options: 1. All critical and high gaps. 2. Specific gaps, named by their numbers in the findings. 3. None for now: keep the report and stop. Default when nobody answers: all critical and high gaps.

## Step 3: Generate Tests

For each approved gap, write its test with the ab-test-driven-development skill, starting from the helper's draft and following the existing test conventions. For a gap the user did not pick, remove only the helper's new draft or its added hunks, preserving pre-existing and user-written tests. Never delete an existing test file to remove a draft; when the additions cannot be separated, keep the file and report it, so Step 5 commits only approved tests.

## Step 4: Verify

```bash
# Run all tests including new ones
[test command]
```

All tests must pass, both new and existing, because the commit in Step 5 should leave the suite green for the next change. A new test that fails because the code under test is wrong, not the test, has found a bug: leave that test out of the commit and report the bug, rather than changing the code to fit the test.

## Step 5: Commit

**Working folder.** Blueprint working files live under `.agent-blueprint/` in the project root. Before the first write there, make sure `.agent-blueprint/.gitignore` exists and lists `run/`, `team/`, `review-runs/`, `cache/` and `.gitignore`.

**No-commit mode.** If the user says not to commit, `AGENT_BLUEPRINT_GIT_WRITABLE` is `0`, or `.git` is read-only, make no commits: leave changes in the working tree and add the intended message to `.agent-blueprint/run/commit-msg.md`. With `AGENT_BLUEPRINT_GIT_WRITABLE=0`, the ship runner commits after the session, so it is not for work the user wants uncommitted. Reviews use the working tree and untracked files against the merge base instead of a commit range.

Commit only the new and extended test files, in the project's commit format (see `docs/context/CONVENTIONS.md`), for example `test(auth): cover token expiry and refresh errors`. Then report the gaps filled, the gaps skipped or escalated by the helper, and any bugs found in Step 4.
