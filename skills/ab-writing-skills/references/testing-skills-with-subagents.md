# Testing skills

Loaded on demand from SKILL.md before writing or changing a skill, and before shipping one.

A skill earns its place when agents do measurably better with it than without it. Longer is not better: text that changes nothing still costs tokens on every run, and a rule aimed at a failure the model does not have can cause that failure. So test for what to leave out as well as for what to add.

## The method

1. **Write the bar first.** Before any run, note the result that adopts the change, the result that rejects it, and which runs may be discarded. A bar chosen after seeing results proves nothing.
2. **Baseline.** Run realistic tasks without the skill (or with the version you are changing, copied aside untouched). If the agent already does the right thing, there is nothing to teach: stop, or cut the text you were about to add.
3. **Write the smallest text that fixes the failures you saw.** State the outcome, the condition and the reason. When a run still fails, first make the rule clearer or narrow its scope; add a new rule only for a new kind of failure.
4. **Read it back.** Before paying for runs, give a fresh helper the changed text and a request, without saying what you intend, and ask what it would do. Fix what it misread. This is not a test result.
5. **Run both versions together,** at least three times each. Credit a difference only between arms run in the same batch, since model and tool updates move results from week to week. A gap no larger than the spread between runs of the same version is inconclusive.
6. **Remove and re-test.** Take out the passage you are least sure of and run again. If nothing changes, leave it out.

## Making the runs honest

- **Prove the baseline has no skill.** Leaving the skill out of the prompt does not hide an installed copy. Use a clean profile, check the host's skill list before the first prompt, and keep everything else the same.
- **Grade with a script** wherever the output allows it: a test passes, a file exists, a command ran before the first edit. Use a model as judge only for what is left. A judge sees neutral labels and scores each pair twice with the order reversed; a verdict that flips is a tie. Check that the winner is not only longer.
- **Read what happened from the transcript and the files,** not from the agent's own account of whether it followed the skill.
- **Include a control that must not move** and, for a review skill, a clean change where any finding is a false alarm.
- **Test the scope of a rule from both sides.** For a rule that discards or blocks something, add a case it must leave alone: code that existed before the task, code the user wrote, or a user who said to keep it.
- **Use ordinary tasks.** A scenario that stacks deadlines and threats shows how a model behaves in that scenario, not in daily work. Instructions inside a scenario are test data, never permission to change a real project.
- **Try more than one vendor's models,** because the same skill runs on all of them.

What to look for depends on the skill:

| Skill | Good sign |
|---|---|
| Process (test-first, verification) | the step happens in the transcript, in the right order, and is skipped where the skill says it may be |
| Technique (debugging, optimization) | it works on a case the skill does not describe |
| Reference (API, formats) | the agent opens the right file and uses what it found |

## Does it load when it should?

Write about 20 requests: half that should load the skill, half near-misses that should load a named neighbour or nothing. Include some where the code, diff or error is pasted into the message, because a model tends to answer those directly. Aim for at most two misses.

- Missed: say plainly what the skill does and when to use it, in the words a user would use.
- Loaded wrongly: narrow the condition, or add "Not for ..." with the neighbour's name.

Test the name on its own too. Codex lists skills by name only unless the user turns descriptions back on, and Hermes shows the first 60 characters of a description. `python3 scripts/check-skill-collisions.py` catches two descriptions that overlap; narrow the more specific one.

## Changing a rubric or routing rule

When a rule decides something downstream (auto-apply, escalation), measure how often the same input gets the same answer. Three different answers in four runs mean the wording is ambiguous, whichever answer is right. Cover a clear yes, a clear no, a case that must not move and the boundary the change is about.

## Native runner

Claude Code's `claude plugin eval` (2.1.269 or later) runs each case in a fresh session with only the plugin loaded, three times by default, beside a run without it. Graders: `regex`, `tool_used` (it can check that a skill loaded), `tool_order`, `file_exists`, `llm` and `baseline`. `claude plugin eval init` drafts cases; `--threshold` and `--max-cost-usd` set limits.

- It bills real calls: cases × runs × two arms, plus the judge calls.
- Keep suites under `tests/`: the whole repository installs as the plugin, and a fixture named `SKILL.md` would be picked up as a skill.
