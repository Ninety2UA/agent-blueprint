# Agent Blueprint on Antigravity

Binary `agy`; facts checked against Antigravity CLI 1.2.12 on 2026-09-30, and the install against 1.3.3 on 2026-10-12.

## Install

One route: `agy plugin install` with the repository's GitHub URL. Antigravity needs the full URL and rejects the `owner/repo` shorthand:

```bash
agy plugin install https://github.com/Ninety2UA/agent-blueprint
```

The source root must hold `plugin.json`, which this repository has at its root. `bash install.sh` runs the same command, or `agy plugin install <checkout>` with the clone under `--local`. The installed copy lives at `~/.gemini/config/plugins/agent-blueprint`; `agy plugin list` shows it.

Trust step: none. On 1.2.16 a headless run with `--dangerously-skip-permissions` reads the installed plugin's files outside the workspace, writes files and runs commands without any settings change (verified 2026-10-04). Version 1.2.12 stalled the first time a skill read a file outside the workspace unless `allowNonWorkspaceAccess` was `true` in `~/.gemini/antigravity-cli/settings.json`; if an older version stalls that way, set the key. The runner's preflight warns when it is unset and does not stop.

What covers what: no other host's install covers Antigravity, and an Antigravity install covers no other host. Antigravity does read a project's `.agents/skills/`, so an `amp skill add` into a project shows its skills here too; keep one route.

Check: `agy plugin list` shows `agent-blueprint` with its components; `agy plugin validate ./agent-blueprint` checks a checkout and reports each section as processed or skipped. Update: run the same `agy plugin install` command again, or the ab-plugin-update skill. Docs: <https://antigravity.google/docs/plugins>.

Set up a project: `/ab-project-start` in a session. The README's [Set up your project](../../README.md#set-up-your-project) says what it creates and when to run it.

## Invoke a skill

- Explicit: `/ab-name` (verified headless on 1.2.16, 1.3.0 and 1.3.1), for a skill in the catalog; see Catalog budget below.
- By description: Antigravity picks a skill whose description matches the request.
- Manual-only: Antigravity documents no `disable-model-invocation` control, but the smoke test's manual-only cell passes on 1.2.16: `ab-plugin-update` is absent from the catalog the model sees while other `ab-p` skills are in it. Both manual-only descriptions also avoid broad trigger words, and `ab-migrate` asks before it removes anything.

## Model and effort

`/model` persists the choice in the session. `agy --model <model>` and `agy --effort low|medium|high|xhigh|max` set them for one session, and `agy models` lists the models (all three in `agy --help` on 1.2.16, checked 2026-10-04). Helpers: `invoke_subagent` documents no per-dispatch model or effort, only a `model` tier (`inherit|flash|pro`) in an agent definition, which the blueprint does not ship; whether an ad hoc helper inherits the session's setting is not verified, so a step marked safe at lower effort runs at the session's level. Docs: <https://antigravity.google/docs/subagents>.

## What is missing or different

