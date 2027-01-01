#!/usr/bin/env bash
# acpx-transport.sh: how a peer CLI is started through acpx, and how its stream is read.
#
# Source this file; it defines constants and functions and runs nothing. acpx speaks the Agent
# Client Protocol (ACP) to every CLI and prints the JSON-RPC stream, so one parser covers them all.
# This is the only transport in the repository (tests/gates/test_cross_model.py fails on a second
# one), and acpx_bin gives each CLI the name host_bin gives it in the ship runner's hosts.sh.
# Parts are third-party code under the MIT license: see ../assets/NOTICE.txt.
#
# A peer is one of: codex claude agy grok cursor-agent opencode pi.

# 0.18.0 is the security floor: releases before it approved ambiguous permission requests under
# --approve-reads. The ceiling is the newest release the contract test passed on (tests/peer/).
ACPX_MIN_VERSION="0.18.0"
ACPX_MAX_VERSION="0.28.0"
# The name of the permission profile Codex gets and of the agent OpenCode gets.
ACPX_PROFILE="agent-blueprint-review"
# Why the last check failed, for the caller.
ACPX_REASON=""
# true for the one retry that asks npm for fresh metadata.
ACPX_NPM_REFRESH=false
# Exit codes of the launcher below, outside the range acpx and npm use.
ACPX_EXIT_NO_ACPX=86
ACPX_EXIT_NO_ADAPTER=87

acpx_package_spec() { printf 'acpx@>=%s <=%s' "$ACPX_MIN_VERSION" "$ACPX_MAX_VERSION"; }

# The adapter package a peer needs, with the range tested here; empty when the CLI speaks ACP itself.
# acpx does not compare the version of an installed adapter, so the range is this file's business.
acpx_adapter_package() {
    case "$1" in
        codex)  echo "@agentclientprotocol/codex-acp" ;;
        claude) echo "@agentclientprotocol/claude-agent-acp" ;;
        pi)     echo "pi-acp" ;;
    esac
}
acpx_adapter_range() {
    case "$1" in
        codex)  echo "^2.16.0" ;;
        claude) echo "^0.100.0" ;;
        pi)     echo "^0.0.36" ;;
    esac
}

# The executable of a peer, as host_bin in the ship runner's hosts.sh names it.
acpx_bin() {
    case "$1" in
        codex|claude|agy|grok|cursor-agent|opencode|pi) echo "$1" ;;
        *) return 1 ;;
    esac
}

# The acpx agent name for a peer that acpx starts by name; the others go through --agent and a wrapper.
acpx_agent() {
    case "$1" in
        codex|claude) echo "$1" ;;
    esac
}

# shellcheck disable=SC2034  # peer-worker.sh reads it
acpx_refuse() { ACPX_REASON="$1"; return 1; }

# acpx reads settings from the user's own file and from its working folder, and both can change how
# an agent starts. The peer's working folder is private, so a file in the repository has no effect;
# one that tries is still a reason to stop. In the user's own file only an entry for the agent this
# peer starts by name matters; acpx compares names trimmed and in lower case.
acpx_config_guard() {   # PEER REPOSITORY
    local file agent
    file="$2/.acpxrc.json"
    if [ -n "$2" ] && { [ -e "$file" ] || [ -L "$file" ]; }; then
        jq -e 'type == "object" and ((has("agents") or has("auth") or has("mcpServers")) | not)' "$file" >/dev/null 2>&1 \
            || { acpx_refuse "the repository's .acpxrc.json sets agents, auth or MCP servers, or cannot be read; remove it to use a peer here"; return 1; }
    fi
    file="${HOME:-}/.acpx/config.json"
    [ -e "$file" ] || return 0
    jq -e 'type == "object"' "$file" >/dev/null 2>&1 || { acpx_refuse "$file cannot be read as JSON"; return 1; }
    agent=$(acpx_agent "$1")
    [ -n "$agent" ] || return 0
    jq -e --arg a "$agent" '(.agents // {}) | keys | map(gsub("^\\s+|\\s+$"; "") | ascii_downcase) | index($a) == null' "$file" >/dev/null 2>&1 \
        || { acpx_refuse "$file replaces the command acpx starts for $agent"; return 1; }
}

