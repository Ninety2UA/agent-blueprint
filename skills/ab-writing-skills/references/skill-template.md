# SKILL.md skeleton

Loaded on demand from SKILL.md when creating a skill.

```markdown
---
name: ab-<what-it-does>
description: "[What the skill does, and how, in one clause.] Use when [the situations that call for it]. Not for [the near-neighbour case] (the ab-<sibling> skill)."
---

# Skill Name

The outcome: what the skill produces and how the reader knows it is done.

## The steps
Only what must happen in this order, each with its reason and any exact command.
Point to a `references/` file at the step that needs it, saying when to open it and what it gives.

## Judgment calls
What only this project or domain knows: the hard choices, the quality bar, the traps.
```

Leave a section out when it has nothing to say. A pointer that summarizes the file it points to invites the reader to skip the file.

## Skill Creation Checklist

**Before writing**
- [ ] The adopt and reject results are written down
- [ ] The baseline ran without the skill, and what went wrong is recorded

**Writing**
- [ ] Name is `ab-` plus lowercase words joined by hyphens, equal to the folder name, and says what the skill does on its own
- [ ] Frontmatter uses only the agentskills keys plus `argument-hint` and `disable-model-invocation`; no `effort` or `model`
- [ ] Description (at most 1,024 characters) names what the skill does first, then "Use when ...", then "Not for ..." naming the sibling skill
- [ ] Host-dependent steps use the capability snippets, each as its own paragraph
- [ ] Whole SKILL.md within 8,000 bytes; detail moved to `references/`
- [ ] Moved text kept its rules: before the move, list the phrases that carry one (a threshold, a named value, a "never" or "only" condition); after it, search the skill folder for each and confirm it is still there
- [ ] Every step holds for any capable model (`portable-authoring.md` § How a skill reads)
- [ ] Every retry, loop or wait says when it stops
- [ ] Each paragraph answers a failure seen in the baseline, or states a fact the model cannot know

**Before shipping**
- [ ] The same tasks ran with the skill, in one batch with the baseline
- [ ] Passages that made no difference are gone
- [ ] Portability gate, snippet sync check and collision gate pass (in the Agent Blueprint repository)
- [ ] Commit when authorized by the workflow and user instructions. Push to a configured fork only if the user's own messages request or confirm publishing; otherwise leave the change local.
