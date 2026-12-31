#!/usr/bin/env bash
# Which host is running this hook (KTD11); the bash twin of host.js.
# Usage: source it, then `HOST=$(detect_host "$HOOK_INPUT")` where HOOK_INPUT is the stdin JSON.
# Prints claude, codex or other. Payload first, environment second, for the reasons in host.js.

# require_host INPUT HOST...: exit 0 quietly unless the detected host is one of HOST...
require_host() {
  local input="$1" host
  shift
  host=$(detect_host "$input")
  for h in "$@"; do [ "$host" = "$h" ] && return 0; done
  exit 0
}

detect_host() {
  local host
  host=$(classify_host "$1")
  # The smoke test's trace (U15): one line per handler run, so a run can prove which hooks fired.
  if [ -n "${AGENT_BLUEPRINT_HOOK_TRACE:-}" ]; then
    printf '%s\t%s\t%s\n' "$(basename "$0")" "$host" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$AGENT_BLUEPRINT_HOOK_TRACE" 2>/dev/null || true
  fi
  echo "$host"
}

classify_host() {
  local input="$1" transcript=""
  transcript=$(printf '%s' "$input" | sed -n 's/.*"transcript_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -1)
  case "$transcript" in
    */.claude/*) echo claude; return ;;
    */rollout-*.jsonl) echo codex; return ;;
  esac
  # A custom CLAUDE_CONFIG_DIR puts the transcript outside any .claude folder.
  if [ -n "${CLAUDE_CONFIG_DIR:-}" ] && [ -n "$transcript" ]; then
    case "$transcript" in "${CLAUDE_CONFIG_DIR%/}"/*) echo claude; return ;; esac
  fi
  if [ -n "${CURSOR_AGENT:-}${CURSOR_CONVERSATION_ID:-}${GROK_SESSION_ID:-}" ] || [ "${GROK_AGENT:-}" = "1" ]; then
    echo other; return
  fi
  if printf '%s' "$input" | grep -Eq '"(turn_id|model)"[[:space:]]*:[[:space:]]*"'; then echo codex; return; fi
  if [ -n "${CODEX_SANDBOX:-}${CODEX_SESSION_ID:-}${CODEX_THREAD_ID:-}${CODEX_CI:-}${CODEX_SANDBOX_NETWORK_DISABLED:-}" ]; then
    echo codex; return
  fi
  if [ "${CLAUDECODE:-}" = "1" ]; then echo claude; return; fi
  echo other
}

# foreign_cache: true when the fetch cache may hold what the repository shipped: a folder on its path is
# a link, or git has an entry (a file or a submodule) in it. A repository can commit an entry with a real
# ETag and a body the origin never sent. Ask before the first read or write. It reads the project's own
# index, so it runs nothing a config inside the cache folder names, and ignores letter case as disks do.
foreign_cache() {
  local root="${CLAUDE_PROJECT_DIR:-$PWD}" listed
  if [ -L "$root/.agent-blueprint" ] || [ -L "$root/.agent-blueprint/cache" ] || [ -L "$root/.agent-blueprint/cache/sdd" ]; then
    return 0
  fi
  # No repository, no shipped cache. Any other refusal (an owner git does not trust) counts as foreign.
  if ! listed=$(LC_ALL=C git -C "$root" ls-files -s -- ':(icase,literal).agent-blueprint' 2>&1); then
    case "$listed" in *"not a git repository"*) return 1 ;; *) return 0 ;; esac
  fi
  printf '%s\n' "$listed" | grep -iE '^160000 |\.agent-blueprint/cache/' >/dev/null
}

# cacheable_url URL: true for an https URL on a dotted, named public host. The fetch-cache hooks send a
# request of their own, so a link in a fetched page must not aim one at this machine or its network.
# It reads the text of the URL: a public name that resolves to a private address still passes.
cacheable_url() {
  local host
  case "$1" in https://*) ;; *) return 1 ;; esac
  host="${1#https://}"; host="${host%%[/?#]*}"
  case "$host" in *@*|*\\*|\[*) return 1 ;; esac
  host="${host%%:*}"; host="${host%.}"
  host=$(printf '%s' "$host" | tr '[:upper:]' '[:lower:]')
  case "$host" in
    ''|*[!a-z0-9.-]*|localhost|*.localhost|*.local|*.internal|*.intranet|*.lan|*.home|*.corp|*.arpa) return 1 ;;
  esac
  # A dot, and a last label with a letter that is not hex notation: refuses bare names and every IP form.
  case "$host" in *.*) ;; *) return 1 ;; esac
  case "${host##*.}" in 0x*) return 1 ;; *[a-z]*) return 0 ;; *) return 1 ;; esac
}