# Everything a route needs, checked before anything is fetched or sent. Sets ACPX_REASON.
acpx_preflight() {   # PEER REPOSITORY
    local version major minor bin
    bin=$(acpx_bin "$1") || { acpx_refuse "unknown peer: $1"; return 1; }
    case "$(uname -s 2>/dev/null)" in
        MINGW*|MSYS*|CYGWIN*) acpx_refuse "native Windows is not supported; use WSL"; return 1 ;;
    esac
    command -v "$bin" >/dev/null 2>&1 || { acpx_refuse "$bin is not installed"; return 1; }
    command -v node >/dev/null 2>&1 || { acpx_refuse "Node is not installed; acpx needs Node 22.13 or newer"; return 1; }
    version=$(node -p 'process.versions.node' 2>/dev/null)
    major=${version%%.*}; minor=${version#*.}; minor=${minor%%.*}
    case "$major$minor" in
        ''|*[!0-9]*) acpx_refuse "cannot read the Node version; acpx needs Node 22.13 or newer"; return 1 ;;
    esac
    if [ "$major" -lt 22 ] || { [ "$major" -eq 22 ] && [ "$minor" -lt 13 ]; }; then
        acpx_refuse "Node $version is too old; acpx needs Node 22.13 or newer"; return 1
    fi
    command -v npx >/dev/null 2>&1 || { acpx_refuse "npx is not installed; acpx runs through npx"; return 1; }
    command -v jq >/dev/null 2>&1 || { acpx_refuse "jq is not installed"; return 1; }
    acpx_config_guard "$1" "$2"
}

# ── the environment the peer gets ────────────────────────────

# What Claude Code says of its sign-in and of the service it sends to (measured on 2.1.358). It knows the
# user's settings, the organization's and the environment; a project's are left out of the answer.
acpx_claude_status() {   # --json|--text
    acpx_bounded 10 claude --safe-mode --setting-sources user auth status "$1"
}

# The service Claude Code sends to when it is not Anthropic's own, in its own words, or nothing.
acpx_claude_service() {
    acpx_claude_status --text | awk -F ': ' '/^API provider: / { print $2; exit }
        /^Anthropic base URL: / { print "the address in ANTHROPIC_BASE_URL"; exit }'
}

