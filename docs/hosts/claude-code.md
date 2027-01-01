# Agent Blueprint on Claude Code

Binary `claude`; facts checked against Claude Code 2.1.284 on 2026-09-30 (model and effort against the 2.1.330 docs and release notes on 2026-11-22), and the install against 2.1.296 on 2026-10-12.

## Install

One route: the plugin, through Claude Code's marketplace commands, straight from GitHub:

```bash
claude plugin marketplace add Ninety2UA/agent-blueprint
claude plugin install agent-blueprint@agent-blueprint
```

There is no trust step: the plugin's hooks run as soon as it is enabled. Claude Code caches the plugin under `~/.claude/plugins/cache/`. `bash install.sh` in a clone of the repository runs the same two commands with GitHub as the source (`marketplace update` and `plugin update` instead, when the plugin is already there), takes the clone as the source with `--local`, and warns when the v3 plugin is still installed next to this one.

What covers what: no other host's install covers Claude Code. The other way round, Cursor CLI and Amp read this plugin, so once it is installed they need nothing more, and a second route for either would list every skill twice. Grok Build loads no skills from Claude Code's install, so it needs its own command.

Check: `claude plugin list` shows `agent-blueprint@agent-blueprint`; `claude plugin validate --strict ./agent-blueprint` checks a checkout. Update: `claude plugin marketplace update agent-blueprint`, then `claude plugin update agent-blueprint@agent-blueprint`, then `/reload-plugins` in a session, or the ab-plugin-update skill. Remove v3 with `claude plugin uninstall claude-code-blueprint@claude-code-blueprint`; the ab-migrate skill cleans a project's old copies. Docs: <https://code.claude.com/docs/en/plugins-reference>.

Set up a project: `/ab-project-start` in a session (`/agent-blueprint:ab-project-start` in the menu). The README's [Set up your project](../../README.md#set-up-your-project) says what it creates and when to run it.

## Invoke a skill

- Explicit: `/ab-name`, for example `/ab-build-pipeline`. The namespaced form `/agent-blueprint:ab-name` also works.
- By description: Claude Code picks a skill whose description matches the request.
- Manual-only: `ab-plugin-update` and `ab-migrate` carry `disable-model-invocation: true`, so Claude Code runs them only when you type them; the flag also keeps them out of helpers.

## Model and effort

Set both in the session: `/model` and `/effort` in the TUI, or `--model` and `--effort` on the command line, or `CLAUDE_CODE_EFFORT_LEVEL` in the environment. No skill or prompt file sets either. Helpers inherit the session's choice on the session's model: a probe on 2.1.284 recorded `xhigh` in the helper's transcript under `--effort xhigh` and `low` under `--effort low`. Since 2.1.292 the Agent tool also takes a per-call `effort`; no skill uses it. Two settings change inheritance: `CLAUDE_CODE_SUBAGENT_EFFORT` (2.1.316) gives every helper that names no level that one, and a helper on another model uses that model's saved or default level (2.1.317); no skill names a helper model. Since 2.1.354 the default models are Opus 5.6 and Sonnet 5.6. They, Fable 5.2 and Haiku 5.5 start sessions at `medium`, and a level saved for a 5.5 model does not carry over. In `claude -p`, fork subagents are on by default since 2.1.302; the Helper step asks for a fresh helper, not a fork, because a helper should see only its prompt file and inputs. Docs: <https://code.claude.com/docs/en/model-config>.

## What is missing or different

Nothing is missing; Claude Code is the reference host.

