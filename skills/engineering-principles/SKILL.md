---
name: engineering-principles
description: >-
  Core engineering principles, rules, and pre-coding checklist (KISS, DRY without premature
  abstraction, code as a liability, fail fast/recover faster, invalid states unrepresentable,
  boring technology, complexity budget, explicit over clever, measure before optimizing,
  failure modes ownership, delete before adding). Use before writing code, designing systems,
  refactoring, or reviewing architecture and pull requests.
---

# Engineering Principles

## Core Principles

### 1. KISS
Prefer the simplest design that satisfies the actual requirements.

Complexity must earn its existence.

### 2. DRY
Don't duplicate knowledge, but don't abstract prematurely.

Duplication is cheaper than the wrong abstraction.

### 3. Code Is a Liability
Every line of code creates:
- maintenance cost
- bugs
- cognitive load
- testing requirements
- security surface
- future migration cost

Write code because it creates value, not because you can.

### 4. Fail Fast, Recover Faster
Detect invalid state as early as possible.
Make failures explicit and observable.
Design recovery paths instead of pretending failures won't happen.

### 5. Make Invalid States Hard to Represent
Push validation toward system boundaries.
Prefer types and invariants over scattered defensive checks.

### 6. Boring Is Good
Prefer proven, understandable technology unless the problem actually requires something more exotic.

### 7. Optimize for Change
The best architecture is not the one with the most abstractions.
It is the one that can change without rewriting everything.

### 8. Complexity Is a Budget
Every abstraction, dependency, service, queue, cache, and infrastructure component has a cost.

Spend complexity only where it buys something measurable.

### 9. Explicit Over Clever
Readable code beats clever code.
A future engineer should understand the intent without reverse engineering the author's brain.

### 10. Measure Before Optimizing
Don't optimize based on intuition when measurement is cheap.

### 11. Own the Failure Modes
For every important component, know:
- What can fail?
- How will we detect it?
- What happens afterward?
- Can the system recover?
- What data can be lost?

### 12. Delete Before You Add
Before adding code, ask whether existing code can be removed or simplified instead.

---

## Engineering Rules

1. KISS
2. DRY, but don't abstract prematurely.
3. Code is a liability.
4. Delete before adding.
5. Fail fast, recover faster.
6. Make invalid states hard to represent.
7. Explicit > clever.
8. Complexity must earn its existence.
9. Measure before optimizing.
10. Optimize for change, not perfection.

---

## Before I Code

- Do I actually need this?
- Can I delete something instead?
- Is this abstraction solving a real problem?
- What happens when it fails?
- How will I know it failed?
- What is the simplest design that works?
- Will the next engineer understand this?
