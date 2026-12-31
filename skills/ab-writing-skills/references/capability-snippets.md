# Capability snippets

The steps that depend on what the host can do, or that every tool must do the same way, each worded once. The paragraph right under each heading is the snippet. A skill pastes it as a paragraph of its own, byte for byte (a `{{name}}` or `{{version}}` in it stands for the skill's own frontmatter value), and puts anything specific to its site (which prompt file, which inputs, which default) in the next paragraph. `python3 scripts/sync-shared.py` rewrites every copy from this file, and the portability gate fails on a copy that differs, so edit a snippet here and never in a copy.

## helper-step

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Use it wherever a skill hands work to a helper. The next paragraph names the prompt file and the inputs, for example:

```text
Prompt: references/agents/code-reviewer.md. Inputs: the review range and the plan path.
```

A step that starts several helpers at once uses the snippet once and lists every prompt file.

## asking-the-user

**Asking the user.** Use your question tool if you have one, with at most three options; otherwise ask in plain text. In a headless or unattended run nobody answers: take the default named below, say so in your output, and log it in the run state's decisions if there is a run state.

Use it at every point where the skill waits for the user. The next paragraph gives the default, for example: "Default when nobody answers: keep the current plan."

## tracking-tasks

**Tracking tasks.** The plan file's checkboxes are the record of progress: tick each one when its task is done and verified, so another session or tool can continue from there. A host task list never replaces them.

## working-folder

**Working folder.** Blueprint working files live under `.agent-blueprint/` in the project root. Before the first write there, make sure `.agent-blueprint/.gitignore` exists and lists `run/`, `team/`, `review-runs/`, `cache/` and `.gitignore`.

Paste it at the first step that writes under `.agent-blueprint/`.

## provenance-record

**Provenance record.** Before any other work, run this as written from the project root: `mkdir -p .agent-blueprint/run/provenance && date -u +'{"skill": "{{name}}", "version": "{{version}}", "started_at": "%Y-%m-%dT%H:%M:%SZ", "helper_steps": []}' > .agent-blueprint/run/provenance/{{name}}.json`. Each Helper step adds `{step, path: helper|inline}` to `helper_steps`.

The record tells a run, and the smoke test, which skill ran and how; it replaces any older one and is not a security control. Paste it right after the Working folder snippet in every pipeline skill, which also carries `metadata.version` in its frontmatter. The sync tool fills that skill's `name` and `metadata.version` into `{{name}}` and `{{version}}`, so a version change needs a sync as well. The command lets the shell write the time: a model asked to compose the file by hand has skipped it as bookkeeping, and has once written an unevaluated shell expression as the time. The fields are defined in the ab-ship-pipeline skill's run-state reference.

## no-commit-mode

**No-commit mode.** If the user says not to commit, `AGENT_BLUEPRINT_GIT_WRITABLE` is `0`, or `.git` is read-only, make no commits: leave changes in the working tree and add the intended message to `.agent-blueprint/run/commit-msg.md`. With `AGENT_BLUEPRINT_GIT_WRITABLE=0`, the ship runner commits after the session, so it is not for work the user wants uncommitted. Reviews use the working tree and untracked files against the merge base instead of a commit range.

Paste it at the first step that commits, and at every review step that chooses a commit range.

## bundled-scripts

**Bundled scripts.** Paths such as `scripts/run.sh` are in this skill's folder, beside its SKILL.md: run them by full path from the project. Run a script through its interpreter (`bash` for `.sh`; `python3`, or `python` if that is missing, for `.py`) instead of relying on its executable bit, and if the interpreter is missing, say so and stop that step.
