# PR body

Loaded on demand from SKILL.md when writing or rewriting a pull request body.

## Description rules

Title: concise, imperative mood (`Add user authentication`, not `Added user auth`). Body: what changed, why, how to test it, and the issues it closes.

- **Motivation before mechanism.** The first paragraph states the problem and the outcome. A reader who stops after `## Why` knows whether to care; `## How` comes after.
- **Size by decision cost.** Length follows what the reviewer must decide, not the diff's line count. A low-risk diff gets a short body; a wide or risky one gets every section filled.
- **One change per PR.** Leave unrelated fixes for their own PR. Past about 400 changed lines review quality drops, so offer to split.
- **Honor a repository template.** If `.github/PULL_REQUEST_TEMPLATE.md` (or the repository's equivalent) exists, keep its section headers and fill them; add `## Plan audit` and the disclosure line inside it rather than replacing it.
- **Record unapplied findings.** Every self-review or reviewer finding you chose not to apply goes under `## Checklist` as an unticked `Not applied:` line with the reason, and so does each Deferred Issue and Known Stub the plan's execution handed over. The reviewer sees the decision, not a silent omission.
- **Credit the work you continue.** When the branch carries on someone else's work (their branch, their abandoned pull request, a teammate's commits), keep their commit authorship and any `Co-authored-by:` trailers, name them in the body and link the original pull request. A squash merge carries their trailers into the squash message, with the names and addresses already in the history, never ones you construct. The AI-assistance line below stays as well; it does not stand in for the person's credit.
- **Disclose AI assistance.** The body ends with the disclosure line; `CONTRIBUTING.md` owns the rule. Report the model identity you can actually report; "not disclosed" is an honest answer, a guessed model name is not.

## Template

```markdown
## What
[One paragraph: the problem, then the outcome — rationale before mechanism]

## Why
[Motivation — what problem does this solve, and what happens if it stays unsolved?]

## How
[Brief technical approach — not a code walkthrough, but the key design decisions]

## Testing
[How to verify this works — specific steps or test commands]

## Plan audit
| Item | State | Evidence |
|------|-------|----------|
[The classification table from ab-finishing-a-development-branch Step 3, or the single line `NO PLAN`]

Unplanned diff work:
[The list from the same audit, one line each, or `none`]

## Checklist
- [ ] Tests pass
- [ ] No new warnings
- [ ] Documentation updated (if applicable)
- [ ] Migration reversible (if applicable)
- [ ] Not applied: <review finding> — <reason> (one line per unapplied finding; drop when none)

AI assistance: <the model identity the agent can report, or "not disclosed">
```

## Body scan

Run it on the body file before `gh pr create`, `gh pr edit` or any push that carries the body. It must print nothing. A hit (a key, a token, an email address, a home-directory path) stops the command: redact or remove it, rescan, and only then run the command.

```bash
grep -nE 'AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|(^|[^A-Za-z0-9_-])sk-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|/(Users|home)/[A-Za-z0-9._-]+' .agent-blueprint/run/pr-body.md
```

## Commit scan

A push publishes every commit in it, also a key a later commit removed. Before each push, with `<remote>` the one you push to:

**Bundled scripts.** Paths such as `scripts/run.sh` are in this skill's folder, beside its SKILL.md: run them by full path from the project. Run a script through its interpreter (`bash` for `.sh`; `python3`, or `python` if that is missing, for `.py`) instead of relying on its executable bit, and if the interpreter is missing, say so and stop that step.

```bash
list=$(bash scripts/outgoing-commits.sh "$(git remote get-url --push <remote>)" "$(git merge-base HEAD <default branch>)") &&
  printf '%s\n' "$list" | bash scripts/scan-secrets.sh --commits -
```

Exit 0 with no output is a clean scan. Any non-zero exit stops the push. A hit names the place and the kind, never the value: show it, and let the user decide whether it is a real secret (then rotate it and take it out of the commits) or a test value. A non-zero exit without a hit means the commits could not be listed or scanned; show the error.

## Pre-flight diff

```bash
# Review your own diff (main stands for the default branch)
git diff main...HEAD --stat
git diff main...HEAD
```
