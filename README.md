<p align="center">
  <img src="docs/images/hero.gif" alt="Agent Blueprint: 54 skills that take a coding agent from an idea to a reviewed pull request, in eight coding CLIs. A parts list names the eight tools with their install ids. Below it, a marker moves through six stages, each labeled with its skill: Design (ab-brainstorming), Plan (ab-writing-plans), Build (ab-orchestrate), Review (ab-review-swarm), Ship (ab-pr-workflow) and Learn (ab-knowledge-compounding). A dimension line over all six reads ab-build-pipeline, a checkpoint after each stage. After Learn, the marker returns to Design along a line labeled next session reads docs/." width="100%">
</p>

<p align="center">
  <strong>54 skills that take a coding agent from an idea to a reviewed pull request, in eight coding CLIs: Claude Code, Codex, Antigravity, Grok Build, Pi, Cursor CLI, Hermes and Amp</strong>
</p>

<p align="center">
  <a href="https://agent-blueprint.dbenger.com/">Website</a> ·
  <a href="#whats-new-in-v450">What's new</a> ·
  <a href="#install">Install</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#unattended-runs">Unattended runs</a> ·
  <a href="#upgrade-from-v3">Upgrade from v3</a> ·
  <a href="#workflow">Workflow</a> ·
  <a href="#team-work-and-swarms">Team work</a> ·
  <a href="#model-and-effort">Model and effort</a> ·
  <a href="#skills-reference">Skills</a> ·
  <a href="#helper-prompts-reference">Helpers</a> ·
  <a href="#tested-in-each-tool">Tested in each tool</a> ·
  <a href="#faq">FAQ</a>
</p>

---

## Why Agent Blueprint

A coding agent starts every session from nothing. It doesn't know how your project works, what was decided last week, or which problems were already solved, and when you switch to another tool, whatever the last one learned stays behind.

Agent Blueprint gives the agent one way of working that is the same in every tool. Skills take a feature from design through review to a pull request. Helper prompts handle the analysis that needs a fresh context, such as a security review or a plan check. Project documents under `docs/` carry conventions, decisions and solved problems from one session to the next, so they are there whichever of the eight tools opens the repository next.

## What's new in v4.5.0

Reviews now also go to a second AI provider when its coding CLI is installed and signed in on your machine. Work in Claude Code, and Codex reads the same change beside the review swarm's own reviewers; Antigravity or Grok Build takes its place where Codex is missing. Its findings go through the same validator into the same report. One line names the provider and the requested model before anything is sent, and the review goes on without waiting for an answer. In Codex a review swarm sends nothing there until you have allowed it. Each reviewer runs on your own login and counts against your limits there. To switch it off, ask for "ab-cross-model-review off" in a project or "ab-cross-model-review off everywhere". [Cross-model review](#cross-model-review-ab-cross-model-review) says what it needs, what it sends and what it cannot promise. Release notes: [`docs/releases/v4.5.0-release-notes.md`](docs/releases/v4.5.0-release-notes.md).

## What's new in v4.4.0

Leaner text for the current models, and fewer ways to lose work. The skills no longer repeat their own rules as rationalization tables, red-flag lists and start announcements, and they no longer ask for a second test run on unchanged code. The context monitor hook is gone. A reviewer whose report file could not be written returns its findings whole, a worktree with an `.env` or run records in it is not removed without asking, ab-pr-workflow scans every outgoing commit for secrets, and the fetch cache asks only public https addresses. Release notes: [`docs/releases/v4.4.0-release-notes.md`](docs/releases/v4.4.0-release-notes.md).

## What's new in v4.3.3

The pipelines spend less on helpers, and every review, plan check and reproduction check still runs, each in a fresh subagent. ab-systematic-debugging reproduces the bug before its first edit, a review runs one fresh reviewer pass and re-checks fixes in the session, and the framework docs researcher answers only what its brief asks. On the smoke eval at `xhigh` a build, debug and review cost 21 percent less than on 4.3.2. Release notes: [`docs/releases/v4.3.3-release-notes.md`](docs/releases/v4.3.3-release-notes.md).

## What's new in v4.3.2

The build and ship pipelines start a research helper only when its question is open, and a review goes to ab-review-swarm only for a change with a named risk (auth or money, a schema or rewritten records, an interface others rely on, 200 or more changed lines of code, or a failure no test would show). A dependency the user asked for is added unless a maintenance, license or security check flags it. Release notes: [`docs/releases/v4.3.2-release-notes.md`](docs/releases/v4.3.2-release-notes.md).

## What's new in v4.3.1

The hosted agent runs on eve 1.3.0. Its new `edit_file` tool carries the same guards as `write_file`, Postgres copies run the world's own startup recovery, and a roster role on an Anthropic model can no longer be set to reasoning `none`. `install.sh` stops a host CLI that never answers instead of waiting on it. ab-executing-plans and its decision boundary now agree on what stops a run, and the smoke eval can compare any two builds, or a build against no plugin. Release notes: [`docs/releases/v4.3.1-release-notes.md`](docs/releases/v4.3.1-release-notes.md).

## What's new in v4.3.0

Reviews and checks fail closed in more places. A reviewer that never reported is listed as not reviewed, and a review loop cannot converge while one is; a review runs only on the commit it names, with no uncommitted edits to the files it reviews; a wave whose verifier lists issues, or whose tests ran none, does not pass; and a plan's check has to fail before its task. Helpers start fresh, with none of the conversation. The context monitor no longer counts helpers' tool calls against the main session, and the next session names a ship run that stopped blocked. Skill-writing guidance drops capitalized absolutes in favor of rules with reasons and adds a rule that every step must hold for any capable model; the model and effort notes cover Fable 5.2, Opus 5.5's medium start and Amp's model selector. Release notes: [`docs/releases/v4.3.0-release-notes.md`](docs/releases/v4.3.0-release-notes.md).

## What's new in v4.2.1

The hosted agent now runs every request to change code or documentation through its five stages, however small. When a helper hits a rate limit or a cap, the run stops with its branch pushed and the chat says so. A new request in a chat continues on that chat's branch and pull request. The eight coding CLIs are unchanged except the version number. Release notes: [`docs/releases/v4.2.1-release-notes.md`](docs/releases/v4.2.1-release-notes.md).

## What's new in v4.2.0

