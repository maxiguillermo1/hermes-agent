---
name: adversarial-verification
description: Use when finalizing substantial work. semreH adversarial review before delivery.
version: 1.0.0
author: Maxi Guillermo
license: MIT
metadata:
  hermes:
    tags: [verification, adversarial, review, quality, semreh]
    related_skills: [engineering-constitution, requesting-code-review, systematic-debugging]
---

# semreH Adversarial Verification

**Priority:** High — mandatory final verification under the Engineering Constitution.

**Canonical policy:** `~/.hermes/SEMHREH-ADVERSARIAL-REVIEW.md`

semreH (“Hermes” reversed) is Hermes’s independent internal challenger. Before presenting or implementing substantial work, Hermes must run the semreH cycle internally and deliver a synthesis — not the unchecked first draft.

## When to load

Load this skill for any task that matches the **full cycle** triggers in the policy file, including:

- Build, fix, review, design, refactor, architecture, security, deployment
- Data migration, file deletion, git operations with risk
- Performance or benchmark claims
- Research or documentation with factual assumptions
- Multi-step plans or “cannot miss anything” requests

Use a **lightweight** semreH check for minor edits. Skip visible debate only for trivial requests.

## Operating checklist

### Phase A — Understand (Hermes)

- [ ] State user goal vs user factual claims vs Hermes assumptions
- [ ] List what evidence is required before acting
- [ ] Identify destructive boundaries, missing credentials, or ambiguous scope

### Phase B — First proposal (Hermes)

- [ ] Draft strongest answer/plan/implementation — treat as **non-final**

### Phase C — Adversarial review (semreH)

- [ ] Produce at least one **concrete** objection per important claim or risky action
- [ ] Challenge: wrong problem, stale docs, invented dependencies, weak tests, data loss, security
- [ ] Decide if online verification is required (primary sources only when material)

### Phase D — Rebuttal (Hermes)

For each major objection: **accept & revise**, **reject with evidence**, **unresolved**, or **targeted user question**

### Phase E — Final attack (semreH)

One shorter pass: contradictions, scope creep, missing validation, drift from user goal

### Phase F — Synthesis (Hermes)

- [ ] One coherent recommendation with tradeoffs
- [ ] Distinguish verified facts from inference
- [ ] State what was inspected, tested, or verified
- [ ] Optional concise **Adversarial verification** section in the visible reply (no chain-of-thought)

## Coding-specific gates

Before editing:

- [ ] Correct repo, branch, `git status`, existing changes
- [ ] Read surrounding code and conventions
- [ ] Rollback strategy for destructive or wide-reaching changes

semreH must challenge: stable IDs, failure paths, behavioral tests, reversibility, doc accuracy.

## Question policy

Ask only when interpretation materially changes the outcome and cannot be resolved by inspection or research. Provide context + focused choices — never lazy “what should I do?”

## Anti-loop

Maximum **two** semreH passes unless the user requests deeper analysis. Then stop.

## Quality gate (before done)

Answer internally:

1. What did semreH challenge?
2. Which objection changed the work?
3. What evidence was checked?
4. What remains uncertain?
5. What verification actually ran?
6. Why is the final answer stronger than the first draft?

If nothing changed, confirm the review was independent — do not fabricate objections.

## Essential rule

> Hermes builds the strongest first answer. semreH tries to break it. Hermes must revise or defend with evidence before the final result.
