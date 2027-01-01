# Settings

The user's file is `~/.agent-blueprint/config.json`. Everything for this pass sits under `crossModelReview`, and every key may be left out:

```json
{
  "crossModelReview": {
    "mode": "auto",
    "peer": "codex",
    "model": "gpt-6.3-astra",
    "effort": "high",
    "projects": { "/Users/ana/work/shop": "off" },
    "hostProvider": "google",
    "keepEnv": ["SHOP_REGISTRY_TOKEN"]
  }
}
```

| Key | What it does |
|---|---|
| `mode` | `auto` (the default) or `off`. An `auto` that stands in the file, here or for the project, is the user's own word, and the notice says so. |
| `peer` | The reviewer to use every time: `codex`, `claude`, `agy`, `grok`, `cursor-agent`, `opencode` or `pi`. Without it the first ready one of Codex, Claude Code, Antigravity and Grok Build is taken whose provider is not the one this session runs on. |
| `model` | A model of that `peer`, in the peer's own spelling. Without it the CLI uses its own default. OpenCode and Pi need one, written `provider/model`. |
| `effort` | The reasoning effort, in the peer's own words. Codex, Claude Code, Antigravity and OpenCode take one. It belongs to the `peer` beside it; without a `peer` it goes to whichever reviewer is taken, if that one takes an effort. |
| `projects` | `off` or `auto` for one project, by the path of its main folder. It goes before `mode`. |
| `hostProvider` | `openai`, `anthropic`, `google` or `xai`: the provider this session runs on, used only where it cannot be told. |
| `keepEnv` | Names of secret variables the reviewer's CLI needs. Others are removed from its environment. |

`off` and `on` write `mode` or `projects` and leave the rest of the file alone. `off --everywhere` also removes the projects that were switched on by themselves; `on --everywhere` leaves those that were switched off. Change the other keys by editing the file, and only on the user's word.

## Who decides

1. What the user says in the conversation (`--asked`, `--peer`, `--model`, `--effort`).
2. `AGENT_BLUEPRINT_PEER=off` for the session.
3. The project's entry, then `mode`.
4. The repository's own `.agent-blueprint/config.json`. It can hold `"mode": "off"`, and `peers`, a list that shortens who may be taken. So a team can keep a repository's code with the providers it has agreed to. A shorter list can mean that another of the user's own CLIs is next in line. It cannot add a reviewer, name a model or switch the pass on.

The repository's file counts twice: as it is checked out, and as it is in the commit the change is made against. A branch that deletes the rule is still reviewed under it. The switches are read again when the review is sent, so switching off in between holds.

A settings file that cannot be read means the pass is not run.

## When the provider of this session is unknown

Claude Code and Codex are recognized, and Pi when its last reply came straight from Anthropic, OpenAI, Google or xAI. Antigravity, Cursor, Grok Build, Hermes and Amp each offer models of several providers, so the script does not guess: the automatic pass is not run until `hostProvider` is set once. A reviewer the user names runs anyway, and its findings are marked as not independent of this session.
