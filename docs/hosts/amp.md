# Agent Blueprint on Amp

Binary `amp` (Sourcegraph); facts from the docs (the skills page dated 2026-09-27, read on 2026-09-28), and the install checked against Amp 0.0.1791360091 on 2026-10-12.

## Install

One route, with two starting points:

- If Claude Code with the Agent Blueprint plugin is on the machine, there is nothing to do: Amp loads `~/.claude/plugins/cache/`, so the skills are already there. `bash install.sh` sees the Claude Code install and skips Amp. To add the plugin in Claude Code:

  ```bash
  claude plugin marketplace add Ninety2UA/agent-blueprint
  claude plugin install agent-blueprint@agent-blueprint
  ```

- Otherwise, the installer writes a copy of `skills/` into `~/.config/amp/skills`, a folder only Amp reads:

  ```bash
  git clone https://github.com/Ninety2UA/agent-blueprint.git && bash agent-blueprint/install.sh --only amp
  ```

The installer keeps a record in that folder, so a re-run replaces or removes only the skills it recorded, and it removes the Amp copy once Claude Code has the plugin. Amp's own installer, `amp skill add <repo or path>` (`--global` for `~/.config/agents/skills/`), writes skills into a project's `.agents/skills/`, which Codex, Antigravity, Pi, Cursor CLI and Hermes also read; whether a repository URL installs every `skills/*` folder or needs a per-skill path is not verified. Do not combine routes: Amp resolves a duplicate name to the first found, and the other hosts list it twice.

Trust step: none is documented.

Check: `amp skills list` (or `--json`) in a signed-in session, the `skills: list` palette entry, or the `reload_skills` tool after a change. Update: Claude Code's update when Amp reads its plugin (`claude plugin marketplace update agent-blueprint`, then `claude plugin update agent-blueprint@agent-blueprint`); for the Amp-only copy, `git pull` in the clone, then `bash install.sh --only amp` again. The ab-plugin-update skill picks the route. Docs: <https://ampcode.com/docs/markdown/customize/skills>.

Set up a project: ask in plain words, "use the ab-project-start skill". The README's [Set up your project](../../README.md#set-up-your-project) says what it creates and when to run it.

## Invoke a skill

- Explicit: none. Amp removed user-invoked skills in its May 2026 rebuild, so ask in prose: "use the ab-build-pipeline skill".
- By description: Amp picks a skill from its catalog, which is why every description leads with what the skill does.
- Manual-only: Amp has no manual-only key, so it cannot enforce it: `ab-plugin-update` and `ab-migrate` may be picked from a matching request. Both descriptions avoid broad trigger words, and `ab-migrate` asks before it removes anything.

## Model and effort

The model selector (since 2026-11-12, replacing the Dial and its `low` to `ultra` modes): pick a model and its effort per thread below the prompt box, and change either mid-thread; the next message uses the new model, and its first turn reads the thread uncached. New threads start on the Staff Pick (see the selector for the current one) unless Settings name another default. From the CLI, `--model <provider/name>` and `--effort <level>` set them, in execute mode (`-x`) too, where `--effort` needs `--model`; Amp rejects a level the model does not support. Helpers: the Task subagent runs the thread's model, per the docs; a prompt may ask for another effort per dispatch, which no skill does. Facts from the docs (model selector page, 2026-11-17), not checked on a build here. Docs: <https://ampcode.com/docs/markdown/model-selector>.

## What is missing or different

- Hooks: none. Amp has plugin events only (`session.start`, `tool.call` and others), and the blueprint ships no Amp plugin. The five hook effects are absent: the session-start pointer to `docs/context/STATUS.md`, the injection scanner on writes, the commit-message check, the ship-pipeline Stop guard and the Agent Teams gates. Nothing else depends on them.
- Helpers: the Task tool (`oracle` and `librarian` are plugins now). Helpers run isolated and cannot talk to each other; a running Task helper can be steered.
- Team work: no cap in `host-limits.tsv`; isolation by file ownership, since a skill cannot ask Amp for a worktree per helper. Helpers report only to the parent.
- Questions: `ask_user_choice`, built in since September 2026; a headless run takes the documented default.
- Task tracking: the plan file's checkboxes; `todo_read` and `todo_write` may mirror them.
- Instructions: Amp reads `AGENTS.md` in the cwd and its parents; `CLAUDE.md` or `AGENT.md` only where no `AGENTS.md` exists.
- Older copies beside Claude Code: after a plugin update, Claude Code keeps the previous version's folder in `~/.claude/plugins/cache/agent-blueprint/agent-blueprint/` for a while, marked with an `.orphaned_at` file, and Amp scans that whole cache. Until Claude Code removes the old folder, Amp may load a skill from the older copy, since it keeps the first skill of each name it finds. Delete the orphaned version folders to make Amp read only the current one.
- Cross-model review: Amp offers models of several providers and the script cannot tell which one the session runs on, so a swarm's reviewer on another provider's model is not run until you set `"crossModelReview": {"hostProvider": "anthropic"}` in `~/.agent-blueprint/config.json` (`openai`, `anthropic`, `google` or `xai`, whichever your sessions use). A reviewer you name in the conversation runs without it.

## Unattended runs

Run from the project root, with the path to the skill folder as installed (a checkout is shown):

```bash
bash /path/to/agent-blueprint/skills/ab-ship-pipeline/scripts/run.sh --host amp --allow-unguarded "<feature>"
```

Posture: `amp -x "<prompt>"` (execute mode; also on when stdout is redirected). Amp has had no approvals by default since May 2026, so nothing blocks a destructive command unless you opt into `amp.permissions`, which loads a permissions plugin that also applies to `-x`. The runner therefore requires `--allow-unguarded`, which means: the agent holds your git and `gh` credentials for the whole run, and the runner's secret scan and publish checks cannot contain what it does before it publishes. Run it in a throwaway clone or a container. Exit codes are not documented; the runner judges a run from `state.json`. Per-iteration timeout: 3600 s. Preflight: `AMP_API_KEY` (an `sgamp_` access token) or `~/.config/amp`. This row of the adapter table follows the vendor docs. Docs: <https://ampcode.com/docs/markdown/cli/execute-mode>.

## Privacy

Headless threads are visible to your workspace by default: per the SDK docs a thread's `visibility` defaults to `workspace`, so a run started with `amp -x` is uploaded and readable by workspace members, prompt and diff included. Change the visibility before running a pipeline on code others should not see; the SDK option is `visibility`, and a CLI flag for it is not verified. Docs: <https://ampcode.com/docs/markdown/sdk/typescript>.

Once `hostProvider` is set, a review swarm also gives the change to one reviewer on another provider's model, on your own login there, unless you switch that off ([Cross-model review](../../README.md#cross-model-review-ab-cross-model-review)).

## Paths to avoid

- `.claude/` for working files: Amp reads `.claude/skills` and `~/.claude/skills`, so anything there is live in Amp too; v4 keeps its files under `.agent-blueprint/`.
- `.amp/plugins/` and `~/.config/amp/plugins/`: Amp's plugin folders (TypeScript); a directory plugin would have to register each skill as `<plugin>:<skill>`, so the blueprint ships none.
- `~/.config/agents/skills/`: Amp's global folder for `amp skill add --global`; a copy there next to Claude Code's plugin or the installer's copy doubles the catalog.
- `hooks/hooks.json`: never present in this plugin.

## Smoke status

Install: the v4.1.0 install record ([docs/releases/v4.1.0-installs.md](../releases/v4.1.0-installs.md)) shows this tool installing Agent Blueprint by its own route and listing each skill once.
