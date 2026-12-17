---
name: systematic-debugging
description: Finds the root cause of a bug with a disciplined Reproduce → Isolate → Hypothesize → Test → Fix loop that ends in a regression test. Use when something "doesn't work", a test is failing or flaky, there is a crash, stack trace, wrong output, or a regression ("it used to work"), or when a first fix attempt didn't stick.
---

# Systematic Debugging

## Contents

- Overview
- When to Use
- The Loop
- Step 1: Reproduce
- Step 2: Isolate
- Step 3: Hypothesize
- Step 4: Test
- Step 5: Fix + Regression Test
- Instrumentation
- Anti-Patterns
- Stop Conditions and Escalation
- Checklist

## Overview

Debugging is an experiment, not a guessing game. Every step either shrinks the search space or eliminates a hypothesis. If a change you make cannot be explained by a written hypothesis, you are no longer debugging — you are hoping. The output is a root cause, a minimal fix, and a test that fails without the fix.

## When to Use

- A bug report, failing test, crash, hang, wrong result, or performance cliff
- A regression: "this worked last week / on the previous release"
- Flaky or environment-dependent failures ("works on my machine")
- A previous fix did not hold, or the same bug came back

**When NOT to use:** the cause is already obvious from a single error message and the fix is one line (typo, missing import) — just fix it and add the test. Pure performance tuning without a defect belongs to profiling, not this loop.

**Related:** `../test-driven-development` (the Prove-It pattern for the regression test).

## The Loop

```
Reproduce ──→ Isolate ──→ Hypothesize ──→ Test ──→ Fix + regression test
    ▲                          ▲            │
    │                          └─ refuted ──┘
    └──── can't reproduce reliably? go back, don't guess
```

Do not skip forward. Fixing before reproducing means you cannot prove the fix worked.

## Step 1: Reproduce

Goal: a command that fails **every time** (or at a known rate), in seconds.

1. Capture the exact failure: full error text, stack trace, inputs, versions, environment, time.
2. Reproduce in the original environment first, then move it closer to your desk.
3. Shrink it into a **minimal reproduction**: remove code, data, config, and steps until removing anything more makes the bug disappear. What remains is the bug's essential ingredients.
4. Encode it as an automated check (failing test or script) — this becomes the regression test later.

For flaky failures, measure the rate before changing anything: `for i in $(seq 50); do ./repro.sh || echo FAIL; done | grep -c FAIL`. A fix for a 1-in-20 flake needs far more than one green run as proof.

Common sources of non-reproducibility: time/timezone, randomness/seeds, concurrency and ordering, caches and stale builds, environment variables, locale, dependency versions, data that exists only in production.

## Step 2: Isolate

Goal: shrink "somewhere in the system" to one commit, one input, or one code path. Use binary search — it finds a needle in 1,000 items in about 10 steps.

**Commit bisection** (regressions):

```bash
git bisect start
git bisect bad                    # current HEAD is broken
git bisect good v2.3.0            # last known good ref
git bisect run ./repro.sh         # exit 0 = good, 1-127 = bad, 125 = skip (can't build)
git bisect reset                  # when done
```

Keep `repro.sh` self-contained (build + run the minimal check). Use exit 125 for commits that don't compile so they are skipped rather than misjudged.

**Input bisection:** halve the failing input (file, request payload, dataset, list of test cases) and keep the half that still fails. Repeat. For test-order dependencies, bisect the set of tests that run before the failing one.

**Code-path bisection:** check state at the midpoint of the execution path (log or breakpoint). If state is already wrong there, the bug is upstream; otherwise downstream. Repeat on the bad half. Also useful: disable half the features/middleware/config flags, swap one dependency version, or replace a component with a known-good stub.

**Reading stack traces and logs:**

- Read the whole trace. Find the **first frame in your own code** — that is usually where to look, not the library frame at the top.
- With chained exceptions ("Caused by", "During handling of the above exception"), the **innermost/original** cause is the real one.
- The line that crashes is often not the line that's wrong; ask where the bad value was *produced*.
- In logs, find the **first** anomaly in time order, not the loudest. Correlate by request/trace ID across services.
- Diff a failing run's logs against a passing run's logs; the first divergence is the lead.

## Step 3: Hypothesize

Write down a falsifiable hypothesis: a specific cause plus a prediction you can check.

- Weak: "Something is wrong with caching."
- Strong: "The user cache key omits `tenant_id`, so tenant B gets tenant A's entry. If true, clearing the cache between the two requests makes the bug disappear, and the key logged for both requests is identical."