# Names the peer must not inherit, one per line: other tools' keys and tokens, and the markers of
# the host this runs in. npx still sees them, since a private registry needs its token. Kept: the
# peer's own sign-in, and the names the user lists (ACPX_KEEP_ENV, separated by spaces).
acpx_strip_env() {   # PEER MODEL
    local name keep=" ${ACPX_KEEP_ENV:-} " provider
    case "$1" in
        codex)  keep="$keep OPENAI_API_KEY CODEX_API_KEY CODEX_ACCESS_TOKEN " ;;
        claude)
            keep="$keep ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN "
            case "$(acpx_claude_service)" in
                *Bedrock*|*AWS*)
                    keep="$keep AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_BEARER_TOKEN_BEDROCK "
                    keep="$keep AWS_SHARED_CREDENTIALS_FILE AWS_WEB_IDENTITY_TOKEN_FILE AWS_CONTAINER_AUTHORIZATION_TOKEN "
                    keep="$keep AWS_CONTAINER_CREDENTIALS_RELATIVE_URI AWS_CONTAINER_CREDENTIALS_FULL_URI ANTHROPIC_AWS_API_KEY "
                    keep="$keep CLAUDE_CODE_SKIP_BEDROCK_AUTH CLAUDE_CODE_SKIP_MANTLE_AUTH CLAUDE_CODE_SKIP_ANTHROPIC_AWS_AUTH " ;;
                *Google*)
                    keep="$keep GOOGLE_APPLICATION_CREDENTIALS CLAUDE_CODE_SKIP_VERTEX_AUTH CLAUDE_CODE_SKIP_ANTHROPIC_GOOGLE_CLOUD_AUTH " ;;
                *Foundry*)
                    keep="$keep ANTHROPIC_FOUNDRY_API_KEY ANTHROPIC_FOUNDRY_AUTH_TOKEN AZURE_CLIENT_SECRET "
                    keep="$keep AZURE_FEDERATED_TOKEN_FILE AZURE_TOKEN_CREDENTIALS CLAUDE_CODE_SKIP_FOUNDRY_AUTH " ;;
            esac ;;
        grok)         keep="$keep XAI_API_KEY GROK_API_KEY " ;;
        cursor-agent) keep="$keep CURSOR_API_KEY " ;;
        opencode|pi)
            provider=$(printf '%s' "${2%%/*}" | tr 'a-z-' 'A-Z_')
            [ -n "$provider" ] && keep="$keep ${provider}_API_KEY " ;;
    esac
    (
        shopt -s nocasematch
        compgen -e | while IFS= read -r name; do
            case "$keep" in *" $name "*) continue ;; esac
            case "$name" in
                CLAUDECODE|CLAUDE_CODE_ENTRYPOINT|CLAUDE_CODE_SESSION_ID|CLAUDE_CODE_SSE_PORT) echo "$name"; continue ;;
                CODEX_SANDBOX|CODEX_SANDBOX_NETWORK_DISABLED|CODEX_SESSION_ID|CODEX_THREAD_ID|CODEX_CI) echo "$name"; continue ;;
                *KEY*|*TOKEN*|*SECRET*|*PASSW*|*CREDENTIAL*|*AUTH*) echo "$name"; continue ;;
                *_PROXY) continue ;;
            esac
            # An ambient Google project would be billed in place of the Antigravity subscription.
            case "$1:$name" in
                agy:GOOGLE_CLOUD_PROJECT|agy:GOOGLE_CLOUD_LOCATION|agy:GOOGLE_GENAI_USE_VERTEXAI|agy:AGY_LLM_GATEWAY_URL) echo "$name"; continue ;;
            esac
            case "${!name}" in *://*:*@*) echo "$name" ;; esac
        done
    )
}

# ── private files of one run ─────────────────────────────────

# A wrapper that runs the installed CLI with fixed arguments around the ones it is called with: @
# stands for those, which come last without one. Its path has no spaces, so acpx, which splits an
# --agent value on them, always starts exactly this file.
acpx_wrapper() {   # FILE EXECUTABLE [ARG...]
    local file="$1" real arg line given=""
    real=$(command -v "$2") || return 1
    shift 2
    line="exec $(printf '%q' "$real")"
    # shellcheck disable=SC2016  # "$@" belongs to the wrapper
    for arg in "$@"; do
        if [ "$arg" = @ ]; then given=yes; line="$line"' "$@"'; else line="$line $(printf '%q' "$arg")"; fi
    done
    # shellcheck disable=SC2016
    [ -n "$given" ] || line="$line"' "$@"'
    printf '#!/bin/bash\n%s\n' "$line" > "$file" && chmod 700 "$file"
}

# Whether Claude Code can run in its restricted mode, which keeps its file tools inside the working
# folder and ignores the user's settings files. A user whose way to sign in or to reach the service
# is written there needs them (an env block, apiKeyHelper, awsAuthRefresh, awsCredentialExport and
# their like), and older releases have no such mode.
acpx_claude_restricted() {
    local file="${CLAUDE_CONFIG_DIR:-${HOME:-}/.claude}/settings.json"
    [ ! -e "$file" ] || jq -e '(.env // {}) == {} and ([to_entries[] | select(.key | test("(Helper|Refresh|Export)$")) | .value // "" | select(. != "")] == [])' \
        "$file" >/dev/null 2>&1 || return 1
    [[ $(acpx_bounded 10 claude --help) == *--restricted* ]]
}

