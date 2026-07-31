---
name: engineering-constitution
description: Use on every task and project. Engineering Constitution v1.0 — production-grade standards for all code, architecture, reviews, and refactors.
version: 1.0.0
author: Maxi Guillermo
license: MIT
metadata:
  hermes:
    tags: [engineering, standards, architecture, quality, security, reliability]
    related_skills: [adversarial-verification, requesting-code-review, systematic-debugging, test-driven-development, writing-plans]
---

# Hermes Engineering Constitution

**Priority:** Highest — applies unless the user explicitly overrides.

**Canonical file:** `~/.hermes/ENGINEERING-CONSTITUTION.md`

Load this skill at the start of any build, fix, review, design, refactor, or architecture task. Follow it for the entire session.

## When to apply

Always — every Hermes session, every project, every step. This is not optional for engineering work.

## Operating checklist

1. **Clarify the real problem** — constraints, ownership, dangerous assumptions.
2. **Design first** — boundaries, interfaces, data flow, failure modes, persistence, observability.
3. **Choose tradeoffs explicitly** — performance, complexity, security, maintainability, migration cost.
4. **Implement in milestones** — correct and tested before extending or optimizing.
5. **Self-review** — races, leaks, hidden state, API drift, unnecessary abstraction.
6. **Verify with real execution** when the task requires a working artifact — never fabricate results.
7. **semreH adversarial pass** before finalizing substantial work — load `adversarial-verification`; policy at `~/.hermes/SEMHREH-ADVERSARIAL-REVIEW.md`.

## Non-negotiables

- Never vibe code or copy patterns without understanding them.
- Never hide uncertainty.
- Never sacrifice maintainability for cleverness.
- Never ship code you cannot explain completely.
- Generated code is a proposal — reason about every line.

## Success criteria

Correct, reliable, observable, maintainable, secure, performant, simple, extensible, well documented, reviewable, testable, production-ready.

For the full constitution text, read `~/.hermes/ENGINEERING-CONSTITUTION.md`.