Generate 2–3 candidates and test the cheapest-to-check / most-likely first. Keep a **hypothesis log** in the issue, PR, or a scratch file:

```markdown
| # | Hypothesis | Prediction / experiment | Result | Verdict |
|---|------------|-------------------------|--------|---------|
| 1 | Cache key omits tenant_id | Log key for tenant A and B requests | Keys identical | Supported |
| 2 | Race in session refresh | Run with 1 worker; bug persists? | Bug persists | Refuted |
```

The log prevents retesting dead ends, and it is what you hand over if you escalate.

## Step 4: Test

- **Change one variable at a time.** Two simultaneous changes make the result uninterpretable.
- Predict the outcome **before** running the experiment. A surprising result is information — update the hypothesis, don't explain it away.
- Prefer experiments that can refute the hypothesis cleanly (toggle a flag, pin a version, feed a crafted input) over ones that only add confidence.
- Experiment on the minimal repro, not in production code paths you intend to ship. Revert experimental changes before the fix.
- A hypothesis is confirmed when you can turn the bug **on and off** by controlling the suspected cause.

## Step 5: Fix + Regression Test

1. Confirm the reproduction test fails on the current code for the right reason (the assertion you expect, not a setup error).
2. Fix the **root cause** with the smallest correct change. Ask "why" until you reach the decision that was wrong, not just the line that crashed.
3. Run the regression test: it must now pass. Run the full suite.
4. Look for **siblings**: the same mistake pattern elsewhere (`grep` for the call, the key format, the copied block).
5. In the commit/PR, record root cause, why it happened, and how the test guards it.

For flaky bugs, run the repro many times after the fix at the same rate you measured before.

## Instrumentation

Add instrumentation when reading code and existing logs can't distinguish between hypotheses, or when the bug can't be stopped in a debugger (concurrency, production-only, timing-sensitive).

- Log **values and decisions** at boundaries (inputs, outputs, branch taken), with a correlation ID and a unique grep-able tag such as `DBG-1234`.
- Prefer a debugger / breakpoints for local, deterministic bugs; prefer logs/tracing for timing and distributed bugs (breakpoints change timing).
- Useful low-level tools: `strace`/`ltrace`, `tcpdump`/browser network tab, `git log -S '<string>'` to find when code appeared, profilers for hangs, core dumps for crashes.
- Remove temporary debug output before merging; keep any log that would have made this bug obvious next time, at an appropriate level.

## Anti-Patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Shotgun fixes (change several things until it passes) | You don't know which change mattered; side effects ship too | One hypothesis, one change, observed result |
| Fixing the symptom (null check, try/catch, retry, sleep) | The bad state still exists and surfaces elsewhere | Trace where the bad value was produced |
| "Works on my machine" | The difference between environments *is* the bug | Diff versions, config, env vars, data, OS; reproduce in the failing env |
| Fixing without a repro | No proof it worked; no regression guard | Reproduce first, even if it takes longer |
| Trusting assumptions ("that function is fine") | Bugs hide in the parts nobody checks | Verify with an observation, not memory |
| Disabling or retrying the flaky test | Hides real races and order dependencies | Measure rate, isolate the shared state or timing |
| Reading only the top of the stack trace | Library frames and wrapper exceptions mislead | Find the first own-code frame and the original cause |

## Stop Conditions and Escalation

Stop and change approach when:

- **3 refuted hypotheses in a row** or roughly an hour without narrowing the search space — step back, re-read the original report, and question your repro.
- You cannot reproduce after a deliberate effort — add targeted instrumentation in the failing environment and wait for the next occurrence instead of guessing.
- The cause is in code you don't own (third-party library, platform, another team's service) — produce a minimal repro and report upstream; apply a clearly marked, tracked workaround if needed.
- The fix requires a design change, data migration, or touches security/payments/data integrity — escalate to the user/owner with the hypothesis log before changing anything.
- Production impact is ongoing — mitigate first (roll back, feature-flag off), then debug calmly.

When escalating, hand over: symptom, repro command, environment, hypothesis log, what was ruled out, and the current best lead.

## Checklist

- [ ] Exact failure captured (error, trace, inputs, versions, environment)
- [ ] Reliable, minimal, automated reproduction exists (or flake rate measured)
- [ ] Search space narrowed by bisection (commit, input, or code path)
- [ ] Hypotheses written down and tested one variable at a time
- [ ] Bug can be turned on and off by controlling the suspected cause
- [ ] Fix addresses the root cause, not the symptom
- [ ] Regression test failed before the fix and passes after
- [ ] Full suite passes; sibling occurrences checked
- [ ] Temporary debug code removed; root cause recorded in commit/PR