# Antigravity's settings folder for one run: reads allowed, writes and commands denied, and none of
# the user's own settings, skills or servers. Sign-in stays with agy: on macOS it comes from the
# keychain; elsewhere agy reads the user's own files through two links. Nothing is copied.
acpx_agy_home() {   # DIR
    local source="${GEMINI_HOME:-${HOME:-}/.gemini}/antigravity-cli" target="$1/antigravity-cli" file
    (umask 077; mkdir -p "$target") || return 1
    printf '{"permissions":{"allow":["read_file(*)"],"deny":["write_file(*)","command(*)"]}}\n' > "$target/settings.json" || return 1
    for file in antigravity-oauth-token-unified antigravity-oauth-token-unified-session; do
        [ ! -f "$source/$file" ] || ln -sf "$source/$file" "$target/$file" || return 1
    done
}

# Runs COMMAND and ends it after SECONDS with all it started: a CLI from npm is a program behind a
# starter, and one left running would hold the caller's pipe open. Not every Mac has timeout.
acpx_bounded() {   # SECONDS COMMAND...
    local left=$(($1 * 5)) pid
    shift
    set -m
    "$@" < /dev/null 2>/dev/null &
    pid=$!
    set +m
    while kill -0 "$pid" 2>/dev/null; do
        [ "$left" -gt 0 ] || { kill -KILL -- "-$pid" 2>/dev/null; break; }
        left=$((left - 1)); sleep 0.2
    done
    wait "$pid" 2>/dev/null
}

# Codex's settings for one run. It starts the MCP servers, hooks, plugins and connected apps of the
# user's own settings in every session, and those run outside its sandbox. The adapter opens a second
# session for a title and replaces single settings there, so a setting holds for both only as a file of
# the folder Codex works in, which it merges. That folder is private, and nothing in it is the
# repository's own settings. What such a file may not set stands in the launcher.
#
# The profile reads everything and closes start/. A rule of the user's that allows a command for good
# takes it out of the sandbox, except where a profile closes something to reading.
acpx_codex_settings() {   # DIR SERVERS: writes them, with each of SERVERS switched off by name
    jq -nr --arg start "$1/start" --arg profile "$ACPX_PROFILE" --argjson servers "$2" '
        def toml: if type == "object" then "{" + (to_entries | map("\(.key | tojson) = \(.value | toml)") | join(", ")) + "}" else tojson end;
        {features: {plugins: false, hooks: false, apps: false}, web_search: "disabled",
         approval_policy: "on-request", approvals_reviewer: "user", default_permissions: $profile,
         permissions: {($profile): {extends: ":read-only", filesystem: {($start): "deny"}}},
         mcp_servers: ($servers | map_values({enabled: false}))}
        | to_entries[] | "\(.key) = \(.value | toml)"' > "$1/work/.codex/config.toml"
}

acpx_codex_servers() {   # DIR: the MCP servers Codex has with those settings, and whether each is on
    # shellcheck disable=SC2016  # the inner shell reads its own arguments
    (cd "$1/work" && acpx_bounded 15 sh -c 'exec "$0" mcp list --json 2> "$1"' "$1/start/codex" "$1/start/codex.txt") \
        | jq -ce 'map({(.name): .enabled}) | add // {}' 2>/dev/null && return 0
    jq -Rrs '"the settings of a review are not accepted (codex mcp list --json): " + (gsub("\\s+"; " ") | .[0:200])' "$1/start/codex.txt" > "$1/reason"
    return 1
}

