---
doc: GS-SCH-step-costs
title: State Step Costs
status: draft
category: schema
depends_on: [GS-FND-002, schemas/tier-quotas.md, charters/compute-fairness.md]
runtime_refs: [commitment.py, compute_gate.py]
review_cycle: annual
---

# State Step Costs

**Status: Draft.** Not in force. Not ratified.

This document defines `STEP_COSTS`: the number of state steps each operation deducts from the tier's `state_steps` budget in [`schemas/tier-quotas.md`](tier-quotas.md).

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. `STEP_COSTS` table

| Operation | Cost (state steps) |
|---|---|
| `chat_turn` | 1 |
| `dream_cycle` | 5 |
| `render_2d` | 1 |
| `render_25d` | 3 |
| `render_3d` | 5 |
| `cinema_sequence` | 20 |
| `procedural_world` | 50 |
| `party_step` | 2 |
| `clay_build` | 100 |

This table is the single source of truth for operation costs. Resileos's `commitment.py` and `compute_gate.py` reference these values. A runtime value that disagrees with this table is non-conforming.

## 2. Accounting semantics

- A state step is a unit of compute utilization. It is **not** Merit, **not** a Guild Credit, and **not** a Resileos commercial credit.
- Deducting state steps never awards, reduces, or converts Merit. Granting or burning Guild Credits never changes `STEP_COSTS` (GS-FND-002 Article II; GS-CHR-003).
- Costs are identical across all commitment tiers. A higher tier has a larger `state_steps` budget; it does not get a cheaper cost per operation.
- An operation not listed in §1 has no defined cost. A runtime must not invent a cost for it; the operation is refused until this document defines one.

## 3. Deterministic deduction rules

1. **Fixed cost.** The cost of an operation is exactly the value in §1. It does not vary with tier, payment, account age, or prior usage.
2. **Admission before execution.** `compute_gate.py` admits an operation only if the remaining `state_steps` budget is greater than or equal to the operation's cost. Otherwise the operation is refused before it runs, and nothing is deducted.
3. **Deduct on admission.** The cost is deducted once, when the operation is admitted. A refused operation deducts nothing.
4. **Integer arithmetic.** Costs and budgets are non-negative integers. No fractional steps.
5. **No negative balance.** The remaining budget never goes below zero.
6. **Render caps first.** A render operation above the tier's `render_tier_cap` ([`schemas/tier-quotas.md`](tier-quotas.md)) is refused regardless of remaining budget.
7. **Party steps.** Each step of a party is charged `party_step` (2). Party size is bounded by `max_party` ([`schemas/party-charter.md`](party-charter.md)).
8. **Verification is not priced.** Chain validation, `checkpoint_hash` verification, `conflicts_with_core_facts()`, and `LEARNED_STRUCTURAL` promotion checks are not operations in §1 and are never gated, skipped, or weakened because of a step budget. Exhausting `state_steps` pauses further utilization; it does not change any verification outcome.

## 4. Relationship to the Guild mirror

Step accounting happens in the Resileos runtime. The Guild System does not meter steps and does not generate usage records. When a batch-push arrives, the Guild System validates the `checkpoint_hash` chain and mirrors accepted state; it does not recompute or adjust step balances, and a step balance never influences whether a chain is accepted.

## 5. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/tier-quotas.md`](tier-quotas.md) | `state_steps` budget and `render_tier_cap` per tier |
| [`charters/compute-fairness.md`](../charters/compute-fairness.md) | Costs and budgets never affect truth or verification |
| [`schemas/party-charter.md`](party-charter.md) | Party bounds |
| [`schemas/verifiable-creator-metrics.md`](verifiable-creator-metrics.md) | Compute step rebates, kept separate from Merit |
| GS-CHR-003 | Guild Credits, separate from state steps |
