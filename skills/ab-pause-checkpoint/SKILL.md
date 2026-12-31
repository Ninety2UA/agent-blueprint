---
name: ab-pause-checkpoint
description: "Saves the user's place for a quick return. Use when the user wants to pause, take a break, step away or save progress. Not for the end of the session (ab-session-wrap)."
argument-hint: "[optional: reason for pausing]"
---

# Pause Checkpoint

Save the user's place so they can come straight back to it. The pause is done when the checkpoint and the execution state are both written and the user has been told how to resume.

1. Run the ab-context-checkpoint skill. If the user gave a reason for pausing, use it as the checkpoint's brief description.
2. Run the ab-session-continuity skill and follow its Process: Pausing Work to update `docs/context/STATE.md` with the current execution state (wave progress, task completion, blockers).

This is documentation only: change no source code, because a pause should preserve the state, not change it, and an edit made on the way out goes unreviewed.