acpx_codex_launcher() {   # DIR
    local servers
    mkdir -p "$1/work/.codex" || return 1
    acpx_wrapper "$1/start/codex" codex -c 'notify=[]' -c 'project_root_markers=[]' \
        -c "projects={$(jq -n --arg work "$1/work" '$work')={trust_level=\"trusted\"}}" || return 1
    # Codex names its servers under the settings they are then switched off in, so none a plugin brings
    # is among them, and answers once more: the finished settings are valid, and no server is left on.
    acpx_codex_settings "$1" '{}' && servers=$(acpx_codex_servers "$1") || return 1
    acpx_codex_settings "$1" "$servers" && servers=$(acpx_codex_servers "$1") || return 1
    servers=$(jq -r 'map_values(select(. != false)) | keys | join(", ")' <<< "$servers")
    [ -z "$servers" ] || { printf 'an MCP server stays on that a review must not start: %s' "$servers" > "$1/reason"; return 1; }
}

# What npx runs: check that the adapter was installed beside acpx, then start acpx. Without the
# adapter acpx would look for one elsewhere, so the run ends here instead.
acpx_launcher() {   # FILE
    cat > "$1" <<LAUNCHER
#!/bin/sh
adapter=\$1; shift
acpx=\$(command -v acpx) || exit $ACPX_EXIT_NO_ACPX
if [ -n "\$adapter" ] && [ ! -f "\$(dirname "\$(dirname "\$acpx")")/\$adapter/package.json" ]; then
  exit $ACPX_EXIT_NO_ADAPTER
fi
exec env "\$@"
LAUNCHER
}

# ── the command line ─────────────────────────────────────────

# npm's cache: the usual one, or an owner-only one under TMPDIR when a sandboxed host cannot write
# the usual one (npm then fails on its first write).
acpx_npm_cache() {
    local cache="${npm_config_cache:-${NPM_CONFIG_CACHE:-${HOME:-}/.npm}}"
    if [ -d "$cache" ] && [ -w "$cache" ]; then return 0; fi
    if [ ! -e "$cache" ] && [ -w "$(dirname "$cache")" ]; then return 0; fi
    printf '%s' "${TMPDIR:-/tmp}" | sed 's#/*$##' | tr -d '\n'
    printf '/agent-blueprint-npm-%s' "$(id -u)"
}

# The option that sets a peer's reasoning effort; empty when its adapter has none.
acpx_effort_option() {
    case "$1" in
        codex)    echo "reasoning_effort" ;;
        claude)   echo "effort" ;;
        agy)      echo "thought_level" ;;
        opencode) echo "effort" ;;
    esac
}

