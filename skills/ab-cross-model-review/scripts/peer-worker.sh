#!/usr/bin/env bash
# peer-worker.sh: one peer CLI, from the checks to the recorded outcome. peer.py runs it.
#
# Usage: peer-worker.sh preflight PEER REPOSITORY
#            One JSON line: {"ready": true} or {"ready": false, "reason": "..."}.
#            Starts no CLI and fetches nothing. REPOSITORY may be empty.
#        peer-worker.sh service
#            {"service": "..."}: who Claude Code is set to send to in place of Anthropic, or "".
#        peer-worker.sh session JOB
#            Opens a session with the peer and closes it again; no prompt is sent. Same JSON.
#        peer-worker.sh run JOB
#            Sends the prompt and writes outcome.json and reply.txt into JOB.
#
# JOB is the private folder peer.py prepared: job.json (peer, model, effort, keep_env, and the limits
# idle, hard and sign_in in seconds), start/ and work/, each with a package.json of its own, and start/prompt.md. While it runs, the
# worker touches JOB/alive, and it ends when JOB/stop appears: peer.py may sit inside a host's
# sandbox that the worker runs outside of, where neither signals nor process ids reach.
#
# outcome.json: outcome (end_turn, another stop reason, error, incomplete, not-sent), sent (whether
# the prompt went out), reason, served [{model, tokens}], acpx (the release that ran), seconds.
# Exit: 0 whenever the answer was written; 2 = usage.

set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source-path=SCRIPTDIR source=acpx-transport.sh
. "$HERE/acpx-transport.sh"

usage() { sed -n -- '1d; /^#/!q; s/^# \{0,1\}//p' "$0"; exit 2; }

ready()     { printf '{"ready": true}\n'; }
not_ready() {   # REASON; without jq the reason is one of this script's own fixed sentences
    if command -v jq >/dev/null 2>&1; then jq -cn --arg r "$1" '{ready: false, reason: $r}'
    else printf '{"ready": false, "reason": "%s"}\n' "$1"; fi
}

PEER_PID=""
# A zombie still answers kill -0, so ask ps for the state where it can tell.
alive() {
    local state
    kill -0 "$1" 2>/dev/null || return 1
    state=$(ps -o state= -p "$1" 2>/dev/null) || return 0
    state=${state//[[:space:]]/}
    [ -n "$state" ] && [ "${state#Z}" = "$state" ]
}

# End the peer's whole process group: npx, acpx, the adapter and the CLI.
reap() {
    local pid="$1"
    kill -TERM -- "-$pid" 2>/dev/null || kill -TERM "$pid" 2>/dev/null
    for _ in 1 2 3 4 5; do
        alive "$pid" || break
        sleep 1
    done
    kill -KILL -- "-$pid" 2>/dev/null
    return 0
}

stopped() {
    [ -z "$PEER_PID" ] || { reap "$PEER_PID"; wait "$PEER_PID" 2>/dev/null; }
    exit 0
}
trap stopped TERM INT

field() { jq -r "$1 // empty" "$JOB/job.json"; }

load_job() {
    JOB="$1"
    if [ ! -f "$JOB/job.json" ] || [ ! -d "$JOB/start" ] || [ ! -d "$JOB/work" ]; then
        echo "peer-worker: not a job folder: $JOB" >&2; exit 2
    fi
    PEER=$(field .peer); MODEL=$(field .model); EFFORT=$(field .effort)
    IDLE=$(field .idle); HARD=$(field .hard); SIGN_IN=$(field .sign_in)
    ACPX_KEEP_ENV=$(field '(.keep_env // []) | join(" ")')
    STREAM="$JOB/stream.jsonl"; ERRORS="$JOB/stderr.log"
}

# Runs COMMAND until it ends, falls silent for IDLE seconds, has used LIMIT seconds or is told to
# stop. Sets EXIT and CUT (idle, limit, sign-in, stop or empty).
watch() {   # LIMIT COMMAND...
    local limit="$1" started now size last=-1 changed session=starting asked="" pause=0.2
    shift
    CUT=""
    : > "$STREAM"; : > "$ERRORS"
    set -m
    ( cd "$JOB/start" && exec "$@" ) < /dev/null > "$STREAM" 2> "$ERRORS" &
    PEER_PID=$!
    set +m
    started=$(date +%s); changed=$started
    while alive "$PEER_PID"; do
        : > "$JOB/alive" 2>/dev/null
        now=$(date +%s)
        size=$(cat "$STREAM" "$ERRORS" 2>/dev/null | wc -c)
        [ "$size" = "$last" ] || { last=$size; changed=$now; }
        [ $((now - started)) -lt 3 ] || pause=1
        if [ -e "$JOB/stop" ] || [ ! -d "$JOB/start" ]; then CUT=stop
        elif [ $((now - changed)) -ge "$IDLE" ]; then CUT=idle
        elif [ $((now - started)) -ge "$limit" ]; then CUT=limit
        elif [ "$session" != open ] && [ "$pause" = 1 ]; then
            # Counted from the request for a session, so a slow first download by npx is no sign-in.
            session=$(acpx_session_state "$STREAM")
            if [ "$session" = pending ]; then
                : "${asked:=$now}"
                [ $((now - asked)) -lt "$SIGN_IN" ] || CUT=sign-in
            fi
        fi
        [ -z "$CUT" ] || { reap "$PEER_PID"; break; }
        sleep "$pause"
    done
    wait "$PEER_PID" 2>/dev/null; EXIT=$?
    reap "$PEER_PID"   # what the peer left behind in its group
    PEER_PID=""
}

# Builds the command for PROMPT ("-" opens a session only) and runs it, once more with fresh npm
# metadata when npm could not find a version.
run_peer() {   # PROMPT
    local began token
    began=$(date +%s)
    : > "$JOB/alive"
    while :; do
        COMMAND=()
        while IFS= read -r -d '' token; do COMMAND+=("$token"); done \
            < <(acpx_command "$PEER" "$JOB" "$MODEL" "$EFFORT" "$HARD" "$1" || printf 'FAILED\0')
        if [ "${COMMAND[${#COMMAND[@]}-1]}" = FAILED ]; then CUT=setup; EXIT=1; return 0; fi
        if [ -e "$JOB/stop" ]; then CUT=stop; EXIT=1; : > "$STREAM"; : > "$ERRORS"; return 0; fi
        watch $((HARD - ($(date +%s) - began))) "${COMMAND[@]}"
        [ "$(acpx_outcome "$STREAM")" = not-sent ] && acpx_npm_retryable "$ERRORS" "$STREAM" || return 0
        ACPX_NPM_REFRESH=true
    done
}

# Why nothing was sent, in one sentence.
unsent_reason() {
    local reason refused models
    case "$CUT" in
        setup)   if [ -s "$JOB/reason" ]; then cat "$JOB/reason"; else echo "the private files of this run could not be written"; fi; return ;;
        stop)    echo "stopped"; return ;;
        sign-in) echo "$(acpx_bin "$PEER") is waiting for a sign-in; start it once yourself and sign in"; return ;;
        idle|limit) echo "$(acpx_bin "$PEER") did not open a session in time"; return ;;
    esac
    case "$EXIT" in
        "$ACPX_EXIT_NO_ACPX")    echo "npx installed no acpx"; return ;;
        "$ACPX_EXIT_NO_ADAPTER") echo "the adapter $(acpx_adapter_package "$PEER") was not installed beside acpx"; return ;;
    esac
    reason=$(acpx_npm_failure_reason "$ERRORS"); [ -n "$reason" ] || reason=$(acpx_npm_failure_reason "$STREAM")
    [ -z "$reason" ] || { echo "$reason"; return; }
    if acpx_signed_out "$STREAM"; then acpx_sign_in "$PEER"; return; fi
    reason=$(acpx_failure_evidence "$STREAM")
    refused=$(acpx_refused_option "$STREAM")
    [ -z "$refused" ] || reason="the adapter refused $refused${reason:+ ($reason)}"
    [ -n "$reason" ] || reason=$(grep -m1 -E '^[A-Za-z]*[Ee]rror( \[[A-Z_]+\])?:' "$ERRORS" 2>/dev/null)
    [ -n "$reason" ] || reason="acpx ended with code $EXIT before sending anything"
    models=""
    [ -z "$MODEL" ] || models=$(acpx_advertised_models "$STREAM")
    printf '%s%s\n' "$reason" "${models:+; models it offers: $models}"
}

