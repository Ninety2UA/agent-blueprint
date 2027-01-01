---
name: ab-deep-research
description: "Researches a topic before planning with parallel helpers (docs, best practices, git history, past learnings, the code itself) and writes one brief. Use when planning in unfamiliar technology, before an architectural decision, or when the user asks to research or investigate first. Not for enriching an existing plan (ab-deepen-plan)."
argument-hint: "<topic or feature to research>"
metadata:
  version: "4.5.0"
---

# Deep Research — Multi-Agent Parallel Research

Five research helpers work in parallel, a synthesizer merges what they find, and the run ends with one research brief in `docs/research/` that feeds planning. This is not Claude Code's bundled deep-research workflow; see `references/host-notes.md` § Not the bundled workflow.

**Working folder.** Blueprint working files live under `.agent-blueprint/` in the project root. Before the first write there, make sure `.agent-blueprint/.gitignore` exists and lists `run/`, `team/`, `review-runs/`, `cache/` and `.gitignore`.

**Provenance record.** Before any other work, run this as written from the project root: `mkdir -p .agent-blueprint/run/provenance && date -u +'{"skill": "ab-deep-research", "version": "4.5.0", "started_at": "%Y-%m-%dT%H:%M:%SZ", "helper_steps": []}' > .agent-blueprint/run/provenance/ab-deep-research.json`. Each Helper step adds `{step, path: helper|inline}` to `helper_steps`.

## Step 0: Load Project Configuration

Check `blueprint.local.md` for configured research helpers. If it names none, use the five below.

## Step 1: Define Research Questions

Based on the topic, formulate specific research questions for each helper:

1. **What has been done before?** (learnings-researcher)
2. **What do the frameworks/libraries recommend?** (framework-docs-researcher)
3. **What are industry best practices?** (best-practices-researcher)
4. **Why does the current code look this way?** (git-history-analyzer)
5. **What files and dependencies will this change touch?** (codebase-context-mapper)

## Step 2: Dispatch Research Helpers in Parallel

Start all the research helpers at once. They do not depend on each other, so the step takes only as long as the slowest one.

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt files and inputs:
- `references/agents/learnings-researcher.md`: Search docs/solutions/ and docs/research/ for past work related to [topic]. Report findings with file references.
- `references/agents/framework-docs-researcher.md`: Research the documentation and best practices for [relevant frameworks] related to [topic]. Check installed versions in dependency files.
- `references/agents/best-practices-researcher.md`: Research industry best practices and common patterns for implementing [topic]. Focus on practical, proven approaches.
- `references/agents/git-history-analyzer.md`: Analyze git history for files related to [topic]. Understand why the current code structure exists and what changes have been made previously.
- `references/agents/codebase-context-mapper.md`: Map all files, functions, and integration points that would be affected by implementing [topic]. Produce a focused impact map.

Helper and search limits on Claude Code: `references/host-notes.md` § Session caps.

## Step 3: Synthesize

When all helpers return, start the research-synthesizer. It keeps the session's effort: weighing the findings against each other is the judgment this run is for.

**Helper step.** Never skip a review, plan or repro check: each one a skill or loop starts gets a fresh subagent (not a fork). Other steps use one if you can when required, in parallel or to spare long reads. Give it the prompt file below (absolute path or text) and inputs; keep the session's model and effort; wait. Else follow the file yourself. Return its Output; log which path ran in any provenance record.

Prompt: `references/agents/research-synthesizer.md`. Inputs: Synthesize these research outputs into one unified brief: [all helper outputs]. Focus on: consensus findings, unique insights, contradictions, and gaps.

## Step 4: Save and Present

Save the synthesized brief to `docs/research/YYYY-MM-DD-[topic-slug].md`.

Present to the user:
- **Key findings** (consensus across helpers)
- **Unique insights** (from individual helpers)
- **Contradictions** (where helpers disagreed)
- **Gaps** (what needs further investigation)
- **Recommended approach** (based on all evidence)

**Asking the user.** Use your question tool if you have one, with at most three options; otherwise ask in plain text. In a headless or unattended run nobody answers: take the default named below, say so in your output, and log it in the run state's decisions if there is a run state.

Ask "Research complete. Ready to start brainstorming based on these findings?" Options: start brainstorming (the ab-brainstorming skill picks up the brief from `docs/research/`), or stop here. Default when nobody answers: stop here, with the brief's path in the output.
