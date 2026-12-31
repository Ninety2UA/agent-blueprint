# Loop guidance

Loaded on demand from SKILL.md when choosing a configuration, or checking how callers use the loop.

## Convergence modes

| Mode | Exit When | Best For |
|------|-----------|----------|
| **fast** (default) | P1 count = 0 | Most features — catches critical issues |
| **deep** | P1 + P2 count = 0 | Important features — catches all significant issues |
| **perfect** | P1 + P2 + P3 = 0 | High-stakes (auth, payments, data migrations) |

## Loop diagram

```
┌──────────────────────────────────────────────────┐
│           ITERATIVE REFINEMENT LOOP              │
│                                                  │
│  ┌──► Dispatch ab-review-swarm                     │
│  │         │                                     │
│  │    Collect findings (P1/P2/P3 counts)         │
│  │         │                                     │
│  │    ┌────┴──────────┐                          │
│  │    │ Converged?    │                          │
│  │    │ (per mode)    │                          │
│  │    └────┬──────────┘                          │
│  │   yes   │   no                                │
│  │         │    │                                │
│  │   EXIT  │    Dispatch ab-resolve-in-parallel     │
│  │  (done) │    for qualifying findings          │
│  │         │         │                           │
│  │         │    Run tests + build                │
│  │         │         │                           │
│  │         │    ┌────┴─────┐                     │
│  │         │    │ Tests OK? │                    │
│  │         │    └────┬─────┘                     │
│  │         │   yes   │   no                      │
│  │         │         │   Debug + fix             │
│  │         │         │                           │
│  │         │    Commit fixes                     │
│  │         │         │                           │
│  │         │    iteration++                      │
│  │         │         │                           │
│  │         │    ┌────┴────────────┐              │
│  │         │    │ < max_iterations? │            │
│  │         │    └────┬────────────┘              │
│  │         │   yes   │   no                      │
│  │         │         │                           │
│  └─────────┘    MAX REACHED                      │
│                 (report remaining findings)       │
└──────────────────────────────────────────────────┘
```

## Integration with Other Skills

| Situation | What Happens |
|-----------|-------------|
| Called by `ab-ship-pipeline` | Runs after execution, default 3 iterations, fast convergence |
| Called by `ab-build-pipeline --iterate N` | Replaces single-pass review (Stage 5) with N-iteration loop |
| Called standalone | User invokes directly for iterative polish |
| Finding requires architecture change | EXIT loop, report blocker, escalate to user |
| All findings are P3 in fast mode | Converged — P3s are suggestions, not blockers |

## Quick Reference

| Scenario | Recommended Config |
|----------|-------------------|
| Standard feature | 3 iterations, fast convergence |
| Auth/security feature | 5 iterations, deep convergence |
| Data migration | 5 iterations, deep convergence |
| Payment/billing code | 10 iterations, perfect convergence |
| Quick bug fix | 1 iteration, fast convergence (essentially a single review) |