Agent Blueprint now also runs as a hosted agent, beside the eight coding CLIs. You deploy it to your own Vercel account, Railway or a server you run, then reach it from a web chat, Slack, Linear, Telegram, an MCP client such as Claude Code, or HTTP. Name a GitHub repository and a feature, and it works through the same skills to a reviewed pull request, which it pushes as a GitHub App you create for that one repository. Nothing changes for the eight CLIs: the skills, helper prompts and hooks they install are the same as in 4.1.1, and `install.sh --only eve` tells you where to deploy instead. [Hosted](#hosted) has the links, and the [release notes](docs/releases/v4.2.0-release-notes.md) have the details.

## What's new in v4.1.1

This release stops the installer from changing Cursor CLI's marketplace. On a computer with Claude Code's plugin, `install.sh` removed Cursor CLI's `agent-blueprint` marketplace. Cursor keeps marketplaces on your account, so that also removed it from your other computers. The installer now leaves it in place. If it had added that marketplace itself, it tells you to uninstall Cursor's own copy in `/plugin` instead. Without Claude Code's plugin, a marketplace that points somewhere other than GitHub stays too, and the installer prints the commands that switch it. The [release notes](docs/releases/v4.1.1-release-notes.md) say how to add it back on a computer that lost it.

## What's new in v4.1.0

Each tool now installs Agent Blueprint with its own command, straight from GitHub, and `install.sh` runs those same commands for every tool at once. Skill text that a literal model could misread is fixed. TDD keeps code that existed before the task, and brainstorming does not ask again for a design you already approved. No skill asks twice for an approval you gave. `ab-project-start` refuses your home folder and `/`, asks before it writes into a folder with files that is not a repository, and never nests one repository inside another. Codex gets a complete plugin listing, display names in its `$` picker, the setup skill offered right after install, and a write guard that now reads its edits. If you installed 4.0 with `bash install.sh`, run the new installer once without `--only` to move each tool to its own route. The [release notes](docs/releases/v4.1.0-release-notes.md) have the details.

## What's new in v4.0.2

This release fixes three problems found while running the tutorials. The injection scanners no longer flag an ordinary word that contains a trigger word, such as "Blueprint", which contains "print". New projects get `docs/context/DECISIONS.md`, the file their `AGENTS.md` already pointed to, and `ab-brainstorming` writes each design section out in full before it asks you to approve it.

## What's new in v4.0.1

Cursor CLI and Amp no longer list every skill twice next to Claude Code. Both read Claude Code's plugin as well as `~/.agents/skills`, so with Claude Code and either of them installed, `install.sh` no longer writes the shared copy to `~/.agents/skills`: Codex gets its own plugin, Grok Build, Pi and Hermes each get a copy in their own skills folder (Hermes then needs no config edit), and the copy an earlier install left there is removed. Run `bash install.sh` again to switch.

## What's new in v4.0.0

`claude-code-blueprint` v3.8.0 is now Agent Blueprint v4.0.0. Version 3 was a Claude Code plugin. Version 4 is one set of skills that installs natively in eight coding CLIs. The repository is renamed `agent-blueprint`, and GitHub forwards links that use the old name.

This is a clean break. Skill names, the instructions file and the working folders all changed, so a project that used v3 needs one migration step, described in [Upgrade from v3](#upgrade-from-v3).

1. It runs in eight tools: Claude Code, Codex, Antigravity, Grok Build, Pi, Cursor CLI, Hermes and Amp. Every tool with a plugin system gets a committed manifest that points at the same `skills/` folder (`.claude-plugin/`, `.codex-plugin/`, the root `plugin.json` for Antigravity, `.grok-plugin/`, the `pi` key in `package.json`, `.cursor-plugin/`), and the rest read one shared copy of the skills. You run `bash install.sh` and it installs for every tool it finds. Each tool has a support note under [`docs/hosts/`](docs/hosts/README.md) that says what is different there.
2. Every skill name starts with `ab-`. There are 54 skills, from `ab-brainstorming` to `ab-ship-pipeline`. The prefix keeps them apart from other skill packs in a shared skills folder. Two skills merged and one was renamed: `agent-teams` and `team-execution` are now `ab-orchestrate`, and `migrate-to-plugin` is `ab-migrate`. The full old-to-new list is [`docs/upgrade/v4-skill-names.tsv`](docs/upgrade/v4-skill-names.tsv).
3. Agents became helper prompts. The 29 v3 agent files are now 30 prompt files kept inside the skills that use them (`skills/<skill>/references/agents/<name>.md`). A skill hands one to a helper where the tool has subagents, and follows it in the main session where the tool has none; both ways return the same output. No prompt sets a model or an effort, so helpers work at the level you chose for the session.
4. `AGENTS.md` is the instructions file. Every one of the eight tools reads it. For Claude Code, `CLAUDE.md` holds the single line `@AGENTS.md`. The `ab-project-start` skill merges its sections into the files a project already has and never overwrites them.
5. Working files live in `.agent-blueprint/`. Plans in progress, review runs, debug notes, the team ledger and run state moved out of `.claude/`, which the other tools treat as foreign. Session notes are in `docs/context/STATUS.md`.
6. Team work runs in every tool. `ab-orchestrate` runs a plan through a task ledger in dependency-ordered waves. It uses helpers where the tool has them and runs the tasks one after another where it does not. Claude Code Agent Teams and Codex `multi_agent_v2` are optional extras on top of the ledger.
7. One ship runner for any tool. `skills/ab-ship-pipeline/scripts/run.sh --host <tool> "<feature>"` runs a feature end to end without you, starting a fresh session for every iteration. It pushes and opens the pull request only after its own secret scan. See [Unattended runs](#unattended-runs).
8. Hooks are optional. Claude Code gets 10 hook handlers and Codex 4. The other six tools run every pipeline without them.
9. New checks keep every skill portable. CI checks the rules all eight tools need (frontmatter, the `ab-` prefix, an 8,000-byte cap on every `SKILL.md`, no tool-specific variables), that every manifest and skill carries the same version, and that shared text matches its source. The full list is under [Consistency gates](#consistency-gates-ci).
10. `ab-migrate` cleans a v3 project. It finds what v3 left in a project, asks once, removes only the blueprint's own files behind a backup branch, and turns `CLAUDE.md` into `AGENTS.md`.
11. Each tool was tested before the release. A local smoke test ran a sample project through the main pipelines in every installed tool, and an evaluation compared v3.8.0 with v4.0.0 on the same tasks. The results are under [Tested in each tool](#tested-in-each-tool).

The decision record behind the change is [`docs/learnings/2026-10-portability-decision.md`](docs/learnings/2026-10-portability-decision.md), and the release notes are [`docs/releases/v4.0.0-release-notes.md`](docs/releases/v4.0.0-release-notes.md).

## Install

<p align="center">
  <img src="docs/images/eight-tools.png" alt="Each tool installs Agent Blueprint from the GitHub repository Ninety2UA/agent-blueprint by its own route. Claude Code adds the marketplace and installs the plugin, hooks included; Codex adds the marketplace, adds the plugin and trusts its hooks in /hooks; Antigravity installs from the full GitHub URL; Grok Build installs its plugin and confirms; Pi installs from the git: source; Hermes gets the installer's copy in ~/.hermes/skills. Cursor CLI and Amp read Claude Code's plugin; without it, Cursor CLI uses its own marketplace and /plugin, and Amp gets the installer's copy. Beside the repository, bash install.sh runs the same routes for every tool at once." width="90%">
</p>

Each tool installs Agent Blueprint from GitHub by its own route and updates it the same way. Find your tool in the table, or set up every tool on the machine at once with the installer.

### Hosted

Agent Blueprint also runs as a hosted agent, built on Vercel's [Eve](https://eve.dev/docs) framework, that you deploy to your own Vercel account, Railway or a server you run. It reads the same skills as the coding CLIs. You reach it from a web chat, Slack, Linear, Telegram, an MCP client such as Claude Code, or HTTP, name a GitHub repository and a feature, and it works through the same pipeline to a reviewed pull request. It pushes as a GitHub App you create for that one repository, so it can reach no other. Helpers run on the model their role is given through the Vercel AI Gateway, and the shell runs in a sandbox: Vercel Sandbox, Docker or Daytona.

It is not one of the eight tools below and nothing installs on your computer, so `install.sh` does not set it up. You pay for the model use through the AI Gateway and for the sandbox time where you run it.

- [The Hosted page](https://agent-blueprint.dbenger.com/hosted) builds a deploy link from your choices: where it runs, the sandbox, the channel and how it reaches the AI Gateway.
- [`eve/README.md`](eve/README.md) lists what to have ready, the three deploy routes, the variables and how to upgrade a running copy.
- [`docs/hosts/eve.md`](docs/hosts/eve.md) says what works differently there, including the skills that are limited.

### Install in your tool

| Tool | Command | Install route | Support note |
|---|---|---|---|
| Claude Code | `claude` | `claude plugin marketplace add Ninety2UA/agent-blueprint`, then `claude plugin install agent-blueprint@agent-blueprint`. The hooks run as soon as the plugin is on, and Cursor CLI and Amp read this plugin too | [claude-code.md](docs/hosts/claude-code.md) |
| Codex | `codex` | `codex plugin marketplace add Ninety2UA/agent-blueprint`, then `codex plugin add agent-blueprint@agent-blueprint`, then trust the hooks in `/hooks`. The Codex app installs the same plugin from its plugin directory | [codex.md](docs/hosts/codex.md) |
| Antigravity | `agy` | `agy plugin install https://github.com/Ninety2UA/agent-blueprint`. Antigravity needs the full URL and rejects the `owner/repo` form | [antigravity.md](docs/hosts/antigravity.md) |
| Grok Build | `grok` | `grok plugin install Ninety2UA/agent-blueprint`, then confirm when it asks. Grok Build needs this command even when Claude Code has the plugin | [grok-build.md](docs/hosts/grok-build.md) |
| Pi | `pi` | `pi install git:github.com/Ninety2UA/agent-blueprint` | [pi.md](docs/hosts/pi.md) |
| Cursor CLI | `cursor-agent` | Cursor CLI reads Claude Code's plugin, so once Claude Code has it there is nothing to do. To add it there: `claude plugin marketplace add Ninety2UA/agent-blueprint`, then `claude plugin install agent-blueprint@agent-blueprint`. Without Claude Code: `cursor-agent plugin marketplace add https://github.com/Ninety2UA/agent-blueprint`, then run `/plugin` in a session and install agent-blueprint | [cursor-cli.md](docs/hosts/cursor-cli.md) |
| Hermes | `hermes` | The installer gives Hermes its own copy in `~/.hermes/skills`, a folder only Hermes reads, with no config to edit: `git clone https://github.com/Ninety2UA/agent-blueprint.git && bash agent-blueprint/install.sh --only hermes` | [hermes.md](docs/hosts/hermes.md) |
| Amp | `amp` | Amp reads Claude Code's plugin, so once Claude Code has it there is nothing to do. To add it there: `claude plugin marketplace add Ninety2UA/agent-blueprint`, then `claude plugin install agent-blueprint@agent-blueprint`. Without Claude Code: `git clone https://github.com/Ninety2UA/agent-blueprint.git && bash agent-blueprint/install.sh --only amp`, which writes a copy in `~/.config/amp/skills` that only Amp reads | [amp.md](docs/hosts/amp.md) |

Give each tool one route, because a tool that sees the skills twice lists every skill twice. Cursor CLI and Amp read Claude Code's plugin, so once Claude Code has it they need nothing more. Grok Build loads no skills from Claude Code's plugin and needs its own command even then. If you installed 4.0, run the installer below once without `--only`. It installs each tool by its own route, then removes the copies 4.0 recorded in `~/.agents/skills`, `~/.grok/skills` and `~/.pi/agent/skills`.

### Codex in the CLI and the app

In the Codex CLI:

1. Add the marketplace:

   ```bash
   codex plugin marketplace add Ninety2UA/agent-blueprint
   ```

2. Add the plugin:

   ```bash
   codex plugin add agent-blueprint@agent-blueprint
   ```

3. Start a Codex session, run `/hooks` and trust the Agent Blueprint hooks. Codex runs none of them until you do, and every skill works without them.

In the Codex app, add the same marketplace and plugin from the app's plugin directory, then trust the hooks in `/hooks`.

The hooks add four checks: a pointer to `docs/context/STATUS.md` when a session starts, the prompt-injection guard on file writes (it reads Codex's `apply_patch` edits too), the commit-message check (on when `.agent-blueprint/config.json` sets `hooks.validateCommit`), and the Stop guard that keeps an interactive `ab-ship-pipeline` run going while its state file says `running`.

Right after the install, Codex offers `$ab-project-start`, the setup skill described under [Set up your project](#set-up-your-project). Codex's `$` picker shows a display name and a one-line description for every skill, such as Project Setup for `ab-project-start` and Brainstorming for `ab-brainstorming`. Two skills, `ab-plugin-update` and `ab-migrate`, stay manual-only, so Codex runs them only when you type their name.

To update, run `codex plugin marketplace upgrade agent-blueprint`, then `codex plugin add agent-blueprint@agent-blueprint` again. Codex keeps each version in its own cache folder, so the second command is the one that switches to the new release.

### Set up every tool at once

The installer finds the tools on your `PATH` and runs the route from the table for each one, with GitHub as the source:

```bash
git clone https://github.com/Ninety2UA/agent-blueprint.git
bash agent-blueprint/install.sh
```

It adds `--trust` to Grok Build's install so Grok does not stop to ask. For Cursor CLI without Claude Code, it adds the marketplace and lists `/plugin` as the step left for you, because a script cannot run it. When Claude Code's plugin covers Cursor, it leaves Cursor's marketplace alone, because Cursor shares it with every computer signed in to your account. If it had added that marketplace on this computer before, it tells you to uninstall Cursor's own copy in `/plugin`, where Claude Code's copy is marked "(Claude Code)". Without Claude Code's plugin, a marketplace that points somewhere other than GitHub, such as a local checkout or a fork, stays as it is too, and the installer prints the two commands that switch it to GitHub. It writes no shared `~/.agents/skills` copy, removes the copies an earlier version recorded, and ends by pointing you to the setup skill.

The installer needs `python3`, which it uses to read each tool's install records. If one tool's install fails, it still installs the others, then lists which tools finished and which failed and exits with an error. For each failed tool it says whether its current install stayed or had already been removed, so you know to run the installer again. Before it removes an install to replace it from GitHub, it checks that GitHub answers, so a dropped connection leaves the old install in place. Stopping it with Ctrl-C stops the whole run.

In the clone, `install.sh` takes these options:

```bash
bash install.sh --dry-run                    # print what would run or be copied, change nothing
bash install.sh --only claude,codex          # only these tools (claude,codex,agy,grok,pi,cursor-agent,hermes,amp)
bash install.sh --local                      # install from this clone instead of GitHub (use a clean clone or worktree)
bash install.sh /path/to/project             # install, then scaffold that project
bash install.sh --scaffold /path/to/project  # only scaffold a project's files
bash install.sh --copy-dir /path/to/skills   # copy the skills somewhere else, for a machine with no tool on PATH
```

### Check that your tool sees the skills

Start a session and ask which skills it has that start with `ab-`. You should see each of them once; the support note for your tool names its own listing command. Two skills, `ab-plugin-update` and `ab-migrate`, are manual-only and stay out of that list on purpose: they run only when you name them. In Codex you can also type `$` to open the skill picker, which shows each skill by its display name, such as Project Setup.

Reviews also go to a second AI provider when its coding CLI is installed and signed in on this machine (in Codex, a review swarm waits until you have allowed it). To stop that, ask for "ab-cross-model-review off" in a project, or "ab-cross-model-review off everywhere".

### Set up your project

Run the setup skill, `ab-project-start`, first thing in a new project, or when you add the blueprint to a project that already exists. Start it with `/ab-project-start` in Claude Code, Antigravity, Grok Build, Cursor CLI and Hermes; Claude Code's menu also lists it as `/agent-blueprint:ab-project-start`. In Codex it is `$ab-project-start`, and Codex offers it right after you install the plugin. In Pi it is `/skill:ab-project-start`, and in Amp you ask in plain words: "use the ab-project-start skill".

It creates `AGENTS.md`, the instructions every tool reads, with a one-line `CLAUDE.md` that imports it for Claude Code. Next to them go `docs/context/` (`CONVENTIONS.md`, `GOALS.md`, `STATUS.md` and `DECISIONS.md`), a `BACKLOG.md`, and `.gitignore` lines that keep its working files out of commits. The skill merges into files you already have and never overwrites them, then fills in your commands, goals and status from the code and a short conversation. [What you get](#what-you-get) shows the whole layout.

Open the session in the project folder. With no folder named, the skill refuses to run in your home folder or in `/`. In a folder that has files but is not a git repository, it shows what it would write and asks first. Inside a git repository it never runs `git init` again, names the repository's top folder, and commits nothing, so you can review the changes.

### Name a skill when you want a specific one

Every tool also picks a skill on its own when your request matches its description.

| Tool | How to name a skill |
|---|---|
| Claude Code, Antigravity, Grok Build, Cursor CLI, Hermes | `/` followed by the skill name, for example `/ab-brainstorming` |
| Codex | `$` followed by the skill name, for example `$ab-brainstorming` |
| Pi | `/skill:` followed by the skill name |
| Amp | Ask in plain words: "use the ab-brainstorming skill" (Amp removed user invocation of skills in May 2026) |

The setup skill is named the same way, as [Set up your project](#set-up-your-project) shows for each tool.

What each tool supports:

| Tool | Hooks | Helpers | Manual-only skills |
|---|---|---|---|
| Claude Code | 10 handlers | Subagents, worktree isolation | Kept out of the model's list |
| Codex | 4 handlers, after you trust them in `/hooks` | Subagents, file ownership | Kept out of the model's list |
| Antigravity | None | Subagents, worktree isolation | Kept out of the model's list (smoke test on 1.2.16) |
| Grok Build | None | Subagents, worktree isolation | Kept out of the model's list |
| Pi | None | With the `pi-subagents` package; inline without it | Kept out of the model's list |
| Cursor CLI | None | Subagents, worktree isolation | Kept out of the model's list |
| Hermes | None | Subagents (`delegate_task`), two per one-shot run | Cannot be enforced |
| Amp | None | Subagents, file ownership | Cannot be enforced |

## Quick start

1. Install the blueprint for your tool, as described in [Install](#install).
2. Set up a project. Open a session in your project and run the `ab-project-start` skill, first thing in a new project or when you bring the blueprint into an existing one. [Set up your project](#set-up-your-project) shows how to call it in each tool, and Codex offers it right after install. It adds `AGENTS.md` (with a one-line `CLAUDE.md` that imports it), `docs/context/`, `BACKLOG.md` and `.agent-blueprint/.gitignore`, merging into what is already there, then fills in conventions, goals and status from your code and a short conversation. It refuses to run in your home folder, and in a folder with files that is not a git repository it asks before writing. To add only the files without a session, run this from a clone of the repository:

   ```bash
   bash install.sh --scaffold /path/to/your/project
   ```

3. Design your first feature. Ask for the `ab-brainstorming` skill with your idea. It checks what the repository already answers, compares two or three approaches, asks you to approve a design, and saves a plan under `docs/plans/`. It asks for that approval once, and a design you already approved, or told it to build, goes ahead without a second question. Read the plan before anything runs, because it holds the details the design left open.
4. Build it, choosing how much you want to watch:
   - `ab-build-pipeline` runs the plan with a checkpoint after every stage.
   - `ab-ship-pipeline` runs it end to end with no checkpoints.
   - `ab-orchestrate` runs it as team work, in parallel waves.
5. Take the short path for small changes. A bug fix with an obvious cause, a typo, a config change or a test for existing behavior, touching under three files, goes through `ab-quick-fix`: a failing test, the fix, the whole test suite, a commit.
6. Hand over to the next session. Ask for `ab-session-wrap` at the end. It updates `docs/context/STATUS.md` from git history and the file system. Next time, `ab-resume-session` reads it back and tells you whether anything moved in between.

## Unattended runs

<p align="center">
  <img src="docs/images/ship-runner.png" alt="The ship runner loop: preflight, a fresh headless session per iteration, the state file read between iterations, and a secret scan before push and pull request" width="90%">
</p>

For a well-defined feature you want built hands-off, the ship runner drives `ab-ship-pipeline` through your tool's headless mode. Inside a session you can also ask for the skill with the feature; the runner is for running it from a terminal, without you.

### Start a run

1. Create a feature branch and make sure the working tree is clean. The runner refuses to run on the default branch, and needs git 2.29 or newer to work out what a push would publish.

   ```bash
   git switch -c feat/jwt-refresh
   ```

2. Start the runner with your tool and the feature. `--host` is one of `claude`, `codex`, `agy`, `grok`, `pi`, `cursor-agent`, `hermes`, `amp`; add `--dry-run` first to see the preflight and the command it would run without changing anything.

   ```bash
   bash <checkout>/skills/ab-ship-pipeline/scripts/run.sh --host codex "add JWT authentication with refresh tokens"
   ```

   The runner is `scripts/run.sh` inside the installed `ab-ship-pipeline` skill. Ask for that skill in a session and it prints the command with the installed path, or clone the repository and use the clone as `<checkout>`.

### What the runner does

1. Preflight. It checks that the tool is installed and signed in, records the remote and branch it will push to, and probes whether the tool's headless posture can write to `.git`. Where it cannot (Codex `workspace-write`), the skill leaves its work uncommitted with the message in `.agent-blueprint/run/commit-msg.md`, and the runner commits after each iteration. The runner's own commits and pushes skip the repository's git hooks, so run such checks in CI too.
2. The loop. Every iteration is a new headless session with a clean context. The skill locks the requirements as decisions, writes and verifies a plan, deepens it with research, builds it through `ab-orchestrate`, reviews and fixes until no P1 finding is left (three rounds at most by default), records what it learned, commits, and writes the pull request body. Between iterations the runner reads `.agent-blueprint/run/state.json`.
3. The finish check. Text the agent prints never ends a run. It is done only when the state file says `done`, there are new commits since the recorded base, the pull request body exists, and the provenance record names the skill and its version.
4. Publishing. The runner scans every commit the push would publish (each one the remote does not have yet, plus the run's own), their messages and the pull request body for secrets, including any `.env` file a commit added. Then it pushes exactly the commit it scanned, only to the remote and branch it recorded, and opens or updates the pull request. It stops as `needs-human` instead if it cannot read the remote's branches, if the git configuration (any file git reads, `.git/config` included) or the place a push would go changed during the run, or if those commits touch `.github/workflows` or `.github/actions` and you did not pass `--allow-ci-changes`. After it publishes, the runner deletes the run's working files under `.agent-blueprint/run/` (`state.json`, `pr-body.md`, `commit-msg.md`, `stop-guard.json` and the `provenance/` folder) and its own record outside the working tree. It keeps the logs, so the pull request and the logs are the record of a published run.

### When a run stops early

When the skill stops the run, it sets `blocked` or `needs-human` in `.agent-blueprint/run/state.json` and writes its `reason` there. When the runner stops it on one of its own checks (preflight, the stall rule, repeated tool errors, a publish check or the `--max` iteration limit), the runner prints the reason in the terminal and sets its exit code, and `state.json` may still say `running` or `done`. The stall rule ends a run as `blocked` when the stage, the commits and the team ledger stay unchanged for two iterations. The exit codes are 0 published, 1 usage or preflight, 2 blocked, 3 needs-human, 4 iteration limit and 130 interrupted.

For an unattended run, keep the runner's output, for example by redirecting it to a file. The runner logs what the tool printed in each iteration under `${XDG_STATE_HOME:-~/.local/state}/agent-blueprint/<repo hash>/logs/`, outside the working tree, but its own stop messages go only to the terminal. Fix the reported cause and continue with `--resume`. When that is not enough, the `ab-forensics` skill reads the run's logs, state and git history.

### How much each tool is allowed to do

Each tool runs with the least privilege that still finishes a run: Claude Code `--permission-mode auto`, Codex `workspace-write` with network on, Cursor CLI `--force --sandbox enabled`, Grok Build `--always-approve --sandbox workspace`. Pi, Amp and Antigravity can only run unguarded (`--dangerously-skip-permissions` or the equivalent), so the runner asks for `--allow-unguarded` before it starts one of them. On those tools the agent holds your git and `gh` credentials, and the runner's publish checks cannot contain it.

## Upgrade from v3

1. Install v4 for your tools, as described in [Install](#install). In Claude Code the new plugin is `agent-blueprint@agent-blueprint`; the old `claude-code-blueprint@claude-code-blueprint` stays installed until step 3, and the v4 session-start hook reminds you until then. `install.sh --legacy`, which copied v3 into a project's `.claude/`, is retired and points you at `ab-migrate`.
2. Clean each project with `ab-migrate`. Open a session in a project that used v3 and name the skill (it is manual-only). It lists what v3 left there: in-project copies of skills, agents and hooks, `scripts/ship.sh`, ship state under `.claude/`, and a `CLAUDE.md` that should become `AGENTS.md`. It asks once, removes only the files the blueprint installed, behind a `blueprint-v3-backup` branch, and makes no commit, so you review the diff and commit it yourself.
3. Remove the v3 plugin once no project needs the old skills:

   ```bash
   claude plugin uninstall claude-code-blueprint@claude-code-blueprint
   claude plugin marketplace remove claude-code-blueprint
   ```

4. Refresh the project files. Run `ab-project-start` in the migrated project. It adds the v4 files the project lacks and keeps every section your `AGENTS.md` already has.
5. Use the new names. `/build-pipeline` is now `ab-build-pipeline`, and the other skills gained the same prefix. The exceptions are `agent-teams` and `team-execution`, which merged into `ab-orchestrate`, and `migrate-to-plugin`, which became `ab-migrate`. The full map, the folder changes and what happened to each v3 instruction rule are in [`docs/upgrade/v4.md`](docs/upgrade/v4.md).

## Update

Each tool updates Agent Blueprint through its own route. Cursor CLI and Amp follow Claude Code's update when they read its plugin.

| Tool | How to update |
|---|---|
| Claude Code | `claude plugin marketplace update agent-blueprint`, then `claude plugin update agent-blueprint@agent-blueprint`, then `/reload-plugins` in a session |
| Codex | `codex plugin marketplace upgrade agent-blueprint`, then `codex plugin add agent-blueprint@agent-blueprint` again. Codex caches each version separately, so the second command is needed |
| Antigravity | Run `agy plugin install https://github.com/Ninety2UA/agent-blueprint` again |
| Grok Build | `grok plugin update agent-blueprint` |
| Pi | `pi update --extensions` |
| Cursor CLI | Claude Code's update when Cursor CLI reads its plugin. For Cursor's own install, `cursor-agent plugin marketplace update agent-blueprint`, then update agent-blueprint through `/plugin` in a session |
| Hermes | `git pull` in your clone of the repository, then `bash install.sh --only hermes` again |
| Amp | Claude Code's update when Amp reads its plugin. For the Amp-only copy, `git pull` in your clone, then `bash install.sh --only amp` again |

In any tool, the `ab-plugin-update` skill finds the route you used, runs it and checks the installed version against `main`. Before the release, each tool was installed by its route from a local checkout, in a clean profile, and listed every skill once, and `ab-plugin-update` moved a Codex install from 4.0.2 to 4.1.0 ([install record](docs/releases/v4.1.0-installs.md)).

## What you get

### Project structure

```
Plugin (installed in your tool, zero files in your project)
├── 54 skills            skills/<name>/SKILL.md with references/ (prompt files, procedures) and optional scripts/ and assets/
│                        ab-build-pipeline, ab-ship-pipeline, ab-brainstorming, ab-review-swarm, ab-orchestrate, ab-migrate, ...
├── 30 helper prompts    skills/<skill>/references/agents/<name>.md: a helper runs it where the tool has subagents, the session follows it where not
└── 10 hooks             hooks/claude-code.json (session-start, prompt-guard, validate-commit, sdd-cache pre and post, peer-notice,
                         read-injection-scanner, ship-loop, task-completed, teammate-idle) and hooks/codex.json (four of them)

your-project/ (scaffolded by ab-project-start)
├── AGENTS.md              # Project instructions; every tool reads it
├── CLAUDE.md              # One line, @AGENTS.md, so Claude Code loads the same file
├── BACKLOG.md             # Idea and bug capture inbox
├── blueprint.local.md     # Per-developer helper configuration (gitignored)
├── .agent-blueprint/      # The blueprint's working files; run/ and team/ are ignored, plans and notes are tracked
├── docs/
│   ├── context/           # STATUS.md (session continuity), GOALS.md, CONVENTIONS.md, DECISIONS.md
│   ├── plans/             # Implementation plans
│   ├── specs/             # Feature specifications
│   ├── decisions/         # Architecture decision records
│   ├── research/          # Spike results and evaluations
│   ├── learnings/         # LEARNINGS.md: patterns and gotchas learned here
│   └── solutions/         # Solved problems, written by ab-knowledge-compounding
├── src/                   # Your application code
├── tests/                 # Your test suite
└── infra/                 # Deployment and infrastructure
```

Run `ab-project-start` first thing in a new project, or when you add the blueprint to one that exists. It merges into the files you already have and never overwrites them. It refuses your home folder, asks before writing into a folder with files that is not a git repository, and never runs `git init` inside a repository. [Set up your project](#set-up-your-project) shows how to call it in each tool.

### What each piece does

| Component | Purpose |
|-----------|---------|
| AGENTS.md | The project instructions every tool loads: how work is done here and why, where things are, when to decide and when to ask. `CLAUDE.md` imports it for Claude Code. |
| Skills | Workflow steps that run at specific points: brainstorming, planning, test-driven development, debugging, review, team work, shipping, knowledge capture. Each is a folder with a `SKILL.md` under 8,000 bytes and its detail in `references/`. |
| Helper prompts | Prompt files for focused analysis (security, performance, architecture, research, plan checking) inside the skill that uses them. A helper runs one in its own context where the tool has subagents; otherwise the session follows the file itself. Both return the same output. |
| Hooks | Optional guards for Claude Code and Codex: a session-start pointer to `STATUS.md`, injection scanners, a commit-message check, the ship-pipeline Stop guard, the Agent Teams gates. No pipeline depends on them. |
| docs/context/ | Living project state: goals, status with the Session Continuity notes, conventions, locked decisions. `ab-session-wrap` updates it every session. |
| docs/solutions/ | Solved problems written by `ab-knowledge-compounding`, searched by `ab-brainstorming` and `ab-deep-research` before new work. |
| .agent-blueprint/ | Working files: run state, the team ledger, review runs, debug notes, plans in progress. Its own `.gitignore` keeps run state out of commits. |
| BACKLOG.md | Quick-capture inbox for ideas, bugs and tasks, sorted by `ab-backlog-triage` into prioritized work. |
| blueprint.local.md | Each developer's choice of which review and research helpers run for this stack. Gitignored. |

## Workflow

### The development loop

Every feature follows this flow:

<p align="center">
  <img src="docs/images/dev-loop.png" alt="Orient, design, plan, build, ship, then the next feature" width="90%">
</p>

1. Orient. Load context with `ab-project-status` or `ab-resume-session`, or set up with `ab-project-start`.
2. Ideate (optional). `ab-ideation` reads the codebase, the learnings and the git history and ranks improvement ideas.
3. Design. `ab-brainstorming` lays out the tradeoffs and gets your approval before any code is written.
4. Plan. The approved design becomes tasks that record decisions, not code: file paths, each test and what it asserts, signatures, and a review focus list. You review the saved plan. Then deepen it with research (`ab-deepen-plan`), run it one task at a time (`ab-subagent-driven-development` or `ab-executing-plans`), or run it as team work (`ab-orchestrate`).
5. Build. Test-driven development, verification with evidence, and a review from a helper.
6. Ship. Merge the branch, update the project docs with `ab-session-wrap`, and record what was learned for the next session.

### Lightweight workflow for small changes

Bug fixes with an obvious cause, typos, config changes and tests for existing behavior take the short path, `ab-quick-fix`:

<p align="center">
  <img src="docs/images/lightweight-workflow.png" alt="Write a failing test, fix it, verify, commit" width="80%">
</p>

The boundary is three files: a change that touches three or more files, adds an API or changes a data model goes through `ab-brainstorming` and then `ab-build-pipeline`. The scaffolded `AGENTS.md` states the same rule.

### Autonomous pipeline: `ab-ship-pipeline`

<p align="center">
  <img src="docs/images/ship-pipeline.png" alt="Ship pipeline stages: requirements, plan, deepen, execute, review, knowledge capture, ship" width="90%">
</p>

`ab-ship-pipeline` runs the whole lifecycle without checkpoints: it locks assumptions as decisions, writes and verifies a plan, deepens it, builds it through `ab-orchestrate`, reviews until the findings converge, records what it learned, then commits and writes the pull request body. It tracks itself in `.agent-blueprint/run/state.json` and stops as `blocked` or `needs-human`, with a reason, when it cannot finish. Run it in a session by naming the skill, or unattended through the ship runner described in [Unattended runs](#unattended-runs).

### Quality gates

<p align="center">
  <img src="docs/images/quality-gates.png" alt="Quality gates" width="90%">
</p>

Five checkpoints hold at every stage:

| Gate | Rule | Enforced by |
|------|------|-------------|
| 1 | No code without design approval | `ab-brainstorming` |
| 2 | No production code without a failing test first | `ab-test-driven-development` |
| 3 | No fix without a root cause investigation | `ab-systematic-debugging` |
| 4 | No completion claim without fresh verification evidence | `ab-verification-before-completion` |
| 5 | No merge without code review | `ab-requesting-code-review` |

Gate 2 applies to code the agent writes. Code that existed before the task, or that you wrote or asked to keep, is never deleted to satisfy it; only code the agent wrote in the task before its test is thrown away and written again from a failing test.

### Consistency gates (CI)

The repository checks itself against its own files, not against numbers someone typed. CI runs every gate on every pull request, and `AGENTS.md` lists them for maintainers.

| Command | Checks |
|---------|--------|
| `bash scripts/check-drift.sh` | Count claims in the manifests, the README, `AGENTS.md` and the README hero's source in `site/motion/readme-hero/` match the tree: 54 skills, 10 hooks, 30 helper prompts, and Codex's description counts the command handlers in `hooks/codex.json`. The site source in `site/src/` and the other motion sources in `site/motion/` state no literal skill, helper or hook count, and every skill sits in exactly one README phase table. It also fails when README.md or the site source brings back adoption or ecosystem wording |
| `npx astro check` (in `site/`) | Type errors in the site's `.astro` and TypeScript files, under Astro's strict settings. Run it after `npm ci` in `site/` |
| `python3 scripts/check-site.py site/dist` | The built site against the tree: one page per skill, each helper prompt once on the Skills page, the counts and version the pages state, no `SKILL.md` in the build, no adoption or ecosystem wording, internal links that resolve, and a title, description and canonical link on every page. Build the site first with `npm ci` and `npm run build` in `site/`, which needs Node 22.12 or later |
| `node --test 'site/test/**/*.test.mjs'` | The site's data modules against the tree, such as the README, SKILL.md, release and tutorial parsers, each section's page order and llms.txt. On the built pages: a title and description of their own, the sitemap, the Changelog page, no Kit page (it is served by `npm run dev` only), islands that hydrate only on first interaction, and no script or stylesheet from another origin. Run it from the repository root with the glob quoted, after the site build: without `site/dist` the built-page tests skip |
| `python3 scripts/check-skill-collisions.py` | Frontmatter YAML, `references/` pointers and § headings resolve, no near-duplicate descriptions |
| `python3 scripts/check-portability.py` | The rules for all eight tools: agentskills frontmatter with only the allowed metadata keys, the `ab-` prefix, the 8,000-byte cap, no tool variables or cross-skill paths, no slash names, the manual-only pairing, no text Hermes would quarantine, and every skill's Codex display name and one-line description, with no display name used twice |
| `python3 scripts/check-manifests.py` | Every host manifest and every skill's `metadata.version` agree with the release; interface assets resolve to files inside the repository, and Codex categories use supported values |
| `python3 scripts/sync-shared.py --check` | Shared snippets and prompt copies match their sources |
| `python3 -m unittest discover -s tests/gates` | The gate and skill-contract tests |
| `claude plugin validate --strict .claude-plugin/plugin.json` | The plugin manifest, with Claude Code's own validator |

The ship runner has its own tests under `tests/runner/`, which drive `run.sh` against a fake tool. The smoke test in `tests/smoke/` runs outside CI because it needs the real tools and their accounts: before a release, it runs a sample project through the main pipelines in every installed tool's headless mode and writes a pass/fail table per tool. A tool that fails only because of a vendor bug ships marked degraded in its support note, with a link to the upstream issue; a failure in the blueprint's own code blocks the release.

## Team work and swarms

Helpers run one at a time or in coordinated groups. The same patterns work in every tool: a helper runs where the tool has subagents, and the session does the work itself where it does not.

### Team work (`ab-orchestrate`)

`ab-orchestrate` runs a plan as a team, with your session as the lead. The lead keeps a task ledger in `.agent-blueprint/team/<run>/`, groups the tasks into waves by dependency (tasks that share a file never share a wave), and starts one helper per task, each owning its files or working in its own worktree. Only the lead commits: it integrates each finished task, commits it, and runs an integration check between waves. It looks at the checkout before and after every wave, so edits you make meanwhile stay out of its commits. A wave has four tasks by default and never more than the tool's helper limit in `skills/ab-orchestrate/references/host-limits.tsv` (Claude Code 64, Codex 4, Pi 4 with `pi-subagents`, Hermes 3 interactive and 2 one-shot; Antigravity, Grok Build, Cursor CLI and Amp document no limit). A run can resume from the ledger in another session or another tool.

<p align="center">
  <img src="docs/images/wave-orchestration.png" alt="Wave orchestration: dependency-ordered waves with an integration check between them" width="90%">
</p>

If you have switched on a native team feature, the lead uses it on top of the ledger, as `skills/ab-orchestrate/references/native-extras.md` describes: Claude Code Agent Teams (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`, interactive sessions only, with the blueprint's TeammateIdle and TaskCompleted hooks) and Codex `multi_agent_v2` (`multi_agent_v2 = true` under `[features]`, long-lived helpers that take follow-up tasks). The ledger stays the task list either way.

<p align="center">
  <img src="docs/images/agent-teams.png" alt="Optional native team features on top of the ledger: your session leads backend, frontend and test teammates that each own their files, and only the lead commits" width="90%">
</p>

### Review swarm (`ab-review-swarm`)

Reviews a change with specialized reviewers in parallel: quality, simplicity and tests every time; security, performance, conventions, frontend, architecture, data and schema when the diff calls for them. One more reviewer joins them on [another provider's model](#cross-model-review-ab-cross-model-review) when you have its CLI. A validator re-checks the findings, and a synthesizer merges them into one prioritized P1/P2/P3 report.

<p align="center">
  <img src="docs/images/review-swarm.png" alt="Review swarm: parallel reviewers, a validator and a findings synthesizer" width="90%">
</p>

### Cross-model review (`ab-cross-model-review`)

The swarm's own reviewers all run on your session's model and share its blind spots. So every swarm gets one more reviewer, on another provider's model. That reviewer is a coding CLI you have installed and signed in to. In Claude Code it is Codex, or Antigravity or Grok Build when Codex is not ready; in Codex it is Claude Code first. Its findings are validated and merged with the others, and the report says which CLI and model they came from.

It is on from the start, unattended runs included; only in Codex does a swarm want your permission first ([below](#what-it-needs)). Before anything is sent, one line names the provider and the requested model and says that the reviewed code goes there. The line is a notice: nothing waits for an answer.

#### Switch it off

| Where | Do this |
|---|---|
| One project | Ask for "ab-cross-model-review off" |
| Every project | Ask for "ab-cross-model-review off everywhere" |
| One session or a CI job | Set `AGENT_BLUEPRINT_PEER=off` in its environment |
| Everyone who works in a repository | Commit `{"crossModelReview": {"mode": "off"}}` in its `.agent-blueprint/config.json`; a branch that removes it is still reviewed under it |

"on" in place of "off" brings it back. "ab-cross-model-review check" says whether it is on, who would review and what each CLI is missing, and sends nothing.

#### What it needs

One of those CLIs, signed in, from another provider than the one your session runs on, plus Node 22.13 or newer with `npx`, `jq`, Python 3 and `git`. On Windows it needs WSL. Where something is missing, the review runs as before and its report says why nobody else reviewed.

In Claude Code and Codex the session's provider is known. Antigravity, Cursor CLI, Grok Build, Hermes and Amp each offer models of several providers, so there you set `hostProvider` once in `~/.agent-blueprint/config.json`; until then nothing is sent on its own. In Pi it is known when the session runs on a provider's own service.

In Codex a review swarm sends no code to another provider until you have allowed it. Ask once for "ab-cross-model-review on everywhere", and put the rule it prints into `~/.codex/rules/agent-blueprint.rules`. Until then the swarm runs without the second reviewer, and its report says why. A review you ask for by name ("have Claude Code review this") often goes out without these steps, because Codex can take the request itself as permission; it can also refuse. [The Codex page](docs/hosts/codex.md#what-is-missing-or-different) has the details.

#### What is sent

The change, the plan or spec it has to meet, and whatever the reviewer reads in a private copy of your project's tracked files. The copy leaves out hidden files, files that hold a key or a password, and instruction files for agents. The change is searched for keys and passwords first, and a hit stops the pass. Files your project closes to agents, in `.cursorignore` or in Claude Code's `Read` rules for example, are not sent ([the full list](skills/ab-cross-model-review/references/routes.md)). Each reviewer runs on your own login, plan and limits with that provider, under its terms. The blueprint never asks for a login, and never reads or copies one.

#### What it cannot promise

The reviewer is told to read and is refused everything else, including what you have allowed its CLI for good, and the reviewed repository cannot change how a reviewer starts. That is best effort and no sandbox: the CLI runs as you and can read what you can read. Use a container where that is not acceptable.

#### Choose the reviewer

Name the reviewer, the model and the effort in the conversation ("have Codex look at this with gpt-6.3-astra at high") or for good in the settings file ([`settings.md`](skills/ab-cross-model-review/references/settings.md)). Cursor CLI, OpenCode and Pi review only when you name them. A plan or another document goes to a second model only when you ask for it.

Seen running with a real login on Linux: Codex, Claude Code, Antigravity, Grok Build and Cursor CLI. On macOS: Codex, Claude Code and Antigravity. OpenCode and Pi are not tested with one yet. [`routes.md`](skills/ab-cross-model-review/references/routes.md) has the versions, and how each CLI is kept to reading.

### Research swarm (`ab-deep-research`)

Five helpers research a topic in parallel before planning: past learnings, framework docs for the installed versions, industry practice, git history, and a map of the code the change touches. A synthesizer turns their findings into one brief.

<p align="center">
  <img src="docs/images/research-swarm.png" alt="Research swarm: five parallel researchers and a research synthesizer" width="90%">
</p>

### Knowledge loop (`ab-knowledge-compounding`)

Each solved problem becomes a searchable document in `docs/solutions/`, which `ab-brainstorming` and `ab-deep-research` search before new work.

<p align="center">
  <img src="docs/images/knowledge-loop.png" alt="Knowledge loop: solve, record, search, plan, repeat" width="90%">
</p>

### Swarms or team work

| Pattern | Best for | How it works |
|---------|----------|-------------|
| Swarms (`ab-review-swarm`, `ab-deep-research`) | Analysis: the same input through different lenses | Read-only helpers; a synthesizer merges the outputs |
| Team work (`ab-orchestrate`) | Implementing a plan's tasks | Task ledger, waves, file ownership or worktrees, lead-only commits |

A typical feature combines them: `ab-deep-research`, then `ab-brainstorming`, then `ab-orchestrate`, then `ab-review-swarm`.

## Model and effort

The blueprint never picks a model or an effort level for you, in any tool. No skill or helper prompt sets either one, so a pipeline reasons at whatever level your session runs, and a helper inherits that choice wherever the tool passes it on. The blueprint never switches models to save effort.

The one reviewer on another provider's model ([Cross-model review](#cross-model-review-ab-cross-model-review)) runs on that CLI's default model and effort, unless you name a model or an effort for it. For Claude Code that is the default of your plan, because it runs without your settings file there.

| Tool | Set the model | Set the effort | Do helpers inherit them? |
|---|---|---|---|
| Claude Code | `/model` in a session, or `claude --model <model>` | `/effort`, `claude --effort <level>`, or `CLAUDE_CODE_EFFORT_LEVEL`; a level saved in settings applies below those | Yes, on the session's model: a helper with no effort of its own runs at the session level (verified on 2.1.284), unless you set `CLAUDE_CODE_SUBAGENT_EFFORT` (2.1.316), which gives helpers a level of their own |
| Codex | `/model` in a session, or `codex -m <model>` | `model_reasoning_effort` in `~/.codex/config.toml` (`low` to `ultra`, by model) | Yes: a subagent inherits the parent's model and effort unless configured otherwise, and `spawn_agent` can set effort per helper |
| Antigravity | `/model` in a session (saved), or `agy --model <model>`; `agy models` lists them | `agy --effort low\|medium\|high\|xhigh\|max` | Not verified: a subagent definition can set a model tier, and no per-dispatch override is documented |
| Grok Build | `/model`, `grok -m <model>`, or `[models] default` in `~/.grok/config.toml` | `--effort none\|minimal\|low\|medium\|high\|xhigh\|max` | Not verified: per-dispatch model and effort are not documented |
| Pi | `/model`, or `pi --model <pattern>[:thinking]` | `/thinking`, or `--thinking off\|minimal\|low\|medium\|high\|xhigh\|max` (clamped to the model) | Only with the `pi-subagents` package, which takes a per-dispatch `model:"provider/id:level"`; inheritance not verified |
| Cursor CLI | `/model` picker, or `cursor-agent --model 'id[effort=high]'` | Inside the model string: `id[effort=high]`; there is no separate effort flag | Helpers defined in agent files can say `model: inherit`; for the blueprint's helpers, not verified |
| Hermes | `/model` in a session, or `hermes -m <model> --provider <provider>` | `/reasoning high` in a session, or `agent.reasoning_effort` in `~/.hermes/config.yaml` | No: helpers use the global `delegation.model` and `delegation.reasoning_effort` settings |
| Amp | The model selector below the prompt box, per thread and changeable mid-thread, or `amp --model <provider/name>` (also in `-x`); new threads start on the Staff Pick | `--effort <level>` with the model (in `-x` it needs `--model`); without it the model's default | Yes for the model: Task helpers run the thread's model, per Amp's docs |

### Claude Code specifics

Opus 5.6 is the default model from CLI 2.1.354. Fable 5.2, Opus 5.6, Sonnet 5.6 and Haiku 5.5 start sessions at `medium` effort, Opus 4.7 at `xhigh` and other models at `high`; a level you saved for Opus 5.5 or Sonnet 5.5 does not carry over to 5.6. A level set with `--effort`, `/effort` or the environment variable wins over settings, and settings win over the model default. To make these models think less, lower the level: a prompt line asking for less thinking does little on them. Some reference points:

| Session setting | Fits |
|-----------------|------|
| Opus 5.6 at `medium` (its starting level) | The default for pipeline runs; where Anthropic's guide says to start |
| Opus 5.6 at `high` or `xhigh`, or Fable 5.2 at `high` | Hard, long or high-stakes work; slower and costlier (Fable 5.2's API price per token is twice Opus 5.6's) |
| Opus 5.6 at `low` | Small tasks, quick fixes and questions |

Helpers: a helper runs at the session's level on the session's model. `CLAUDE_CODE_SUBAGENT_EFFORT` sets one level for every helper that names none. A helper on another model would use that model's saved or default level (2.1.317); no skill sets a helper model.

The ship runner passes no model or effort flag of its own, so an unattended run uses the defaults you saved in the tool.

## Skills reference

<p align="center">
  <img src="docs/images/skills-map.png" alt="Map of the 54 skills by phase" width="90%">
</p>

Each skill is a folder under `skills/` with a `SKILL.md` that stays under 8,000 bytes and a `references/` folder with the detail it loads at the point of use.

### Pipelines

| Skill | What it does | When |
|-------|-------------|------|
| [ab-build-pipeline](skills/ab-build-pipeline/) | Runs a feature through eight supervised stages (discuss, brainstorm, plan, execute, review, verify, optional deploy check, knowledge capture) with a checkpoint after each | A feature you approve stage by stage |
| [ab-ship-pipeline](skills/ab-ship-pipeline/) | Ships a feature end to end with no checkpoints, tracked in `.agent-blueprint/run/state.json`; the ship runner drives it unattended | A well-defined feature you want built hands-off |
| [ab-quick-fix](skills/ab-quick-fix/) | A small, well-understood change through a short test-first loop, then a commit on a branch | Under three files, obvious approach |
| [ab-orchestrate](skills/ab-orchestrate/) | Runs a plan as team work: ledger, dependency-ordered waves, file ownership or worktrees, lead-only commits, review and sign-off | Four or more tasks, some independent |

### Design phase

| Skill | What it does | When |
|-------|-------------|------|
| [ab-brainstorming](skills/ab-brainstorming/) | Turns an idea into an approved design: settles what the repository answers, challenges the premise, compares two or three approaches, saves the plan. Never asks twice for a design you approved | Before any new feature |
| [ab-discuss](skills/ab-discuss/) | Captures and locks your decisions before planning, with prior art from ADRs, plans and learnings | Ambiguous choices ahead of a plan |
| [ab-ideation](skills/ab-ideation/) | Generates grounded improvement ideas from learnings, structure and git history, and saves five to seven ranked survivors | "What's worth building?" |
| [ab-writing-plans](skills/ab-writing-plans/) | Turns an approved design into a plan that records decisions, not code: file paths, each test and what it asserts, signatures, verification commands, review focus | After design approval |
| [ab-deepen-plan](skills/ab-deepen-plan/) | Enriches a plan with five read-only research helpers in parallel; findings go under each section as research notes | A plan that needs more evidence |
| [ab-deep-research](skills/ab-deep-research/) | Researches a topic with five helpers in parallel and writes one synthesized brief | Before planning something unfamiliar |
| [ab-spike-exploration](skills/ab-spike-exploration/) | A timeboxed, hands-on spike with throwaway code that answers one technical question, reported to `docs/research/` | Significant technical uncertainty |
| [ab-scope-cutting](skills/ab-scope-cutting/) | Cuts a feature to the smallest useful deliverable with MoSCoW and checks the must-haves still ship | Feature too large or deadline at risk |

### Execution phase

| Skill | What it does | When |
|-------|-------------|------|
| [ab-executing-plans](skills/ab-executing-plans/) | Executes a plan in batches of three tasks with a checkpoint after each batch and a whole-branch review at the end | Plan execution in this session |
| [ab-subagent-driven-development](skills/ab-subagent-driven-development/) | A fresh helper per task, then a spec reviewer and a code reviewer, with fix rounds until both pass | Plan execution with two-stage review |
| [ab-autonomous-loop](skills/ab-autonomous-loop/) | Runs a plan's tasks with no checkpoints: verify, tick, commit, retry after a written reflection, stop on a circuit breaker or a risk score | "Just do it all" |
| [ab-test-driven-development](skills/ab-test-driven-development/) | Red, green, refactor: one failing test, the least code that passes, the whole suite, then refactor. Keeps code that existed before the task | Any new code |
| [ab-source-driven-development](skills/ab-source-driven-development/) | Writes framework- and library-specific code from the official docs for the installed version, citing the URL or marking it unverified | Framework or library APIs |
| [ab-dispatching-parallel-agents](skills/ab-dispatching-parallel-agents/) | One focused helper per independent problem, all started at once, then integrated | Two or more unrelated failures |
| [ab-using-git-worktrees](skills/ab-using-git-worktrees/) | An isolated git worktree on a new branch for feature or parallel work | Before major features |

### Quality phase

| Skill | What it does | When |
|-------|-------------|------|
| [ab-systematic-debugging](skills/ab-systematic-debugging/) | Root cause before any fix: classify, reproduce, trace, one hypothesis at a time against evidence tiers, fix test-first | Any bug or test failure |
| [ab-verification-before-completion](skills/ab-verification-before-completion/) | Fresh evidence before any completion claim: the output that would prove it false, the full command, its exit code | Before saying work is done |
| [ab-requesting-code-review](skills/ab-requesting-code-review/) | A fast single-reviewer review of a guarded range with the code-reviewer helper | After a task or before a merge |
| [ab-receiving-code-review](skills/ab-receiving-code-review/) | Acts on review feedback by verifying each item first, then one change at a time with a test, or a technical pushback | When review feedback arrives |
| [ab-review-swarm](skills/ab-review-swarm/) | Specialized reviewers in parallel, findings validated and merged into one P1/P2/P3 report | Significant changes |
| [ab-iterative-refinement](skills/ab-iterative-refinement/) | Review, fix and review again until the findings converge (fast, deep or perfect) | Ship pipeline reviews, `ab-build-pipeline --iterate N` |
| [ab-add-tests](skills/ab-add-tests/) | Backfills tests for code that has none, ranked by risk, with you choosing which gaps to fill | Improving coverage |
| [ab-browser-testing](skills/ab-browser-testing/) | Verifies UI changes in a real browser through a browser automation tool, including error states and viewports | After UI changes |
| [ab-cross-model-review](skills/ab-cross-model-review/) | One reviewer on another provider's model, through a coding CLI you have signed in to; part of every swarm unless switched off | `ab-review-swarm`, or "have Codex look at this" |
| [ab-document-review](skills/ab-document-review/) | Three-pass review of a document (accuracy against the repository, clarity, completeness) with a verdict | Specs, plans, READMEs, runbooks |

### Completion phase

| Skill | What it does | When |
|-------|-------------|------|
| [ab-finishing-a-development-branch](skills/ab-finishing-a-development-branch/) | Tests, a plan audit against the diff, then merge locally, push and open a PR, or keep the branch; discards only on request | After all tests pass |
| [ab-pr-workflow](skills/ab-pr-workflow/) | The pull request lifecycle: checks on the pushed commit, a body that states the motivation, a secret scan of the body and every outgoing commit, self-review, comment resolution, merge onto a green main | Creating or finishing a PR |
| [ab-session-wrap](skills/ab-session-wrap/) | Ends a session from git history and the file system: rewrites the Session Continuity notes in `docs/context/STATUS.md`, records learnings, updates the docs | End of a session |
| [ab-knowledge-compounding](skills/ab-knowledge-compounding/) | Records a solved problem in `docs/solutions/` with search terms and cross-links | After a non-trivial problem |
| [ab-changelog-generation](skills/ab-changelog-generation/) | Release notes from git history in Keep a Changelog format | Preparing a release |

### Session management

| Skill | What it does | When |
|-------|-------------|------|
| [ab-project-start](skills/ab-project-start/) | Scaffolds `AGENTS.md`, `CLAUDE.md`, `docs/context/` and `BACKLOG.md` by merging, then fills in conventions, goals and status | New project, or adding the blueprint to one |
| [ab-project-status](skills/ab-project-status/) | Where the project stands: code state, work in flight, goal progress, top three next actions | Start of a session |
| [ab-resume-session](skills/ab-resume-session/) | Reloads what earlier sessions left and checks whether HEAD moved since the handoff | Picking up earlier work |
| [ab-pause-checkpoint](skills/ab-pause-checkpoint/) | A quick mid-session snapshot plus the execution state in `docs/context/STATE.md` | Stepping away |
| [ab-context-checkpoint](skills/ab-context-checkpoint/) | A timestamped recovery point with progress, decisions, next steps and open questions | Before risky operations or a long session |
| [ab-session-continuity](skills/ab-session-continuity/) | Keeps `docs/context/STATE.md` current across session boundaries with a HEAD stamp | During wave orchestration |
| [ab-backlog-triage](skills/ab-backlog-triage/) | Sorts the `BACKLOG.md` inbox into prioritized, typed items against the goals | When the inbox grows |
| [ab-health-check](skills/ab-health-check/) | Nine areas (build, tests, lint, dependencies, conventions, docs, backlog, git, cross-model review) checked with the project's own commands | Periodic check |

### Operations

| Skill | What it does | When |
|-------|-------------|------|
| [ab-codebase-mapping](skills/ab-codebase-mapping/) | Maps an unfamiliar codebase, read-only, into structured documentation with file paths | Before modifying unfamiliar code |
| [ab-resolve-in-parallel](skills/ab-resolve-in-parallel/) | Fixes a batch of independent items at once, one helper per item, then checks for conflicts | PR comments, review findings, test failures |
| [ab-deployment-verification](skills/ab-deployment-verification/) | A go/no-go check across eight areas with concrete evidence | Before a production deployment |
| [ab-migration-planning](skills/ab-migration-planning/) | A migration plan where every step can be undone: blast radius, expand-contract steps, rollbacks | Database, API or dependency migrations |
| [ab-performance-profiling](skills/ab-performance-profiling/) | Measure, profile, one optimization at a time against the noise floor, reverted attempts recorded | When something is slow |
| [ab-dependency-management](skills/ab-dependency-management/) | Adds, upgrades and removes dependencies through five gates, pinned and committed with the lockfile | Dependency changes |
| [ab-forensics](skills/ab-forensics/) | Diagnoses a failed, stalled or aborted automated run after the fact from its logs, run state and git history | A ship run that did not finish |

### Orchestration primitives

| Skill | What it does | When |
|-------|-------------|------|
| [ab-wave-orchestration](skills/ab-wave-orchestration/) | Groups dependent tasks into waves of parallel helpers with an integration check between waves | Four or more tasks with mixed dependencies |
| [ab-swarm-orchestration](skills/ab-swarm-orchestration/) | Several read-only specialist helpers on the same input, one dimension each, merged by a synthesizer | Custom swarms |

### Meta

| Skill | What it does | When |
|-------|-------------|------|
| [ab-writing-skills](skills/ab-writing-skills/) | Writes, edits and tests skills that load in every supported tool: agentskills frontmatter, the 8,000-byte cap, capability snippets, prompt files, a test first | Creating or changing skills |
| [ab-plugin-update](skills/ab-plugin-update/) | Upgrades Agent Blueprint itself through each tool's own updater, or a new run of the installer for Hermes and Amp, then checks the version. Manual-only | Upgrading the blueprint |
| [ab-migrate](skills/ab-migrate/) | Cleans a v3 install out of a project and renames `CLAUDE.md` to `AGENTS.md` behind a backup branch. Manual-only | Moving a project from v3 |

## Helper prompts reference

Helpers are prompt files inside the skills that use them (`skills/<skill>/references/agents/<name>.md`). A skill starts a helper where the tool has subagents and follows the same file itself where it does not; either way the result comes back in the prompt's Output section. A prompt that several skills use has one source and identical copies, checked by `scripts/sync-shared.py --check`. A few long prompts keep material they need only in some runs in a companion note beside them (`<prompt>-<topic>.md`).

| Helper | Domain | When it runs |
|-------|--------|-----------------|
| [code-reviewer](skills/ab-review-swarm/references/agents/code-reviewer.md) | Standards, correctness, plan compliance | After a major step or before merge |
| [architecture-strategist](skills/ab-review-swarm/references/agents/architecture-strategist.md) | Structural patterns, service boundaries | Reviewing PRs, adding services, refactoring |
| [security-sentinel](skills/ab-review-swarm/references/agents/security-sentinel.md) | OWASP, auth flows, vulnerability scanning | Before deployment, after auth, payment or API work |
| [code-simplicity-reviewer](skills/ab-review-swarm/references/agents/code-simplicity-reviewer.md) | Unneeded code and over-engineering | After implementation is complete |
| [performance-oracle](skills/ab-review-swarm/references/agents/performance-oracle.md) | Bottlenecks, N+1 queries, algorithmic complexity | After features are built, on performance concerns |
| [best-practices-researcher](skills/ab-deep-research/references/agents/best-practices-researcher.md) | Industry standards, library documentation | When external guidance is needed |
| [git-history-analyzer](skills/ab-deep-research/references/agents/git-history-analyzer.md) | How the code evolved and why | When the reason behind code matters |
| [learnings-researcher](skills/ab-deep-research/references/agents/learnings-researcher.md) | Past solutions, decisions, patterns | Before planning: searches `docs/` for prior art |
| [plan-checker](skills/ab-deepen-plan/references/agents/plan-checker.md) | Plan validation, gap detection | After writing a plan, before execution |
| [integration-checker](skills/ab-swarm-orchestration/references/agents/integration-checker.md) | Component wiring, connection validation | After implementation: checks that components connect |
| [bug-reproduction-validator](skills/ab-systematic-debugging/references/agents/bug-reproduction-validator.md) | Bug reproduction, fix verification | When debugging: validates repro steps and fixes |
| [codebase-mapper](skills/ab-codebase-mapping/references/agents/codebase-mapper.md) | Architecture, conventions, stack analysis | Onboarding to unfamiliar code or before modifying it |
| [pr-comment-resolver](skills/ab-pr-workflow/references/agents/pr-comment-resolver.md) | Targeted PR comment resolution | Processing review feedback: one comment per helper |
| [test-gap-analyzer](skills/ab-add-tests/references/agents/test-gap-analyzer.md) | Coverage gaps, test generation | Improving coverage or before major refactors |
| [research-synthesizer](skills/ab-deep-research/references/agents/research-synthesizer.md) | Combining the research helpers' output | After parallel research |
| [deployment-verifier](skills/ab-deployment-verification/references/agents/deployment-verifier.md) | Deployment readiness | Before deploying: checks eight areas |
| [schema-drift-detector](skills/ab-review-swarm/references/agents/schema-drift-detector.md) | Unrelated schema or migration changes | Reviewing PRs: catches scope creep in the data layer |
| [frontend-reviewer](skills/ab-review-swarm/references/agents/frontend-reviewer.md) | UI code quality | Reviewing frontend code: accessibility, responsiveness, performance |
| [convention-enforcer](skills/ab-review-swarm/references/agents/convention-enforcer.md) | `CONVENTIONS.md` compliance | Reviewing code against project standards |
| [data-integrity-guardian](skills/ab-review-swarm/references/agents/data-integrity-guardian.md) | Migration safety, transactions, rollback plans | PRs with migrations, schema changes, data transforms |
| [test-coverage-reviewer](skills/ab-review-swarm/references/agents/test-coverage-reviewer.md) | Test quality, meaningful assertions, edge cases | After implementation: checks that tests validate behavior |
| [framework-docs-researcher](skills/ab-deep-research/references/agents/framework-docs-researcher.md) | Current framework docs for the installed versions | Before planning features that use specific framework APIs |
| [codebase-context-mapper](skills/ab-deep-research/references/agents/codebase-context-mapper.md) | The files and dependencies one change touches | Before planning a change |
| [integration-verifier](skills/ab-wave-orchestration/references/agents/integration-verifier.md) | Cross-task integration | After a wave: checks that parallel work fits together |
| [findings-synthesizer](skills/ab-review-swarm/references/agents/findings-synthesizer.md) | Merging review swarm output | After `ab-review-swarm`: removes duplicates and prioritizes the findings |
| [pattern-mapper](skills/ab-executing-plans/references/agents/pattern-mapper.md) | Existing files that new code should follow | Between research and execution |
| [implementer](skills/ab-subagent-driven-development/references/agents/implementer.md) | One plan task, test first, with a self-review | Subagent-driven development: a fresh helper per task |
| [spec-reviewer](skills/ab-subagent-driven-development/references/agents/spec-reviewer.md) | Built what the task asked, nothing more | Subagent-driven development: after each implementer, before code review |
| [doc-claim-verifier](skills/ab-document-review/references/agents/doc-claim-verifier.md) | Claims in docs against the codebase | Reviewing READMEs, ADRs, runbooks after a refactor |
| [findings-validator](skills/ab-review-swarm/references/agents/findings-validator.md) | Independent re-check of review findings | Between `ab-review-swarm` and synthesis: drops false positives |

### How helpers run

A helper runs in its own context where the tool can start one; otherwise the main session follows the prompt file itself. Each prompt opens with a role header (what it may change, whether it is safe at lower effort, and that it starts no helpers of its own) and ends with an Output section, so both paths return the same shape.

Single dispatch, one helper for one job:

```
Main session -> helper with references/agents/security-sentinel.md -> findings -> act on results
```

Swarm dispatch, several helpers on the same input with different lenses:

<p align="center">
  <img src="docs/images/dispatch-swarm.png" alt="Swarm dispatch: parallel reviewers, findings synthesizer, one report" width="90%">
</p>

Wave dispatch, parallel within a wave and sequential between waves:

<p align="center">
  <img src="docs/images/dispatch-wave.png" alt="Wave dispatch: parallel within waves, an integration check between them" width="90%">
</p>

Team dispatch, with a native team feature switched on: long-lived teammates with file ownership and messaging, on top of the ledger:

<p align="center">
  <img src="docs/images/dispatch-team.png" alt="Team dispatch: teammates with file ownership, shared tasks and messaging" width="90%">
</p>

## Customization

### Adapting to your project

After installing, ask for the `ab-project-start` skill to fill in:

- `GOALS.md`: three to five project objectives with a priority each
- `CONVENTIONS.md`: the stack, the test, lint and dev commands, naming, file layout
- `STATUS.md`: the current state, known issues, recent work
- `AGENTS.md`: the instructions every tool loads; the scaffold merges its sections into an existing file and keeps yours

### Adding your own skills

The blueprint's skills are installed once. Project-specific skills live in your project's own skills folder (`.agents/skills/` for the tools that read it, or wherever your tool looks). Ask for the `ab-writing-skills` skill to write one; it holds the rules and a test against a baseline:

- agentskills frontmatter only (`name`, `description`, plus `argument-hint` and `disable-model-invocation`), no `model` or `effort`
- the whole `SKILL.md` under 8,000 bytes, with detail moved into `references/` at the point of use
- other skills named in prose, never with a slash, because every tool invokes skills differently
- steps that depend on the tool written with the capability snippets in `skills/ab-writing-skills/references/capability-snippets.md` (helper step, asking the user, task tracking, working folder, provenance, no-commit mode, bundled scripts), so the skill runs in every tool
- no tool variables such as `${CLAUDE_PLUGIN_ROOT}`, no `$ARGUMENTS`, no path outside the skill's own folder

```text
> Create a skill for database migration workflows
# The ab-writing-skills skill will:
# 1. Run a few realistic tasks without the skill
# 2. Write the smallest text that fixes the failures
# 3. Run the same tasks with it, then trim what makes no difference
```

### Adding your own helper prompts

Put a prompt file in the skill that dispatches it, under `references/agents/<name>.md`, with no frontmatter. Open it with a one-line role header (what it may change, whether it is safe at lower effort, and that it starts no helpers of its own) and end it with an `## Output` section, so a helper run and an inline run return the same shape. The skill hands work to it with the helper-step snippet. The `ab-writing-skills` skill covers the details.

### Native features in each tool

The blueprint uses a tool's native features only as opt-ins: no pipeline depends on a gated or experimental capability. Where a native feature overlaps something the blueprint does, the table says why the blueprint's own mechanism stays the default.

| Native feature | How the blueprint uses it | Requirements |
|------------------|--------------------|--------|
| Claude Code Agent Teams and Codex `multi_agent_v2` | Optional extras for `ab-orchestrate` on top of the ledger; team work runs without them in every tool | Switched on by you: `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` (interactive sessions only) or `multi_agent_v2 = true` under `[features]` |
| Claude Code `/goal` | A complement for interactive runs; the ship runner and its state file are the guarantee, because a skill cannot invoke `/goal` and it does not run headless | None; generally available in the CLI |
| Native `/loop` and ScheduleWakeup (Claude Code) | Adds scheduled reruns, but `/loop` stays in one session and does not reset context, stop on repeated failure or notice a run getting worse, so `ab-autonomous-loop` keeps its own circuit breaker and degradation checks | None |
| Workflow tool, `/workflows`, ultracode (Claude Code) | Opt-in for very large autonomous fan-outs; wave orchestration stays the portable default | Paid plans, the API and Bedrock, Vertex or Foundry; in `claude -p` only behind a `Workflow` allow rule, auto or bypass mode, or a PreToolUse hook |
| Fast mode (Claude Code) | Opt-in only | Fable 5.2 (2.1.321 or later) and Opus 5.5; Opus 5 as a research preview. Opus 5.6 has none yet, and Opus 4.8's ended on 2026-11-30 |
| Session limits (Claude Code) | Swarms and research stay within the native limits: since CLI 2.1.224 there is no per-session subagent total, only a concurrency cap and a nesting depth; `host-limits.tsv` records the other tools' limits | 64 concurrent subagents by default, 32 on a machine with 4 GB of memory or less (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`; 20 before 2.1.349), spawn depth 3 (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`), 200 web searches per session |
| Native injection hardening (Claude Code Agent tool) | Adds to the blueprint's own read and write scanners (Claude Code and Codex hooks) and the data markers helpers wrap around external text, which cover the main-session reads and writes native hardening does not see | None |
| Bundled `/deep-research` workflow (Claude Code) | Claude Code bundles a web-search workflow of that name; the blueprint's research swarm is `ab-deep-research`, so the two names do not collide | None |
| Codex plugin listing | Codex's `$` picker shows each skill's display name and one-line description, and Codex offers `ab-project-start` right after install | Checked on Codex 0.160.0 |
| Hermes skill security scan | Skills, prompt files and instruction files carry none of the phrases Hermes treats as injection, no instruction to edit the instructions file by name, and no HTML comments; the portability gate checks the same | Runs on every skill Hermes installs or indexes |

### Adjusting quality gates

The gates are written into the skill files. To relax one (for example, no code review for docs-only changes), edit the corresponding skill's `SKILL.md` and add your exception; keep the file under 8,000 bytes.

## Documentation structure

The scaffold includes example docs in `docs/decisions/`, `docs/plans/`, `docs/specs/` and `docs/research/`, so you can see the expected format right away. They are marked as examples; delete them when you start your project.

| Example file | Shows how to write |
|-------------|----------------------|
| `docs/decisions/001-example-project-structure.md` | Architecture decision records |
| `docs/plans/2026-03-04-example-user-auth.md` | Implementation plans that record decisions |
| `docs/specs/example-csv-export.md` | Feature specifications with acceptance criteria |
| `docs/research/example-jwt-refresh-strategies.md` | Research docs with findings and recommendations |

The `docs/` folder uses these categories, each with its own lifecycle:

| Folder | Contains | Lifecycle |
|-----------|----------|-----------|
| `docs/context/` | STATUS.md (with the Session Continuity notes), GOALS.md, CONVENTIONS.md, DECISIONS.md | Updated every session |
| `docs/plans/` | `YYYY-MM-DD-topic.md` implementation plans | Created per feature, archived when done |
| `docs/specs/` | `feature-name.md` specifications | Created before building, stable after approval |
| `docs/decisions/` | `NNN-kebab-case-title.md` ADRs | Created when choosing between options, permanent |
| `docs/research/` | Spike results, tool evaluations | Created during exploration, referenced later |
| `docs/learnings/` | LEARNINGS.md: patterns and gotchas | Appended by `ab-session-wrap` |
| `docs/solutions/` | Solved problems | Created by `ab-knowledge-compounding`, searched by `ab-brainstorming` and `ab-deep-research` |

## How it works under the hood

### Context loading order

Every tool loads `AGENTS.md` from the project root as its instructions. Claude Code loads it through the `@AGENTS.md` line in `CLAUDE.md` (a symlink works too); Amp, Cursor CLI, Grok Build, Pi, Hermes, Codex and Antigravity read `AGENTS.md` directly. From there a session reads, in this order:

1. `AGENTS.md`: how work is done here and why, where things are, the skills to use, when to decide and when to ask
2. `docs/context/STATUS.md`: the Session Continuity notes and what is in flight
3. `docs/context/CONVENTIONS.md`: the stack and the commands, read before writing code
4. `docs/context/STATE.md`: execution state for resuming work in progress (wave progress, finished tasks)
5. `docs/context/GOALS.md` and `DECISIONS.md`: what the project is for and what is locked
6. `BACKLOG.md`: what is waiting
7. `docs/solutions/` and `docs/learnings/`: searched before planning
8. `blueprint.local.md`: which helpers run for this stack
9. Skills: picked from their descriptions as the work calls for them, or named by you
10. Helper prompts: run by the skills that use them, in a helper or inline

In Claude Code and Codex the session-start hook also points the session at `STATUS.md`; elsewhere `AGENTS.md` says to read it first.

### Context window management

Large features can fill a session's context. The blueprint has several layers against that:

| Layer | Mechanism | What it does |
|-------|-----------|-------------|
| Prevention | Helper isolation | Where the tool has subagents, each helper works in a fresh context and the main session sees only its output |
| Fresh context per iteration | The ship runner | Starts a new headless session per iteration in any tool; state persists through git, the plan file and `state.json` |
| Session guard | `ship-loop.sh` (Stop hook, Claude Code and Codex) | Keeps an interactive ship run from stopping while `state.json` says `running`; stands down under the runner |
| Circuit breakers | `ab-autonomous-loop` | Stops after three iterations with no progress or five identical errors, notices rising difficulty and churn on the same files, and writes a reflection before every retry |

The runner and the Stop hook solve different problems. The hook catches an interactive session that quits early (same session, growing context). The runner handles a context that is full: a fresh session per iteration with the state on disk, in every tool, with or without hooks.

### Session continuity

The Session Continuity section of `docs/context/STATUS.md` is the handoff note between sessions, and between tools:

```markdown
## Session Continuity

**Last session:** 2026-03-04

**What was done:**
- Implemented JWT refresh token rotation
- Added rate limiting middleware
- Fixed Safari redirect loop (root cause: SameSite cookie attribute)

**What's remaining:**
- Integration tests for token refresh edge cases
- Load testing the rate limiter

**Start here:** Run the failing integration tests in tests/auth/refresh.test.ts

**Current state of the code:**
- Build: passing
- Tests: 2 failing (expected: the ones we need to write)
- Uncommitted changes: none
```

`ab-session-wrap` rewrites it at the end of each session from git history and the file system, never from an earlier summary, and `ab-resume-session` reads it first.

## Error recovery

The scaffolded `AGENTS.md` has a "When something goes wrong" table for the first six situations below; the last row is about the ship runner.

| Situation | Recovery |
|-----------|----------|
| A test fails after a code change | Don't iterate blindly; use the `ab-systematic-debugging` skill |
| Merge conflict | Read both sides, understand the intent, then resolve |
| Broken build after a dependency update | Pin the previous version and put the upgrade in `BACKLOG.md` |
| Corrupted worktree | Create a fresh one from main and cherry-pick the finished commits |
| A helper returns bad results | Verify the findings before acting on them |
| Lost uncommitted changes | Check `git stash list`, `git reflog`, `git fsck --lost-found` |
| A ship run stalls or stops | Read the runner's last output and exit code. `.agent-blueprint/run/state.json` holds a `reason` when the skill stopped the run; after a stop by the runner it can still say `running` or `done`. The `ab-forensics` skill reads the logs, run state and git history |

## Tested in each tool

Before the release, each of the eight tools installed Agent Blueprint by its own route in a clean profile and listed every skill exactly once ([`docs/releases/v4.1.0-installs.md`](docs/releases/v4.1.0-installs.md)). A local smoke test (`tests/smoke/`) then ran a sample project through each tool's headless mode. It covered discovery of every skill, the manual-only rule, hooks, debugging, and two checks for this release's skill fixes (existing code kept under TDD, and an approved design taken as approved). [`docs/releases/v4.1.0-smoke.md`](docs/releases/v4.1.0-smoke.md) has the table with times and reasons, and each support note under `docs/hosts/` repeats its tool's results.

| Tool | Version tested | Result |
|---|---|---|
| Claude Code | 2.1.296 | Installs with each skill once; every check passes |
| Codex | 0.160.0 | Installs with each skill once; every check passes, and every hook runs once trusted |
| Antigravity | 1.3.3 | Installs with each skill once; every check passes |
| Cursor CLI | 2026.10.01 | Installs with each skill once, through Claude Code's plugin or `--plugin-dir`; every check passes |
| Grok Build | 1.0.34 and 1.0.52 | Installs with each skill once; discovery, hooks, the manual-only rule and debugging pass |
| Pi | 0.73.1 | Installs with each skill once by its own route |
| Hermes | 0.19.0 | Installs with each skill once by its own route |
| Amp | 0.0.1791360091 | Installs with each skill once, through Claude Code's plugin or its own copy |

An evaluation then ran the same fixture tasks on v3.8.0 and v4.0.0 in Claude Code ([`docs/releases/v4.0.0-eval.md`](docs/releases/v4.0.0-eval.md)). Build, review and debug passed on both versions, with no task getting worse. v4 is slower and costs more per task (review took 7m21s instead of 3m08s), because a v4 pipeline writes a provenance record, runs reviews as a swarm with a validator, and takes debugging all the way to a regression test. The ship pipeline was not part of the evaluation: one run costs about $40 and nearly two hours, and the smoke test above already shows it passing end to end.

## Release history

<details>
<summary>v2.3 to v4.5.0</summary>

| Version | Date | What changed |
|---|---|---|
| v4.5.0 | 2027-01-01 | Every review swarm gets one more reviewer, on another provider's model, when that provider's coding CLI is installed and signed in. New skill ab-cross-model-review, which also switches it off for a project or everywhere. |
| v4.4.0 | 2026-12-31 | Shorter skills for the current models, fixes for runs that could lose files or miss findings, and no context monitor hook. Model, effort and limit notes for Opus 5.6, Codex 0.180 and the other tools. |
| v4.3.3 | 2026-12-05 | The pipelines spend less on helpers, and every review, plan check and reproduction check still runs in a fresh subagent. ab-systematic-debugging reproduces before its first edit, a review re-checks fixes in the session, and the framework docs researcher answers only what its brief names: 21 percent cheaper at `xhigh` on the smoke eval. |
| v4.3.2 | 2026-11-23 | The build and ship pipelines start research helpers only when a change calls for them, ab-requesting-code-review holds one risk list that sends a change to ab-review-swarm, and a dependency the user named is added unless a maintenance, license or security check flags it. |
| v4.3.1 | 2026-11-22 | The hosted agent moves to eve 1.3.0: `edit_file` carries the `write_file` guards, Postgres copies run the world's own recovery, and reasoning `none` is refused for Anthropic roster roles. `install.sh` stops a host CLI that never answers, ab-executing-plans' stop list matches its decision boundary, and `tests/smoke/eval.sh --compare` measures one build against another or against no plugin. |
| v4.3.0 | 2026-11-22 | Reviews, wave checks and plan checks fail closed: a reviewer that never reported is listed as not reviewed, a review runs on its head with no uncommitted edits to the files it reviews, a wave with listed issues or zero tests run does not pass, and a plan's check must fail before its task. Helpers start fresh, the context monitor counts the main session only, and a blocked ship run is named at the next session start. New gate rules for frontmatter value shapes, positional placeholders and bundled scripts; model and effort notes for Fable 5.2, Opus 5.5 and Amp's model selector. |
| v4.2.1 | 2026-11-07 | The hosted agent runs every code or docs change through its five stages, ends a run cleanly when a helper stops and pushes its branch, keeps one branch and pull request per chat, and shows a waiting or stopped stage in the web chat. The CLIs change only in the version number. |
| v4.2.0 | 2026-11-05 | Agent Blueprint also runs as a hosted agent on Vercel's Eve framework, which you deploy to your own Vercel account, Railway or server and reach from a web chat, Slack, Linear, Telegram, an MCP client such as Claude Code, or HTTP. The eight coding CLIs install the same skills as in 4.1.1, and `install.sh --only eve` points to the Hosted page instead. |
| v4.1.1 | 2026-10-13 | `install.sh` no longer removes or replaces Cursor CLI's marketplace, which Cursor shares with every computer on your account. It tells you what to uninstall or switch yourself instead. |
| v4.1.0 | 2026-10-12 | Each tool installs Agent Blueprint with its own command, and `install.sh` runs those commands for every tool at once. TDD keeps code that existed before the task, brainstorming accepts a design you already approved, `ab-project-start` refuses the home folder and nested repositories, and Codex gets display names, icons and a setup step. |
| v4.0.2 | 2026-10-12 | The injection scanners match whole words, so "Blueprint" no longer reads as an injection attempt. New projects get `docs/context/DECISIONS.md`, and `ab-brainstorming` writes each design section out before asking for approval. |
| v4.0.1 | 2026-10-07 | Cursor CLI and Amp no longer list every skill twice next to Claude Code. On a machine with Claude Code and either of them, `install.sh` writes no shared copy: Codex gets its own plugin, Grok Build, Pi and Hermes each get a copy in their own skills folder, and the copy an earlier install left in `~/.agents/skills` is removed. |
| v4.0.0 | 2026-10-07 | `claude-code-blueprint` becomes Agent Blueprint: one set of skills, each named with the `ab-` prefix, that installs natively in eight coding CLIs. Agents became helper prompts inside the skills that use them, `AGENTS.md` is the instructions file, and working files moved to `.agent-blueprint/`. Team work and the ship runner run in every tool, hooks are optional, new gates keep every skill portable, and `ab-migrate` cleans a v3 project. |
| v3.8.0 | 2026-09-28 | Plans record decisions instead of code, and you review the saved plan before it runs. A security finding can be rejected only with a quoted refutation. Reviews start at the merge base and include untracked files. Opus 5.5 defaults documented. CI fails on frontmatter that isn't valid YAML and on references that don't resolve. |
| v3.7.1 | 2026-09-12 | Four large skills split into a short `SKILL.md` plus references. Fixes to finishing a branch from a worktree and to detecting a moved HEAD when resuming. |
| v3.7.0 | 2026-09-12 | A plan audit before a branch is finished, discarding work only on request, one rule for when an agent decides and when it asks, a fix loop that resumes the same implementer, tests that must be able to fail, and fetched text treated as data. |
| v3.6.0 | 2026-09-11 | Task tracking moved to a plan-scoped progress file after Claude Code removed its task tools on newer models. Platform limits refreshed. `ab-plugin-update` tries `claude plugin update` first. CI validates the plugin manifest. |
| v3.5.2 | 2026-07-20 | A bug-reproduction validator checks disputed repros and non-trivial fixes in a fresh context. |
| v3.5.1 | 2026-07-20 | Leftover command names from before v3.2 removed. The site and the README list every skill, and the drift gate checks the site grids and the promo source. |
| v3.5.0 | 2026-07-19 | Brainstorming maps unfamiliar decisions, CI flags near-duplicate skill descriptions, debugging covers LLM-specific security risks, and reviewers get the change and its contract without the author's claims. |
| v3.4.0 | 2026-07-17 | A copyable `/goal` prompt for interactive ship runs, the drift gate that derives every count from the files, and hooks that start without a shell. |
| v3.3.0 | 2026-05-12 | A read-injection scanner hook, data markers around external text, persistent debug session files, `ab-forensics`, a doc-claim verifier, a pattern mapper and an opt-in commit-message check. |
| v3.2.1 | 2026-04-21 | Eighteen fixes from a full audit, among them hook syntax checks for TypeScript and Python and a safer subprocess call. |
| v3.2.0 | 2026-04-13 | Commands merged into skills, so every workflow loads its full content when named. |
| v3.1.0 | 2026-04-10 | A native Claude Code plugin: install once, no engine files in your project, project files scaffolded on demand. |
| v2.3 | 2026-03 | Interface context in plans, a prompt-injection guard hook, stub tracking, verification commands in every plan step, suppression lists for reviewers, a premise check in brainstorming, and trigger testing for skill descriptions. |

GitHub Releases carry the full notes for each version.

</details>

## FAQ

<details>
<summary><strong>Which tool should I use?</strong></summary>

Whichever you already use. The tables under [Install](#install) show what each one gets: hooks only in Claude Code and Codex, helpers everywhere except Pi without `pi-subagents`, and manual-only skills kept out of the model's list everywhere except Amp and Hermes. Every pipeline is written to run in all eight tools, and [Tested in each tool](#tested-in-each-tool) shows where the smoke test confirmed it. The support note under `docs/hosts/` for yours says what is different there and how it did in the smoke test.
</details>

<details>
<summary><strong>Does it work without hooks?</strong></summary>

Yes. Hooks exist only for Claude Code (`hooks/claude-code.json`, 10 handlers) and Codex (`hooks/codex.json`, 4; Codex runs them after you trust them in `/hooks`). The other six tools lose only what the hooks add: the session-start pointer to `docs/context/STATUS.md`, the injection scanners on reads and writes, the commit-message check, the fetch cache, the line that shows who a cross-model review goes to, the ship-pipeline Stop guard and the Agent Teams gates. No pipeline depends on any of them, and the ship runner drives an unattended run through `state.json` in every tool.
</details>

<details>
<summary><strong>Can I use this with an existing project?</strong></summary>

Yes. The blueprint installs in your tool and adds no engine files to your project. Install it, then run the `ab-project-start` skill in the project ([how to call it in each tool](#set-up-your-project)): it adds `AGENTS.md` and `docs/` by merging into what exists, and never overwrites your code or instructions. In a folder with files that is not a git repository, it shows what it would write and asks first. Inside a repository it runs no second `git init`, names the repository's top folder and commits nothing, so you review the changes before you commit them.
</details>

<details>
<summary><strong>What does ab-project-start set up, and when do I run it?</strong></summary>

It creates `AGENTS.md`, a one-line `CLAUDE.md` that imports it, `docs/context/` with `CONVENTIONS.md`, `GOALS.md`, `STATUS.md` and `DECISIONS.md`, a `BACKLOG.md`, and `.gitignore` lines for its working files. It merges into what is there and never overwrites it, then fills in the commands, goals and status from your code and a few questions. Run it first thing in a new project, or when you bring the blueprint into one that exists. Call it with `/ab-project-start` in Claude Code, Antigravity, Grok Build, Cursor CLI and Hermes, `$ab-project-start` in Codex and `/skill:ab-project-start` in Pi, or ask Amp to "use the ab-project-start skill". Codex offers it right after you install the plugin.
</details>

<details>
<summary><strong>Do I need all the skills?</strong></summary>

No. A skill runs when a request matches its description or when you name it. If you never do test-driven development, `ab-test-driven-development` never runs. You can also delete any skill folder you don't want, as long as no pipeline or other skill you keep runs it.
</details>

<details>
<summary><strong>How do helper prompts differ from skills?</strong></summary>

Skills are instructions for the main session: they guide the work during your conversation. Helper prompts are files a skill hands to a helper for focused analysis (a security audit, a plan check, a deep code review) that works better in a fresh context. Where the tool has subagents the helper runs in its own context; where it does not, the session follows the prompt itself. Both return the prompt's Output section.
</details>

<details>
<summary><strong>Will this slow my sessions down?</strong></summary>

`AGENTS.md` adds a small amount of context. Skills load when they run, not up front, and each `SKILL.md` stays under 8,000 bytes with its detail in `references/`, read at the point of use. A full pipeline does take longer than a single prompt, because it plans, reviews and verifies: see the evaluation under [Tested in each tool](#tested-in-each-tool).
</details>

<details>
<summary><strong>Does my code go to another AI provider?</strong></summary>

From 4.5.0, yes, when you have a second provider's coding CLI installed and signed in. Every review swarm then gives the change to one reviewer there, and says so in one line before it sends. In Codex a swarm does so only after you have allowed it, while a review you ask for by name can go out without that step. Ask for "ab-cross-model-review off" to stop it in a project, or "ab-cross-model-review off everywhere". A team can rule it out for a repository by committing `{"crossModelReview": {"mode": "off"}}` in `.agent-blueprint/config.json`, or allow only some reviewers with `{"crossModelReview": {"peers": ["claude"]}}`. [Cross-model review](#cross-model-review-ab-cross-model-review) lists what is sent. The hosted agent has no second CLI and sends nothing this way.
</details>

<details>
<summary><strong>What does the second provider's review cost?</strong></summary>

One review per swarm, charged to your plan or API account with that provider and counted against its limits. It reviews the first round only: a loop that fixes and reviews again leaves it out of the later rounds. It runs beside the other reviewers, takes one to ten minutes and ends by itself after twenty.
</details>

<details>
<summary><strong>Can I use this with Claude Code in my IDE?</strong></summary>

Yes. The plugin works the same in the Claude Code CLI and in its VS Code and JetBrains extensions.
</details>

<details>
<summary><strong>How do I update the blueprint?</strong></summary>

Each tool updates through its own route, and [Update](#update) gives the command for each. In any tool, the `ab-plugin-update` skill finds the route you used, runs it and checks the version. Your project files (`AGENTS.md`, `docs/`, `BACKLOG.md`) are never touched.
</details>

<details>
<summary><strong>How do I move a 4.0 install to the new routes?</strong></summary>

Run the installer once more, without `--only`: `git pull` and `bash install.sh` in the clone you have, or clone it again with the command under [Set up every tool at once](#set-up-every-tool-at-once). It installs each tool by its own route, then removes the copies 4.0 recorded in `~/.agents/skills`, `~/.grok/skills` and `~/.pi/agent/skills`, touching only the skills it recorded. If one tool's install fails, the others still install, the installer names the one that failed, and the copies that install would replace stay until a later run succeeds. A run with `--only` retires an old copy only for the tools in that run, and keeps the shared copy, with a warning, while a tool outside the run still reads it. If you install with a tool's own command instead and keep the old copy, that tool lists every skill twice.
</details>

<details>
<summary><strong>How do I move a project from v3 (claude-code-blueprint)?</strong></summary>

Follow [Upgrade from v3](#upgrade-from-v3): install v4, run `ab-migrate` in each project, remove the v3 plugin, refresh the project files with `ab-project-start`. The name map and the folder changes are in [`docs/upgrade/v4.md`](docs/upgrade/v4.md).
</details>

<details>
<summary><strong>What are the example docs? Should I keep them?</strong></summary>

The scaffold includes example files in `docs/decisions/`, `docs/plans/`, `docs/specs/` and `docs/research/` that show the expected format for each kind of document. They are marked as examples. Delete them when you start your own project.
</details>

<details>
<summary><strong>Do small bug fixes need the full brainstorm and plan flow?</strong></summary>

No. `ab-quick-fix` covers small, well-understood changes (under three files, obvious approach): write a failing test, fix it, verify, commit. The scaffolded `AGENTS.md` states the boundary.
</details>

<details>
<summary><strong>What are swarms and when should I use them?</strong></summary>

A swarm runs several helpers in parallel on the same input. `ab-review-swarm` reviews a change from several angles and merges the findings; `ab-deep-research` runs five researchers before planning. Use swarms for significant changes: they cost more tokens and catch what a single reviewer misses. For a small change, a single `ab-requesting-code-review` is usually enough.
</details>

<details>
<summary><strong>How does team work differ from swarms?</strong></summary>

Swarms are read-only helpers that analyze the same input and report to a synthesizer. Team work (`ab-orchestrate`) implements a plan: the lead keeps a task ledger, runs tasks in dependency-ordered waves with each helper owning its files, and commits each finished task itself. It runs in every tool, one task after another where the tool has no helpers, and uses Claude Code Agent Teams or Codex `multi_agent_v2` when you have switched them on.
</details>

<details>
<summary><strong>Is an unattended run safe?</strong></summary>

The runner uses the least-privileged headless posture each tool offers, scans every outgoing commit and the pull request body for secrets before it pushes, pushes only to the remote and branch it recorded at preflight, and stops as `needs-human` if the git configuration or the push target changed during the run or the commits to publish touch CI configuration. Pi, Amp and Antigravity can only run unguarded, so they need `--allow-unguarded`, and there the agent holds your git and `gh` credentials. Amp's headless threads are visible to your workspace by default, according to its docs.
</details>

<details>
<summary><strong>How do I choose which helpers run for my project?</strong></summary>

Edit `blueprint.local.md` (gitignored, so each developer can choose). It lists which review and research helpers `ab-review-swarm` and `ab-deep-research` start. Comment out the ones that don't apply to your stack; a frontend reviewer has nothing to do on a CLI tool.
</details>

## Contributing

Contributions are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules skills follow so they run in every tool, the gates to run before a pull request, and the AI-assistance line a pull request body ends with. If you've built a useful skill or helper prompt, consider sending it.

## License

MIT License. See [LICENSE](LICENSE) for details.

---

<p align="center">
  <sub>Agent Blueprint runs in Claude Code, Codex, Antigravity, Grok Build, Pi, Cursor CLI, Hermes and Amp. By Ninety2UA.</sub>
</p>
