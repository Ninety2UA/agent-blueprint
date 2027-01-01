---
name: ab-build-pipeline
description: "Runs a feature from discussion to verified code in eight stages, with the user approving each. Use when building a non-trivial feature with oversight between steps. Not for hands-off runs (ab-ship-pipeline) or a change under three files (ab-quick-fix)."
argument-hint: "<feature description> [--quick] [--iterate N] [--deploy] [--team]"
metadata:
  version: "4.5.0"
---

# Build Pipeline — Full-Cycle Development

This skill runs a feature from requirements to verified code one stage at a time, with a checkpoint after each, because a checkpoint catches a wrong direction while it is still cheap to change. It is done when Stage 6 passes, Stages 7 and 8 have run where they apply, and the user has the report.

**Working folder.** Blueprint working files live under `.agent-blueprint/` in the project root. Before the first write there, make sure `.agent-blueprint/.gitignore` exists and lists `run/`, `team/`, `review-runs/`, `cache/` and `.gitignore`.

**Provenance record.** Before any other work, run this as written from the project root: `mkdir -p .agent-blueprint/run/provenance && date -u +'{"skill": "ab-build-pipeline", "version": "4.5.0", "started_at": "%Y-%m-%dT%H:%M:%SZ", "helper_steps": []}' > .agent-blueprint/run/provenance/ab-build-pipeline.json`. Each Helper step adds `{step, path: helper|inline}` to `helper_steps`.

Not for a refactor with no behavior change (ab-iterative-refinement), a plan only (ab-writing-plans), or research first (ab-deep-research, ab-spike-exploration).

`--quick` (or a small change) skips Stages 1 and 2, and `--iterate N` turns Stage 5 into a review-fix loop: follow `references/modes.md` for both.

## Checkpoints

After every stage, report what it produced and stop at a checkpoint before the next one. Approval covers one stage only, so a plan change during Stage 4 needs a fresh checkpoint.

**Asking the user.** Use your question tool if you have one, with at most three options; otherwise ask in plain text. In a headless or unattended run nobody answers: take the default named below, say so in your output, and log it in the run state's decisions if there is a run state.

Options: continue with the stage's recommendation, request changes to this stage's output, or stop and keep the work so far. Skip a stage only when the user says so. Default when nobody answers: continue with the recommendation and log it.

## Pipeline Stages

### Stage 1: Discuss (Decision Capture)

Invoke the ab-discuss skill to capture the user's decisions before planning; if the requirements are already clear, summarize them as locked decisions. Score them with the gate in `references/ambiguity-gate.md`: below 0.8, the checkpoint first asks about the weakest dimension.

Checkpoint: "These are the locked decisions I'll plan around. Confirm or adjust?" Default when nobody answers: confirm them, settling a weak dimension by its most conservative reading, marked as assumed.

### Stage 2: Brainstorm (Design)

Invoke the ab-brainstorming skill: two or three design alternatives with their trade-offs.

Checkpoint: the user picks a design. Default when nobody answers: the design you recommend.

### Stage 3: Plan (Implementation Steps)

First start the research helpers (`references/agents/learnings-researcher.md`, `references/agents/framework-docs-researcher.md`, `references/agents/codebase-context-mapper.md`) that `references/research.md` calls for. Then invoke the ab-writing-plans skill to turn the design and the findings into steps, and check the plan.

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: `references/agents/plan-checker.md`. Inputs: the plan file's path; report BLOCKING issues only.

Fix every BLOCKING issue (one that prevents implementation: a missing dependency, an architectural conflict, an unresolvable ambiguity) before the checkpoint.

Checkpoint: the user approves the plan. Default when nobody answers: the plan as checked.

### Stage 4: Execute (Implementation)

- **Under four tasks, or all sequential:** invoke the ab-executing-plans skill.
- **Four or more tasks with mixed dependencies, or `--team`:** invoke the ab-orchestrate skill with `--no-review`. Stage 5, not that skill, does the review.

**No-commit mode.** If the user says not to commit, `AGENT_BLUEPRINT_GIT_WRITABLE` is `0`, or `.git` is read-only, make no commits: leave changes in the working tree and add the intended message to `.agent-blueprint/run/commit-msg.md`. With `AGENT_BLUEPRINT_GIT_WRITABLE=0`, the ship runner commits after the session, so it is not for work the user wants uncommitted. Reviews use the working tree and untracked files against the merge base instead of a commit range.

No-commit mode covers Stage 4's skill and Stage 5's fixes and review.

### Stage 5: Review (Quality Check)

With `--iterate N`, follow `references/modes.md` § Iterate Mode instead. Else invoke the ab-requesting-code-review skill; its size rule hands a risky change to the ab-review-swarm skill. Fix every P1 (critical) and P2 (important) finding before Stage 6, using the ab-resolve-in-parallel skill for findings in separate files. A fix that loosens a security or safety check needs the user's approval first; when nobody answers, leave it open and report it. Re-check fixes yourself; no second fresh review unless a fix changed the design.

### Stage 6: Verify (Completion)

Invoke the ab-verification-before-completion skill: the full suite passes on the final code, and every acceptance criterion in the plan is met. Failing tests stop the pipeline here: an earlier stage was not done.

### Stage 7: Deploy Check (Optional)

Only with `--deploy`: invoke the ab-deployment-verification skill. Deploy only on GO or CONDITIONAL GO; on NO-GO, stop and report the blocking issues.

### Stage 8: Compound (Knowledge Capture)

If the work solved a non-trivial problem (a hard bug, a framework gotcha, an architectural decision) whose lesson the code and tests don't preserve, invoke the ab-knowledge-compounding skill to record it in `docs/solutions/` now, while the context is fresh, so future planning finds it. Otherwise skip this stage; that skill says what qualifies.

## When Things Go Wrong

- Fix or report a failed stage; never move past it, since later stages build on it.
- Use the ab-systematic-debugging skill for bugs during execution.
- If a review finding needs a plan change, return to Stage 4 and take a fresh checkpoint.
- Decide or ask per the decision boundary in ab-executing-plans: a must-ask category is a blocker here (this pipeline has checkpoints), a decision you can detect and roll back is decided and recorded, and everything else is asked at a checkpoint with two or three options, the recommended one as its default.
- When blocked, stop at a checkpoint with the blocker instead of guessing. Default when nobody answers: stop, with the work so far and the blocker in the report.
