---
doc: GS-CHR-compute-fairness
title: Compute Fairness — Zero Pay-to-Win on Truth
status: draft
category: charter
depends_on: [GS-FND-002, GS-CHR-002, GS-CHR-003, schemas/tier-quotas.md]
review_cycle: annual
---

# Compute Fairness — Zero Pay-to-Win on Truth

**Status: Draft.** Not in force. Not ratified.

This charter formalizes the invariant that **truth and verification are identical across all tiers**.

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. The invariant

**Zero pay-to-win on truth.** The following are **100% identical** for `Visitor`, `Companion`, `Specialist`, and `Architect`, and for every commercial billing tier:

1. **`LEARNED_STRUCTURAL` promotion** — the conditions, evidence, and thresholds for promoting knowledge to `LEARNED_STRUCTURAL`.
2. **`conflicts_with_core_facts()`** — the conflict check and its outcome for the same inputs.
3. **`checkpoint_hash` verification** — the chain check, including the chain-break detection in [`schemas/save-format.md`](../schemas/save-format.md).

The same identity applies to crest verification, metric counting, and rescission.

## 2. What higher tiers buy

Higher commitment tiers buy **parallelism, dimensionality, and throughput only**, as quantified in [`schemas/tier-quotas.md`](../schemas/tier-quotas.md):

- `state_steps`
- `hdrift_escalations`
- `max_souls`
- `max_party`
- `max_worlds`
- `render_tier_cap`
- `obol_slots`

## 3. What no tier buys

No tier, payment, Guild Credit balance, Resileos commercial credit, compute step rebate, crest, or cosmetic unlock may buy:

- verification leniency of any kind;
- priority or preference in deciding what is true;
- a Merit multiplier or any change to how Merit is awarded;
- additional reviewer weight;
- acceptance of a chain that does not verify end-to-end;
- promotion of tainted or unverified material to `LEARNED_STRUCTURAL`.

## 4. Separation of units

Merit is non-purchasable and non-transferable. Guild Credits are internal, burn-on-use, and non-convertible to Merit or external value (GS-FND-002 §3, Article II; GS-CHR-003). Resileos commercial credits and billing tiers are commercial entitlements to utilization. None of these can be exchanged for a different truth or verification outcome.

## 5. Enforcement

- A runtime configuration that makes any check in §1 depend on tier, payment, or balance is non-conforming.
- Verification failures are reported the same way at every tier.
- Exhausting a quota pauses utilization. It never changes a verification result.

## 6. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/tier-quotas.md`](../schemas/tier-quotas.md) | Tier quotas limited to utilization |
| [`schemas/step-costs.md`](../schemas/step-costs.md) | Costs identical across tiers |
| [`schemas/crest-unlocks.md`](../schemas/crest-unlocks.md) | Unlocks never alter truth |
| [`schemas/verifiable-creator-metrics.md`](../schemas/verifiable-creator-metrics.md) | Rebates never alter verification |
| GS-FND-002 Article II | Non-convertible Credits |
| GS-CHR-002 | Merit awarded on verification |