case "${1:-}" in
    preflight)
        [ $# -eq 3 ] || usage
        if acpx_preflight "$2" "$3"; then ready; else not_ready "$ACPX_REASON"; fi ;;

    service)
        jq -cn --arg s "$(acpx_claude_service)" '{service: $s}' ;;

    session)
        [ $# -eq 2 ] || usage
        load_job "$2"
        run_peer -
        if [ "$EXIT" -eq 0 ] && grep -q '"session_ensured"' "$STREAM"; then ready; else not_ready "$(unsent_reason | cut -c1-400)"; fi ;;

    run)
        [ $# -eq 2 ] || usage
        load_job "$2"
        began=$(date +%s)
        run_peer "$JOB/start/prompt.md"
        outcome=$(acpx_outcome "$STREAM")
        acpx_text "$STREAM" > "$JOB/reply.txt"
        sent=true; reason=""
        case "$outcome" in
            end_turn) [ -s "$JOB/reply.txt" ] || reason="the peer ended its turn without a reply" ;;
            not-sent) sent=false; reason=$(unsent_reason) ;;
            *)
                case "$CUT" in
                    idle)  reason="no output for $IDLE seconds" ;;
                    limit) reason="not finished after $HARD seconds" ;;
                    stop)  reason="stopped" ;;
                    *)
                        # Exit 5 is acpx's refusal of a permission; with a cancelled turn the refusal ended it.
                        if [ "$outcome" = cancelled ] && [ "$EXIT" -eq 5 ]; then reason="the peer asked for a permission it does not get, which ended its turn"
                        else reason=$(acpx_failure_evidence "$STREAM"); fi ;;
                esac ;;
        esac
        acpx_served_models "$STREAM" "$PEER" \
            | jq -Rn --arg outcome "$outcome" --argjson sent "$sent" --arg reason "$(printf '%s' "$reason" | tr '\n' ' ' | cut -c1-600)" \
                --arg acpx "$(acpx_version "$STREAM")" --argjson seconds $(($(date +%s) - began)) \
                '{outcome: $outcome, sent: $sent, reason: $reason, acpx: $acpx, seconds: $seconds,
                  served: [inputs | capture("^(?<model>\\S+) (?<tokens>\\d+)$") | .tokens |= tonumber]}' \
            > "$JOB/outcome.tmp" && mv "$JOB/outcome.tmp" "$JOB/outcome.json" ;;

    *) usage ;;
esac