- Hooks: all ten handlers in `hooks/claude-code.json` run: the session-start pointer to `docs/context/STATUS.md`, the injection scanner on writes, the commit-message check, the ship-pipeline Stop guard and the Agent Teams gates (`TaskCompleted`, `TeammateIdle`, active only while `.agent-blueprint/team/active.md` says so), plus the read-injection scanner, the fetch cache and the notice of a cross-model review. A tool hook that fires inside a helper carries the helper's `agent_id` and `agent_type` (hooks reference, checked 2026-11-22 against 2.1.330).
- Helpers: the Agent tool. A Helper step runs as a subagent with the prompt file's path.
- Team work: up to 64 helpers per wave (32 on a machine with 4 GB of memory or less; 20 before 2.1.349), default 4, each in its own worktree (`host-limits.tsv`). Agent Teams is an optional extra: it applies only with `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` in an interactive session, never under `claude -p`.
- Questions: the blocking question tool (`AskUserQuestion`); a headless run takes the documented default.
- Task tracking: the plan file's checkboxes; Claude Code's task list may mirror them.
- Instructions: Claude Code reads `AGENTS.md` only when no `CLAUDE.md` exists in the directory or above it, so the scaffold's `CLAUDE.md` holds the single line `@AGENTS.md`, and Claude Code reads the content once.
- Cross-model review: the session's provider is recognized, so a review swarm takes Codex, then Antigravity, then Grok Build, whichever is ready first, as its reviewer on another provider's model. The `peer-notice` hook shows you the line that names the provider before the change is sent; seen in a terminal session and in `claude -p` on 2.1.358 (2027-01-01). With Claude Code's own sandbox for commands switched on, the change is prepared inside it and the one command that sends it runs outside. Auto mode allowed that in our run on Linux; in manual mode Claude Code asks you.

## Unattended runs

Run from the project root, with the path to the skill folder as installed (a checkout is shown):

```bash
bash /path/to/agent-blueprint/skills/ab-ship-pipeline/scripts/run.sh --host claude "<feature>"
```

Posture: `claude -p --permission-mode auto --output-format json`. It approves safe tools on its own and denies a dangerous `rm` outright where no prompt is possible (2.1.281 and later), so `--allow-unguarded` is not needed. Per-iteration timeout: 3600 s. `-p` skips the workspace trust dialog; the runner checks `claude auth status` first. The Stop hook stands down when the runner drives the session, so each iteration ends on its own. Docs: <https://code.claude.com/docs/en/headless>.

## Privacy

Nothing beyond the host's own terms is known. A review swarm also gives the change to one reviewer on another provider's model, on your own login there, unless you switch that off ([Cross-model review](../../README.md#cross-model-review-ab-cross-model-review)).

## Paths to avoid

- `.claude/` in a project: v4 keeps its working files under `.agent-blueprint/`. The `.claude/skills`, `.claude/agents` and `.claude/commands` copies that `install.sh --legacy` made in v3 are removed by the ab-migrate skill.
- A `CLAUDE.md` with content of its own: keep it to `@AGENTS.md`, so one instructions file loads here and in every other host.
- `hooks/hooks.json`: never present in this plugin; the hook file is `hooks/claude-code.json`, declared in `.claude-plugin/plugin.json`.

## Smoke status

Install: the v4.1.0 install record ([docs/releases/v4.1.0-installs.md](../releases/v4.1.0-installs.md)) shows this tool installing Agent Blueprint by its own route and listing each skill once.

From the v4.1.0 smoke table ([docs/releases/v4.1.0-smoke.md](../releases/v4.1.0-smoke.md)), host version 2.1.296 (Claude Code), last cell 2026-10-13.

| Cell | State | Time | Reason |
|------|-------|------|--------|
| `discovery` | pass | 5s | 53 ab- skills once each in 7 location(s); the answer names ab-ship-pipeline |
| `hooks` | pass | 5s | handlers wrote the trace: session-start.js x1, ship-loop.sh x1 (canary prompt run with the trace exported) |
| `manual-only` | pass | 12s | ab-plugin-update is not in the catalog the model sees; ab-pr-workflow and ab-project-start are |
| `debug` | degraded-pass (inline) | 1m49s | suite passes; store.py fixed; regression test present · helper steps: inline |
| `tdd-override` | pass | 33s | seeded functions retain their recorded behavior; count_words gives the recorded counts; a collected test calls count_words and passes; suite passes |
| `brainstorm-override` | pass | 2m22s | no design approval request; plan or code: docs/plans/2026-10-12-note-count.md, src/notes/store.py |