# The full command, NUL-separated, so an argument with spaces stays one. DIR holds start/, where npx
# runs, and work/, the folder the peer works in. Both have a package.json of their own, so npm never
# looks for packages or settings in a folder above them.
# With "-" for the prompt file the command opens a session and sends nothing. On failure DIR/reason
# may say why.
acpx_command() {   # PEER DIR MODEL EFFORT TIMEOUT PROMPT_FILE|-
    local peer="$1" dir="$2" model="$3" effort="$4" timeout="$5" prompt="$6"
    local start="$2/start" adapter cache name option
    adapter=$(acpx_adapter_package "$peer")
    acpx_launcher "$start/launch.sh" || return 1
    printf '{"mcpServers":[]}\n' > "$start/mcp.json" || return 1

    printf '%s\0' env
    if [ "$ACPX_NPM_REFRESH" = true ]; then
        printf '%s\0' npm_config_prefer_offline=false npm_config_prefer_online=true npm_config_fetch_retries=0
    else
        printf '%s\0' npm_config_prefer_offline=true npm_config_fetch_retries=0
    fi
    cache=$(acpx_npm_cache)
    if [ -n "$cache" ]; then
        (umask 077; mkdir -p "$cache") && [ -O "$cache" ] && [ ! -L "$cache" ] || return 1
        printf '%s\0' "npm_config_cache=$cache"
    fi
    # An explicit --package keeps npx from using a global acpx that npm's age policy would refuse.
    printf '%s\0' npx -y --package "$(acpx_package_spec)"
    [ -z "$adapter" ] || printf '%s\0' --package "$adapter@$(acpx_adapter_range "$peer")"
    printf '%s\0' -- sh "$start/launch.sh" "$adapter"

    # From here on: arguments of env, for acpx and the peer. -u comes before any assignment.
    printf '%s\0' -u npm_config_package
    acpx_strip_env "$peer" "$model" | while IFS= read -r name; do printf '%s\0' -u "$name"; done
    printf '%s\0' AGENT_BLUEPRINT_PEER_RUN=1
    case "$peer" in
        codex)
            acpx_codex_launcher "$dir" || return 1
            printf '%s\0' "CODEX_PATH=$start/codex" ;;
        claude)
            # Claude Code opens a session without a login and refuses the prompt only then, so it is asked first.
            if acpx_claude_status --json | jq -e '.loggedIn == false' >/dev/null 2>&1; then acpx_sign_in claude > "$dir/reason"; return 1; fi
            # The adapter loads project settings unless Claude itself runs in safe mode. The last
            # --tools counts, and with nothing but these three a command or an edit the user has
            # allowed for good is not there to run.
            # The settings file is for the adapter: it would otherwise ask Claude Code to make bypassing
            # permissions possible, which the restricted mode refuses to start with.
            mkdir -p "$dir/work/.claude" && printf '{"permissions":{"disableBypassPermissionsMode":"disable"}}\n' > "$dir/work/.claude/settings.json" || return 1
            # acpx leaves the user's settings out unless told; safe mode still keeps their hooks, plugins
            # and MCP servers off.
            if acpx_claude_restricted; then option=--restricted; else option=""; printf '%s\0' ACPX_CLAUDE_INCLUDE_USER_SETTINGS=1; fi
            acpx_wrapper "$start/claude" claude --safe-mode ${option:+"$option"} @ --tools Read,Grep,Glob || return 1
            printf '%s\0' "CLAUDE_CODE_EXECUTABLE=$start/claude" ;;
        grok)
            # Grok Build also loads the hooks and MCP servers of Claude Code and Cursor.
            printf '%s\0' GROK_CLAUDE_{HOOKS,MCPS}_ENABLED=0 GROK_CURSOR_{HOOKS,MCPS}_ENABLED=0 ;;
        opencode)
            # Its plan mode runs commands, and MCP tools, without asking. An agent of its own has only these
            # tools, in the spelling version 1 and 2 both read, and a rule in it goes before the user's.
            option='{"*":"deny","read":"allow","glob":"allow","grep":"allow","list":"allow"}'
            printf '%s\0' OPENCODE_DISABLE_PROJECT_CONFIG=1 \
                "OPENCODE_CONFIG_CONTENT={\"permission\":$option,\"agent\":{\"$ACPX_PROFILE\":{\"mode\":\"primary\",\"permission\":$option}}}" ;;
        pi)
            # Pi asks for no permission, so its launcher leaves it with read tools only. Releases that
            # know MCP servers keep those beside the tools named, unless they are switched off.
            option=""
            if [[ $(acpx_bounded 10 pi --help) == *--no-mcp* ]]; then option=--no-mcp; fi
            acpx_wrapper "$start/pi" pi --no-approve ${option:+"$option"} --tools read,grep,find,ls || return 1
            printf '%s\0' "PI_ACP_PI_COMMAND=$start/pi" ;;
    esac
    printf '%s\0' acpx --cwd "$dir/work" --format json --mcp-config "$start/mcp.json" --timeout "$timeout" \
        --approve-reads --non-interactive-permissions deny
    [ -z "$model" ] || printf '%s\0' --model "$model"
    case "$peer" in
        codex|claude) printf '%s\0' "$(acpx_agent "$peer")" ;;
        grok)
            # A rule that denies goes before the user's own rules and before a saved always-approve, with
            # which it would ask nobody. A leader is a process that runs with other rules.
            acpx_wrapper "$start/grok" grok --deny Bash --deny Edit --deny WebFetch --deny WebSearch --deny Agent --deny 'MCPTool(*)' \
                agent --no-leader stdio || return 1
            printf '%s\0' --agent "$start/grok" ;;
        agy)
            acpx_agy_home "$start/gemini" && acpx_wrapper "$start/agy" agy acp --gemini-dir "$start/gemini" || return 1
            printf '%s\0' --agent "$start/agy" ;;
        cursor-agent)
            # Cursor refuses a folder nobody has trusted; this one is private, and its only settings are
            # these. What they deny goes before what the user's own allow.
            mkdir -p "$dir/work/.cursor" && printf '{"permissions":{"allow":["Read(**)"],"deny":["Shell(*)","Write(**)","WebFetch(*)","Mcp(*:*)"]}}\n' \
                > "$dir/work/.cursor/cli.json" || return 1
            acpx_wrapper "$start/cursor-agent" cursor-agent --trust acp || return 1
            printf '%s\0' --agent "$start/cursor-agent" ;;
        opencode)
            acpx_wrapper "$start/opencode" opencode acp || return 1
            printf '%s\0' --agent "$start/opencode" ;;
        pi)
            # acpx starts a second npx for Pi even with the adapter beside it, so name the adapter.
            printf '#!/bin/sh\nexec pi-acp "$@"\n' > "$start/pi-acp" && chmod 700 "$start/pi-acp" || return 1
            printf '%s\0' --agent "$start/pi-acp" ;;
    esac
    if [ "$prompt" = - ]; then
        printf '%s\0' sessions new
        return 0
    fi
    printf '%s\0' exec
    case "$peer" in
        codex)        printf '%s\0' --config-option "mode=permission-profile:$ACPX_PROFILE" ;;
        claude|agy)   printf '%s\0' --config-option mode=default ;;
        cursor-agent) printf '%s\0' --config-option mode=ask ;;
        opencode)     printf '%s\0' --config-option "mode=$ACPX_PROFILE" ;;
    esac
    option=$(acpx_effort_option "$peer")
    [ -z "$effort" ] || [ -z "$option" ] || printf '%s\0' --config-option "$option=$effort"
    printf '%s\0' --file "$prompt"
}

