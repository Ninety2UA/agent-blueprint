---
name: ab-review-swarm
description: "Reviews a change with several specialized reviewers in parallel and merges their findings into one report. Use when a change is large (200 or more lines of code, several modules) or risky at any size (auth, money, schema, public interface), or a thorough review is asked for. Not for a small, low-risk change (ab-requesting-code-review)."
argument-hint: "[optional: files or path to review] [--pr] [--full]"
metadata:
  version: "4.5.0"
---

# Review Swarm — Multi-Agent Parallel Review

Start specialized review helpers in parallel on one change, validate their findings, and merge them into one prioritized report (P1 must fix before merge, P2 should fix, P3 suggestion). Narrow reviewers, each out to disprove the change, miss less than one broad one. Done when the report is presented and the offer to act on it is answered or defaulted.

**Working folder.** Blueprint working files live under `.agent-blueprint/` in the project root. Before the first write there, make sure `.agent-blueprint/.gitignore` exists and lists `run/`, `team/`, `review-runs/`, `cache/` and `.gitignore`.

**Provenance record.** Before any other work, run this as written from the project root: `mkdir -p .agent-blueprint/run/provenance && date -u +'{"skill": "ab-review-swarm", "version": "4.5.0", "started_at": "%Y-%m-%dT%H:%M:%SZ", "helper_steps": []}' > .agent-blueprint/run/provenance/ab-review-swarm.json`. Each Helper step adds `{step, path: helper|inline}` to `helper_steps`.

## Step 1: Determine Scope

- **Files or a path** in the request (such as `src/auth/`): only those.
- **`--pr`, a PR or a branch:** diff from the merge base, `git diff $(git merge-base origin/main HEAD)..HEAD` (same as three-dot `origin/main...HEAD`). Never a two-dot range against bare `origin/main`: main's newer files show as phantom deletions.
- **Otherwise:** uncommitted changes (`git diff` plus untracked files from `git ls-files --others --exclude-standard`), or, if none, the last commit (`git diff HEAD~1`).

If the range is empty or the base is not an ancestor of HEAD, stop and report the range instead of reviewing nothing.

**No-commit mode.** If the user says not to commit, `AGENT_BLUEPRINT_GIT_WRITABLE` is `0`, or `.git` is read-only, make no commits: leave changes in the working tree and add the intended message to `.agent-blueprint/run/commit-msg.md`. With `AGENT_BLUEPRINT_GIT_WRITABLE=0`, the ship runner commits after the session, so it is not for work the user wants uncommitted. Reviews use the working tree and untracked files against the merge base instead of a commit range.

Here: review `git diff $(git merge-base origin/main HEAD)` plus the untracked files, whatever range was named, since the work has no commits yet.

## Step 2: Select Reviewers

A `review-agents` list in the YAML frontmatter of `blueprint.local.md` (project root) is the dispatch list. Otherwise follow `references/reviewer-selection.md`: always code-reviewer, code-simplicity-reviewer and test-coverage-reviewer, plus each of security-sentinel, performance-oracle, convention-enforcer, frontend-reviewer, architecture-strategist, data-integrity-guardian and schema-drift-detector whose signals the diff shows. Log each start or skip with its reason. `--full` starts every reviewer.

## Step 3: Prepare Review Context

Create `.agent-blueprint/review-runs/{run_id}/`, where `run_id` is `review-YYYYMMDD-HHMMSS` or a short UUID. Build each reviewer's inputs per `references/dispatch-notes.md` § Reviewer inputs: the rubric in `references/review-calibration.md`, the two-output contract in `references/output-contract.md`, and the artifact with the contract it must meet, never the author's claims that the work is correct, which anchor agreement (§ Input hygiene there).

## Step 4: Dispatch All Helpers in Parallel

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompts: `references/agents/<reviewer>.md` for each selected reviewer. Inputs for each: the scope, `run_id={run_id}`, the diff/files, the Step 3 context and its focus; code-reviewer also gets the plan and standards.

First apply `references/dispatch-notes.md` § Before the reviewers start, then start them all at once (under a host cap, § Helper limits there). Check each return per § Missing or failed reviewers.

**One more, from another provider.** Unless an earlier round of this review had it, run the ab-cross-model-review skill beside them as § Cross-model reviewer there says: prepare, show its notice and send before they start, collect when they are back. It is no option of yours: its switches, which `prepare` reads, decide whether code goes out, or a user who said to keep the code here. It edits nothing, so a request to report only keeps it. When it does not run, nothing else changes.

## Step 5: Collect, Validate, Synthesize

### 5a: Validation (above 5 findings)

The findings-validator re-checks each finding against the code and the diff (`references/dispatch-notes.md` § Validation details). At five or fewer, skip it (overhead, not a skipped review) unless the cross-model reviewer filed one.

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: `references/agents/findings-validator.md`. Inputs: the merged finding list from the compact returns, numbered `F1`, `F2`, … in list order (its verdicts come back by that id), the diff, and `run_id={run_id}`.

Drop rejected findings. Keep each **unresolved** one (a protected subject neither confirmed nor refuted), marked unresolved: it reaches the report as advisory with a human owner, because a wrong dismissal there costs more than a false alarm.

### 5b: Synthesis

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: `references/agents/findings-synthesizer.md`. Inputs: the validated finding list, `run_id={run_id}`, the cross-model `line`, and the artifacts in `.agent-blueprint/review-runs/{run_id}/`.

## Step 6: Present Results

Present the report with its P1, P2 and P3 counts, then offer to act on the actionable findings (present, gated_auto, advisory). With none, the report ends the run.

**Asking the user.** Use your question tool if you have one, with at most three options; otherwise ask in plain text. In a headless or unattended run nobody answers: take the default named below, say so in your output, and log it in the run state's decisions if there is a run state.

Five or fewer: fix them now with the ab-resolve-in-parallel skill, or leave them. More than five: decide each in turn following `references/walkthrough.md` (a bulk list does not fit per-item decisions), or leave them. Default when nobody answers: fix nothing and return the report for the calling pipeline or the user to act on.