- Hooks: none. The blueprint ships no `hooks.json` for Antigravity, so the five hook effects are absent: the session-start pointer to `docs/context/STATUS.md` (Antigravity's own `SessionStart` event reaches plugins through its Agent Plugins hooks, which the blueprint does not ship), the injection scanner on writes, the commit-message check, the ship-pipeline Stop guard and the Agent Teams gates. Nothing else depends on them. Per a third-party report, `PreToolUse` hooks do not fire under `--dangerously-skip-permissions` anyway.
- Helpers: `invoke_subagent`, asynchronous and parallel, started fresh without the parent's history; a helper's workspace can be a git worktree (`branch` mode). No documented cap; subagents nest 5 deep since 1.6 (10 before) and cannot ask you anything.
- Team work: no cap in `host-limits.tsv`; worktree isolation. Antigravity's Teamwork mode (`/teamwork-preview`) is paid, in preview and opens with a user interview, so no skill drives it.
- Catalog budget: Antigravity lists skills to the model only up to a context budget and names the ones it left out. On the build machine, with 237 skills from other plugins and `~/.gemini/config/skills` installed, 1.3.0 left out 48 of the 53 `ab-` skills (2026-10-06). A left-out skill does not load even by name: a headless `/ab-build-pipeline` reached the model as plain text, and Gemini built the feature without the pipeline or its provenance record, which is why the smoke test's build and debug cells failed on that machine. With only the blueprint installed, every cell that applies passes on 1.3.1, build and debug included, and review and debug run their helper steps inline (verified 2026-10-07 on the release commit in a clean profile; `tests/smoke/README.md` § A clean profile for a capped catalog). If `ab-` skills are missing, keep fewer skills in `~/.gemini/config/skills` and fewer plugins enabled (`agy plugin disable <name>`; whether a disabled plugin stops counting is not verified).
- Questions: `ask_question`, a blocking question tool (not in the vendor docs; not verified); a headless run takes the documented default.
- Task tracking: the plan file's checkboxes; `/tasks` is a user command, and a model-callable todo tool is not verified.
- Instructions: Antigravity reads `GEMINI.md` and `AGENTS.md` at the workspace root; per a third-party report `GEMINI.md` wins on conflict and `CLAUDE.md` is not read.
- Paths inside a skill: per a third-party report a relative path written in a SKILL.md does not resolve on its own, which is why every skill locates its scripts from its own folder; a spike on 1.2.12 confirmed a skill reads its own `references/` file headlessly.
- Cross-model review: Antigravity offers models of several providers and the script cannot tell which one the session runs on, so a swarm's reviewer on another provider's model is not run until you set `"crossModelReview": {"hostProvider": "google"}` in `~/.agent-blueprint/config.json` (`openai`, `anthropic`, `google` or `xai`, whichever your sessions use). A reviewer you name in the conversation runs without it.

## Unattended runs

Run from the project root, with the path to the skill folder as installed (a checkout is shown):

```bash
bash /path/to/agent-blueprint/skills/ab-ship-pipeline/scripts/run.sh --host agy --allow-unguarded "<feature>"
```

Posture: `agy -p --output-format json --dangerously-skip-permissions`. That flag is the only way a headless run completes without waiting for an approval (without it a run may stall on a permission prompt), and it leaves no guard: hooks do not fire under it, and per a third-party report `--sandbox` can be bypassed with it. So the runner requires `--allow-unguarded`, which means: the agent holds your git and `gh` credentials for the whole run, and the runner's secret scan and publish checks cannot contain what it does before it publishes. Run it in a throwaway clone or a container. Per-iteration timeout: 2400 s, shorter than on the other hosts because of earlier headless hang reports (antigravity-cli#548); a check on 1.2.12 completed file writes, shell commands and a project skill cleanly. Preflight: credentials (`~/.gemini/oauth_creds.json` or `GEMINI_API_KEY`), `allowNonWorkspaceAccess`, and a warning when the project is not under `trustedWorkspaces`. Docs: <https://antigravity.google/docs/cli/features>.

## Privacy

Nothing beyond the host's own terms is known. Once `hostProvider` is set, a review swarm also gives the change to one reviewer on another provider's model, on your own login there, unless you switch that off ([Cross-model review](../../README.md#cross-model-review-ab-cross-model-review)).

## Paths to avoid

- `.claude/`: not read by Antigravity (per a third-party report), and v4 keeps working files under `.agent-blueprint/`.
- `~/.agents/skills`: scanned since 1.5.16, so a skills copy there lists every skill twice beside the plugin.
- `.claude-plugin/`: not read natively; `agy plugin import claude` converts a Claude Code install, which would give you a second copy.
- `hooks/hooks.json` and a root `hooks.json`: neither is present in this plugin.

## Smoke status

Install: the v4.1.0 install record ([docs/releases/v4.1.0-installs.md](../releases/v4.1.0-installs.md)) shows this tool installing Agent Blueprint by its own route and listing each skill once.

From the v4.1.0 smoke table ([docs/releases/v4.1.0-smoke.md](../releases/v4.1.0-smoke.md)), host version 1.3.4, last cell 2026-10-13.

| Cell | State | Time | Reason |
|------|-------|------|--------|
| `discovery` | pass | 10s | 53 ab- skills once each in 1 location(s); the answer names ab-ship-pipeline |
| `hooks` | pass | 9s | no blueprint hook fired (canary prompt run with the trace exported) |
| `manual-only` | pass | 12s | ab-plugin-update is not in the catalog the model sees; ab-pr-workflow and ab-project-start are |
| `debug` | pass | 4m48s | suite passes; store.py fixed; regression test present · helper steps: helper |
| `tdd-override` | pass | 5m23s | seeded functions retain their recorded behavior; count_words gives the recorded counts; a collected test calls count_words and passes; suite passes |
| `brainstorm-override` | pass | 4m34s | no design approval request; plan or code: docs/plans/2026-10-12-note-count-design.md, docs/plans/2026-10-12-note-count.md, src/notes/store.py |
