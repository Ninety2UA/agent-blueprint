---
name: ab-verification-before-completion
description: "Backs every completion claim with evidence from a run on the current code. Use before saying work is done, tests pass or a bug is fixed, before committing or opening a PR, and before trusting a helper's report."
---

# Verification Before Completion

Someone will act on "done", so back it with evidence. A finished report names the command that proves the claim and quotes the output that matters, or states the actual status when the output says otherwise.

## The check

1. Name the command that would prove the claim, and what its output would look like if the claim were false. A command that passes whatever the code does proves nothing.
2. Run it, unless you already ran it on this exact state. A result stays valid until the code, tests, dependencies or configuration it covers change; after that, run it again. Repeating a run on unchanged code adds nothing.
3. Read the whole result: exit code, failures, skips. Report the claim with that evidence, or the real status.

Run the tests for what you changed as you go, and the project's full suite once on the final code.

## What counts

| Claim | Evidence | Not enough |
|-------|----------|----------------|
| Tests pass | The project suite's output on the final code: 0 failures, or every failure named, including ones you didn't cause | One file's run, a run from before the last edit, a run where every test was skipped |
| Build or lint is clean | That command's own exit code 0 | Another tool passing; the exit code of a pipeline such as `test \| tail`, which reports `tail` |
| Bug fixed | The original symptom, tried again, is gone | Code changed |
| Regression test works | It fails with the fix taken out and passes with it | It passed once |
| A helper finished | The diff, and the checks run on it | Its report |
| Requirements met | Each requirement in the plan, checked one by one | Tests passing |

If you cannot run the check, say which one and why, and leave the claim out.
