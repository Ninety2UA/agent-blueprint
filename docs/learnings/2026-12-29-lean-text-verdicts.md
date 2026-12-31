---
title: "Decision record: 2026-12-29 watch and lean-text release, shipped as 4.4.0"
date: 2026-12-29
category: gate-decision
cycle: watch-2026-12-29
applies_when:
  - Someone proposes adding a rationalization table, a red-flag list, a start announcement or a reminder hook
  - A skill description grows, or a new skill joins the catalog
  - Someone asks where a pipeline's cost comes from
tags: [gate-decision, cli-watch, skill-catalog, prompt-text, context-cost, opus-5-6, fable-5-2, gpt-6]
---

# 2026-12-29: less text, a short catalog, defects first

Window 2026-11-22 to 2026-12-29: twelve CLIs and eleven skill collections. Outcome: no skill added, renamed or
removed; 53 skills, 30 helper prompts, 9 Claude hooks (one removed). The previous record is
[the 2026-11-22 cycle](2026-11-22-watch-cycle-verdicts.md).

## Where the cost is

On the smoke eval at `medium`, about three quarters of a pipeline's cost is writing the starting context of each
session and each helper to the cache. Test runs and replies are the small part. The largest piece Blueprint controls
is its skill catalog, because Claude Code gives it to every helper too.

| Text, Opus 5.6 at `medium` | Run 1 | Run 2 | Mean | Change |
|---|---|---|---|---|
| 4.3.3 | $3.43 | $3.04 | $3.23 | |
| Skill bodies cut by 12 percent, same catalog | $3.11 | $3.08 | $3.10 | -4% |
| The same, catalog cut from 32,491 to 12,906 characters | $2.92 | $2.99 | $2.95 | -9% |
| 4.4.0, after the review fixes | $3.13 | $3.00 | $3.07 | -5% |
| No plugin | $1.06 | $0.97 | | |

Every task passed in every run. Runs that repeat a test on unchanged code did not fall: 11 to 13 per measurement before,
11 to 14 after. Two runs of one text differ by up to 13 percent, so no step is
clearly outside the noise. The certain part is the size: 19,600 characters fewer in every session and helper. Cutting text a session does not load saves nothing; cut what every helper loads first.

## What the guides and tests say

- Anthropic on [agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/): verification rituals added 23
  percent cost, a reviewer on every tool call 89, a mandatory specialist subagent 55. The guides for Fable 5.2 and
  Opus 5.6 say to drop standing delegation prompts and context countdowns, and to run the tests for a change once and
  the full suite once at the end.
- Independent tests of coding-agent skills find small or no gains at a higher price: arXiv 2602.11988, 2603.15401,
  2608.23067, 2604.11088, 2607.27250. Two find gains from project instructions: 2601.20404, 2612.12725. Both concern
  facts about the project, which the scaffolds keep.

## Decisions

- **A rule stands once, as a rule.** Tables of excuses and lists of red flags repeat it. `ab-writing-skills` now tests
  a skill on ordinary tasks against a baseline, and no longer asks for such a table.
- **A new rule needs a failure seen in a run.** 61 of 90 mined candidates wait for one.
- **No hook that guesses at context use.** The tools compact on their own.
- **The catalog has a budget,** 14,000 characters, held by a gate. A new description takes its room from the others.
- **Checks stay.** The reproduction before a fix, the fresh reviewer and the plan check ran in every measured run.

## Deferred

Retiring skills that lose to a plain request (needs harder tasks than the smoke eval's), the eve upgrade to 1.30,
Grok Build 2.x facts, and stricter isolation in the smoke eval.
