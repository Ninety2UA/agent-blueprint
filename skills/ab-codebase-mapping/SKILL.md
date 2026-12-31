---
name: ab-codebase-mapping
description: "Maps how an unfamiliar codebase is built, read-only, and saves the map in docs/context/. Use when joining a project, before changing code nobody here knows, or when the user asks how the code is structured or how it works."
argument-hint: "[optional: focus area or module name]"
---

# Codebase Mapping

Map an unfamiliar codebase, or one area of it, into structured documentation before making any changes. The map becomes the shared context for all subsequent development work. The run is done when the map is saved under `docs/context/` and its key findings are presented to the user.

## The Iron Law

Change no source code, tests or configuration until the map is complete and saved. Mapping is read-only, because an edit made mid-map changes the thing being mapped and mixes two tasks that should be reviewed apart. When you find something that needs fixing, add it to the map's Concerns section instead of fixing it inline.

## Process

### Step 1: Dispatch the Mapper

Hand the mapping to the codebase-mapper helper, scoped to what the user asked for: the focus area or module they named, or the full project when they named none.

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: `references/agents/codebase-mapper.md`. Inputs:

```
Task: Map the [project/module] codebase.
Focus area: [specific area if provided, or "full project"]
Save findings in the format specified by your output template.
```

If the codebase is large, start several mapper helpers in parallel, one per major module or directory, each with the same prompt file and its own focus area. Where helpers cannot run in parallel, map the modules one after another.

### Step 2: Review the Map

When the helper returns, review the map for:
- Completeness — are all major modules covered?
- Accuracy — do the descriptions match what you see in the code?
- Actionability — can a developer use this to navigate the codebase?

With several helpers, merge their maps into one before this review. Start a mapper that returned nothing or only part of its area once more; what stays unread keeps its line under Unmapped in the saved map.

### Step 3: Save the Map

Save the map to `docs/context/CODEBASE-MAP.md` (or `docs/context/MAP-[module-name].md` for focused maps).

If `docs/context/CONVENTIONS.md` doesn't exist yet, extract the convention findings from the map into a new CONVENTIONS.md.

Add the critical concerns to `BACKLOG.md` as well, so they are not lost once the session ends.

### Step 4: Orient the Session

Present the key findings to the user:
- Architecture pattern and primary data flow
- Top concerns (ordered by severity)
- Recommended areas to investigate further
