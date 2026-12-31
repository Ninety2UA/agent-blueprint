#!/usr/bin/env bash
# ship-loop.sh — Stop hook that keeps an interactive ship-pipeline run going (KTD11).
#
# The ab-ship-pipeline skill writes .agent-blueprint/run/state.json. While its
# status is "running", an interactive session that tries to stop is sent back
# to the run. The hook stands down when:
#   - there is no state file, or it is not valid JSON;
#   - status is anything but "running" (done, blocked, needs-human);
#   - the run's driver is "runner", or AGENT_BLUEPRINT_RUNNER is set, since the
#     ship runner starts one headless session per iteration and a blocked stop
#     would stall every one of them;
#   - the state belongs to another session (session_id differs);
#   - it has already sent this session back 20 times, the pipeline's own ceiling.
# It never deletes or edits the run's files; the runner owns cleanup.
#
# Runs on Claude Code and Codex, whose Stop hooks both take {"decision": "block", "reason": ...}.

set -uo pipefail

STATE_FILE=".agent-blueprint/run/state.json"
GUARD_FILE=".agent-blueprint/run/stop-guard.json"
CEILING=20

HOOK_INPUT=$(cat 2>/dev/null || echo "")

# shellcheck source=hooks/handlers/host.sh disable=SC1091
. "$(dirname "${BASH_SOURCE[0]}")/host.sh"
require_host "$HOOK_INPUT" claude codex

[ -n "${AGENT_BLUEPRINT_RUNNER:-}" ] && exit 0
[ -f "$STATE_FILE" ] || exit 0
command -v python3 >/dev/null 2>&1 || exit 0

# One Python pass reads the state and the guard and prints the decision fields.
DECISION=$(python3 "$(dirname "${BASH_SOURCE[0]}")/ship-loop.py" "$STATE_FILE" "$GUARD_FILE" "$CEILING" "$HOOK_INPUT")

[ "$DECISION" = "allow" ] && exit 0
[ -z "$DECISION" ] && exit 0
printf '%s\n' "$DECISION"
