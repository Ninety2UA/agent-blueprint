"""Decision for ship-loop.sh: prints "allow", or the block decision as JSON.

A file rather than a heredoc: under pipe pressure macOS shrinks pipes to 512 bytes, and Bash 5.1 and
later can block while writing a larger heredoc into one.
"""
import json, os, sys
state_file, guard_file, ceiling, raw = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
try:
    state = json.load(open(state_file, encoding="utf-8"))
except Exception:
    print("allow"); sys.exit(0)
if not isinstance(state, dict) or state.get("status") != "running":
    print("allow"); sys.exit(0)
if state.get("driver") == "runner":
    print("allow"); sys.exit(0)
try:
    hook = json.loads(raw) if raw.strip() else {}
except Exception:
    hook = {}
session = hook.get("session_id", "") if isinstance(hook, dict) else ""
own = state.get("session_id", "")
if session and own and session != own:
    print("allow"); sys.exit(0)
guard = {}
try:
    guard = json.load(open(guard_file, encoding="utf-8"))
except Exception:
    guard = {}
if not isinstance(guard, dict) or guard.get("session_id") != session:
    guard = {"session_id": session, "count": 0}
if guard.get("count", 0) >= ceiling:
    print("allow"); sys.exit(0)
guard["count"] = int(guard.get("count", 0)) + 1
try:
    tmp = guard_file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(guard, fh)
    os.replace(tmp, guard_file)
except Exception:
    pass
stage = state.get("stage", "?")
reason = ("The ship-pipeline run in .agent-blueprint/run/state.json is still running (stage %s, send-back %d of %d). "
          "Continue it: read state.json and go on from that stage. To stop instead, set its status to blocked or "
          "needs-human with a reason." % (stage, guard["count"], ceiling))
print(json.dumps({"decision": "block", "reason": reason,
                  "systemMessage": "Ship pipeline still running: stage %s (%d/%d)" % (stage, guard["count"], ceiling)}))
