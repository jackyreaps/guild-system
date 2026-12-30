---
doc: GS-SCH-tier-quotas
title: Commitment Tier Utilization Quotas
status: draft
category: schema
depends_on: [GS-FND-002, GS-CHR-002, GS-CHR-003, GS-REF-003]
runtime_refs: [RS-INF-002, commitment.py]
review_cycle: annual
---

# Commitment Tier Utilization Quotas

**Status: Draft.** Not in force. Not ratified.

This document defines the four commitment tiers — `Visitor`, `Companion`, `Specialist`, `Architect` — and the utilization quotas attached to each.

**Single source of truth.** This document is the single source of truth for the commitment-tier quota table. Resileos's `commitment.py` imports these values from here. A runtime copy, constant, or environment override that disagrees with this table is non-conforming; the runtime adapts to the policy, not the reverse (GS-REF-003 §5).

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. Quota table

| Field | Visitor | Companion | Specialist | Architect |
|---|---|---|---|---|
| `state_steps` | 50 | 500 | 5,000 | 50,000 |
| `hdrift_escalations` | 0 | 1 | 5 | 20 |
| `max_souls` | 1 | 3 | 10 | 50 |
| `max_party` | 1 | 1 | 4 | 16 |
| `max_worlds` | 0 | 1 | 5 | 50 |
| `render_tier_cap` | `2d_articulated` | `25d_physics` | `3d_high_fidelity` | `3d_high_fidelity` |
| `obol_slots` | 0 | 2 | 10 | 50 |

Canonical tier identifiers are the uppercase forms `VISITOR`, `COMPANION`, `SPECIALIST`, `ARCHITECT`. The display names above are equivalent.

## 2. Field semantics

| Field | Meaning |
|---|---|
| `state_steps` | Budget of state steps available to the tier. Each operation deducts the cost listed in [`schemas/step-costs.md`](step-costs.md). |
| `hdrift_escalations` | Number of drift escalations the tier may request. |
| `max_souls` | Maximum Souls the tier may hold. |
| `max_party` | Maximum Souls in one party, including the initiating Soul. Bounds [`schemas/party-charter.md`](party-charter.md). |
| `max_worlds` | Maximum worlds the tier may hold. `0` means no world may be held. |
| `render_tier_cap` | Highest render tier the commitment tier may use. Ordering: `2d_articulated` < `25d_physics` < `3d_high_fidelity`. |
| `obol_slots` | Number of obol slots available to the tier. |

The accounting period for `state_steps` and `hdrift_escalations` is not fixed by this draft. Until a later revision fixes it, a runtime must not infer a period from the commercial billing tiers.

## 3. Separation from commercial billing tiers

The commitment tiers are **not** the Resileos commercial billing tiers (`FREE`, `PLUS`, `PRO_API`, `ENTERPRISE`). The two ladders are separate:

- A commercial billing tier, a commercial credit purchase, or any payment never raises a commitment tier by itself, and never changes any value in §1.
- A commitment tier never grants commercial API access or billing entitlements.
- Neither ladder changes Merit. Merit is non-purchasable (GS-FND-002 §3, GS-CHR-002).

## 4. Zero pay-to-win on truth

Every quota in §1 governs **parallelism, dimensionality, and throughput only**. No quota changes:

- `LEARNED_STRUCTURAL` promotion,
- `conflicts_with_core_facts()`,
- `checkpoint_hash` verification,
- crest verification, reviewer weight, or merit awards.

These are identical for `Visitor`, `Companion`, `Specialist`, and `Architect`. See [`charters/compute-fairness.md`](../charters/compute-fairness.md).

A `render_tier_cap` limits presentation fidelity only. A lower render tier is verified by exactly the same rules as a higher one.

## 5. Change control

Any change to a value in §1 is a policy change in this repository and follows the amendment path of the document class it affects. Resileos must not change these values locally.

## 6. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/step-costs.md`](step-costs.md) | Cost of each operation deducted from `state_steps` |
| [`charters/compute-fairness.md`](../charters/compute-fairness.md) | Zero pay-to-win on truth and verification |
| [`schemas/party-charter.md`](party-charter.md) | Party size bounded by `max_party` |
| [`schemas/crest-unlocks.md`](crest-unlocks.md) | Render-tier unlocks bounded by `render_tier_cap` |
| GS-FND-002 §3, Article II | Merit and Credits definitions; non-conversion |
| GS-REF-003 | Runtime interface boundary |
