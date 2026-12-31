# Guardrails

Loaded on demand from SKILL.md when deciding whether a request fits this skill, or what its contract allows.

## When NOT to Use

- **Unclear requirements** — if you can't describe the feature in one sentence, use ab-build-pipeline with human checkpoints
- **Architectural decisions needed** — if the feature requires choosing between fundamentally different approaches, use ab-discuss + ab-build-pipeline
- **First feature in a new codebase** — conventions aren't established yet; use ab-build-pipeline to set patterns with human oversight
- **Database migrations** — a person should read a migration before it runs, because a bad one can lose data that no revert brings back; use ab-build-pipeline with `--deploy`

A must-ask category from the project instructions file stops the ab-build-pipeline and ab-autonomous-loop skills for the user; this skill decides it conservatively only within the authorization boundary (SKILL.md Stage 1), so a request likely to hit several of them fits ab-build-pipeline better.

## Contract

- No approval prompts mid-run: a request that needs checkpoints belongs in ab-build-pipeline.
- Reaching the iteration cap without convergence is not approval: stop as `blocked` and report the open findings.
- The user merges. The run ends by handing off the pull request.
