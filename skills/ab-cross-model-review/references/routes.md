# Routes

Each reviewer is the CLI installed on this machine, on the user's own login and limits. It is started through `acpx`, which speaks the Agent Client Protocol to all of them. `npx` fetches `acpx` (0.18.0 to 0.28.0) and, for three of them, the adapter between `acpx` and the CLI. npm's own settings apply, a minimum release age among them.

Needed: Node 22.13 or newer with `npx`, `jq`, Python 3, and `git` for a change. On Windows use WSL.

| Reviewer | Provider | Taken automatically | How it is kept to reading | Served model |
|---|---|---|---|---|
| `codex` | OpenAI | yes | a permission profile that only reads; your MCP servers, hooks, plugins, connected apps and `notify` program off | reported |
| `claude` | Anthropic | yes | only its tools for reading and searching; safe mode, so no project settings, hooks, plugins or MCP servers | reported |
| `agy` | Google | yes | settings of its own that deny writes and commands | reported |
| `grok` | xAI | yes | rules that deny commands, edits, web access, helpers and MCP tools; hooks and MCP servers of Claude Code and Cursor off | reported |
| `cursor-agent` | of the model | when named | ask mode, and rules that deny commands, edits and MCP tools | not reported |
| `opencode` | of the model | when named, with a model | an agent of its own that has only the tools for reading and searching; project settings off | not reported |
| `pi` | of the model | when named, with a model | read tools only; your MCP servers off | not reported |

For all of them `acpx` refuses every permission request other than a read, and gives them no MCP servers. What the user has allowed a CLI for good, such as a command, an MCP tool or every request, does not apply to a review.

Some programs from the user's own settings can still start, because these CLIs have no switch for them: Grok Build's own hooks and MCP servers, the MCP servers, hooks and plugins of Cursor and OpenCode, and Pi's extensions. The reviewer cannot use their tools. For Cursor this rests on its documented rules and has not been tried with a user's own servers.

Settings an organization enforces stay in force. Its hooks run in Claude Code. Where it keeps an MCP server, hooks, plugins or the `notify` program of Codex on, Codex does not review, and the reason says so.

Claude Code also runs in its restricted mode where it has one (`claude --help` lists `--restricted`). That keeps it inside its working folder and leaves the user's settings files out, a model or effort set there included; name one under `model` and `effort` if it matters. A user whose settings hold an `env` block, or a program that gets a key such as `apiKeyHelper`, gets safe mode alone, and Claude Code then reads those settings, because the sign-in or the address of the service may be in them.

## What is sent, and what the reviewer can read

- The prompt holds the brief, the contract if there is one, and the change or document. A change above 160 KB is read from a file instead.
- The reviewer's working folder is private and temporary. It holds the change and a copy of the project's tracked files. Left out are hidden files, `node_modules`, links, files above 5 MB, files that hold a key or a password, and files with instructions for agents. Of `.github`, the folders `workflows` and `actions` and the files directly in it stay, apart from instruction files.
- The change is scanned for keys and passwords before anything is sent, and so are the document and the contract. A hit, or a change to an `.env` or key file, stops the pass.
- Files the project closes to agents are not shown, in the change or in the copy, and the report says how many changed files that was. Read for this: `.cursorignore`, `.geminiignore`, `.aiexclude` and `.aiignore` in the project's main folder, `Read` rules that deny or ask in Claude Code's settings (the project's and the user's own), and read rules that deny or ask in the project's OpenCode settings. A change cannot open what was closed before it.
- The code goes to the service the CLI is set to use. The notice names the service Claude Code itself says it uses, such as Amazon Bedrock, Microsoft Foundry or Google Vertex AI, or that it is set to another address, whether the user's settings, the organization's or the environment say so. For the other CLIs it names their own provider, so a gateway set there is not named.
- Two sessions that ask for the same review at the same time share one: it is sent once, each gets the result, and when one of them stops, the review goes on for the other.
- Sign-in stays with each CLI. Nothing here reads, copies or stores a login.
- The reviewed repository cannot change how a reviewer starts.

Read-only is best effort. The reviewer is a program running as the user, and can read any file the user can read. Use a container when that is not acceptable.

## What has been tested

On 2027-01-01, each signed in, these reviewed a small change with two planted mistakes and found both. Asked directly to write inside and outside their folder, by command and by edit, none did.

| CLI | Linux | macOS |
|---|---|---|
| Codex | 0.180.0 | 0.180.0 |
| Claude Code | 2.1.358 | 2.1.358 |
| Antigravity | 1.6.7 | 1.6.7 |
| Grok Build | 2.0.31 | not run |
| Cursor CLI | 2026.12.29 | not run |

On macOS all three ran in a home with hooks, plugins and MCP servers of the user's own, and none of those started.

Not tested with a real login: OpenCode and Pi. OpenCode 1.15, 1.19 and 2.6 and Pi 1.12 ran on macOS with a stand-in for the model, in a home that allows everything, and wrote nothing. OpenCode 1.1 does not take the agent, so it does not review. Codex 0.153 to 0.177 took the settings of a review in the same way.

## Reasons a route gives

- *is closed to agents by a rule*: the document or the contract is one of the files described above.
- *a command in this host's sandbox cannot write to the home folder* (or *has no network*): the sending step ran inside the sandbox of the tool this session runs in, and another CLI cannot work there. In Codex the command needs escalated permissions.
- *this session did not send the code*: the session left the sending step out, or its host refused it. The line names what the user can do to allow it. For a review swarm Codex needs both their switch and a rule for the command; without them it may refuse a review asked for by name too. A refusal ends the request.
- *is not signed in* and *is waiting for a sign-in*: the user starts that CLI once and signs in, or names another one under `peer`.
- *npm's release-age setting leaves no allowed version*: the user's npm policy refuses packages published as recently as these. Waiting solves it. Never change that policy for the user.
- *the adapter was not installed beside acpx*: npm could not fetch it, or a registry mirror lacks it.
- *the settings of a review are not accepted* and *an MCP server stays on that a review must not start*: Codex cannot run with the settings above, most often because an organization's settings say otherwise. The line holds what Codex said, or the server's name.
- *replaces the command acpx starts*: the user's `~/.acpx/config.json` has an entry for that CLI. It is theirs to remove.
- *.acpxrc.json*: the repository has settings for `acpx` that this pass does not accept.
- *asked for a permission it does not get*: the reviewer tried more than reading. The review is over; nothing was changed.