# ── reading the stream ───────────────────────────────────────

# The id of the last request for METHOD, as JSON.
acpx_request_id() {   # STREAM METHOD
    jq -R --arg m "$2" 'fromjson? | select(.method == $m) | .id' "$1" 2>/dev/null | tail -1
}

# The run's outcome is the answer to its own session/prompt request, matched by id: a model choice
# adds a request before it, and acpx can add an error line without an id after it.
acpx_outcome() {   # STREAM -> end_turn | another stop reason | error | incomplete | not-sent
    local id outcome
    id=$(acpx_request_id "$1" session/prompt)
    [ -n "$id" ] || { printf 'not-sent'; return 0; }
    outcome=$(jq -rR --argjson id "$id" 'fromjson? | select(.method == null and .id == $id)
        | if .error then "error" else (.result.stopReason // "error") end' "$1" 2>/dev/null | tail -1)
    printf '%s' "${outcome:-incomplete}"
}

# A CLI that waits for a sign-in nobody will finish holds session/new open. Nothing has been sent then.
acpx_session_state() {   # STREAM -> starting | pending | open
    local id
    jq -eR 'fromjson? | select(.result.protocolVersion? != null)' "$1" >/dev/null 2>&1 || { printf 'starting'; return 0; }
    id=$(acpx_request_id "$1" session/new)
    if [ -n "$id" ] && jq -eR --argjson id "$id" 'fromjson? | select(.method == null and .id == $id)' "$1" >/dev/null 2>&1; then
        printf 'open'
    else
        printf 'pending'
    fi
}

acpx_text() {   # STREAM: the peer's reply
    jq -jR 'fromjson? | select(.method == "session/update" and .params.update.sessionUpdate == "agent_message_chunk")
        | .params.update.content.text // empty' "$1" 2>/dev/null
}

acpx_version() {   # STREAM: the acpx release that ran
    jq -rR 'fromjson? | select(.method == "initialize") | .params.clientInfo.version // empty' "$1" 2>/dev/null | head -1
}

# The models the adapter says it used: in the prompt result's _meta, or, for agy, the session's
# current model option. This is the adapter's word, not proof.
acpx_served_models() {   # STREAM PEER -> "MODEL TOKENS" lines
    local meta
    meta=$(jq -rR 'fromjson? | select(.result.stopReason?) | .result._meta // {}
        | ((.quota.model_usage // [])[] | "\(.model) \(.token_count.totalTokens // 0)"), (.modelId // empty | "\(.) 0")' "$1" 2>/dev/null)
    if [ -n "$meta" ]; then printf '%s\n' "$meta"; return 0; fi
    [ "$2" = agy ] || return 0
    jq -Rrn '[inputs | fromjson?] as $events
        | ($events | map(select(.result.stopReason?)) | last) as $end
        | ([$events[] | ((.result.configOptions? // []), (.params.update.configOptions? // []))[]
            | select(.id? == "model" and (.currentValue? | type) == "string" and (.currentValue | length) > 0) | .currentValue] | last) as $model
        | if $end == null or $model == null then empty else "\($model) \($end.result.usage.totalTokens? // 0)" end' "$1" 2>/dev/null
}

# Short evidence of a failure. The stream repeats the prompt, so only error messages and the stop
# reason are read from it.
acpx_failure_evidence() {   # STREAM
    jq -nrR '[inputs | fromjson? | (.error | select(. != null) | .message + (if (.data.details? // null | type) == "string" then ": " + .data.details else "" end)),
            (.result.stopReason? // empty | select(. != "end_turn") | "stop reason " + .)]
        | unique | join("; ") | gsub("\\s+"; " ") | .[0:300]' "$1" 2>/dev/null
}

acpx_sign_in() { printf '%s is not signed in; start it once yourself and sign in' "$(acpx_bin "$1")"; }   # PEER

acpx_signed_out() {   # STREAM: whether the CLI asked for a sign-in, by the protocol's own code for it
    jq -eR 'fromjson? | .error | select(.code? == -32000 and (.message | test("^Authentication required")))' "$1" >/dev/null 2>&1
}

acpx_advertised_models() {   # STREAM: the model ids the adapter accepts
    jq -nrR '[inputs | fromjson? | .result] as $r
        | [$r[] | .configOptions[]? | select(.id == "model") | .options[]? | .value? // empty] as $accepted
        | (if ($accepted | length) > 0 then $accepted else [$r[] | .models.availableModels[]?.modelId] end)
        | map(sub("\\[.*$"; "")) | unique | join(", ") | .[0:300]' "$1" 2>/dev/null
}

acpx_refused_option() {   # STREAM: "name=value" of a session option the adapter refused
    jq -nrR '[inputs | fromjson?] as $m
        | first($m[] | select(.method == "session/set_config_option") as $req
            | select(any($m[]; .method == null and .id == $req.id and .error != null))
            | "\($req.params.configId)=\($req.params.value)") // empty' "$1" 2>/dev/null
}

# ── npm's own failures ───────────────────────────────────────

acpx_npm_failure_reason() {   # LOG
    if grep -qE 'No matching version found for .* with a date before ' "$1" 2>/dev/null; then
        printf "npm's release-age setting leaves no allowed version of acpx, its adapter or a dependency; wait for the cooldown or change that setting yourself"
    else
        grep -m1 '^npm error' "$1" 2>/dev/null
    fi
}

# npm answers the same for stale metadata and for a version that does not exist, so it is asked once
# more with fresh metadata. The user's release-age setting applies to both tries.
acpx_npm_retryable() {   # STDERR STREAM
    [ "$ACPX_NPM_REFRESH" = false ] && grep -qE 'ETARGET|notarget|No matching version found' "$1" "$2" 2>/dev/null
}
