---
doc: GS-SCH-verifiable-creator-metrics
title: Verifiable Creator Metrics
status: draft
category: schema
depends_on: [GS-FND-002, GS-CHR-002, GS-CHR-003, GS-OPS-011, charters/compute-fairness.md]
runtime_refs: [RS-INF-002]
review_cycle: annual
---

# Verifiable Creator Metrics

**Status: Draft.** Not in force. Not ratified.

This document locks the `VerifiableCreatorMetrics` record to exactly three fields and defines their types, semantics, anti-gaming rules, and writer rules.

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. Locked fields

| Field | Type | Bounds | Semantics |
|---|---|---|---|
| `verified_quest_clears` | integer | ≥ 0 | Number of distinct quest clears by this Soul whose `checkpoint_hash` chain verifies end-to-end. |
| `fork_remix_count` | integer | ≥ 0 | Number of distinct verified forks or remixes, by other Souls, of artifacts this Soul created. |
| `structural_integrity_score` | number | 0.0 ≤ score ≤ 1.0 | Fraction of this Soul's synced checkpoints that verify against the `checkpoint_hash` chain and carry valid `LEARNED_STRUCTURAL` provenance, as computed by the verifying runtime. |

No other field is part of `VerifiableCreatorMetrics`. Adding, renaming, or removing a field is a breaking change and requires a new schema version.

A Soul with no synced checkpoints has `verified_quest_clears = 0`, `fork_remix_count = 0`, and `structural_integrity_score = 0.0`. An undefined score is never reported as a passing score.

## 2. Writer rules

1. **Only the Resileos runtime writes metrics**, locally, into `.rslz`. It derives them from the checkpoint chain; it does not accept them from a client.
2. **Metrics are never self-reported.** A value supplied by a client, a UI, a creator, or a third-party service is not a metric. If a batch-push carries metrics that do not match what the verified chain supports, the Guild System rejects the payload.
3. **Batch-push.** Resileos includes `metrics` in the batch-push `{soul_id, chain_head, new_lessons, new_crests, metrics}`, sent every 5 dream cycles or on session end.
4. **Guild System validates and mirrors.** It checks the `checkpoint_hash` provenance of the pushed metrics and mirrors the accepted values into `guild_ledger.json`. It does not originate, estimate, or edit metrics.
5. **Recomputation.** Any verifier may recompute the three fields from the verified chain. A mirrored value that cannot be recomputed is invalid.

## 3. Anti-gaming and deduplication

- **Distinctness.** A quest clear counts once per `(soul_id, quest_id, checkpoint_hash)`. Replaying, re-syncing, or re-pushing the same clear does not increase `verified_quest_clears`.
- **Verified only.** A clear counts only if its checkpoint is on a chain that verifies end-to-end and the clear is grounded in `LEARNED_STRUCTURAL` provenance. Unverified, scaffolded, or tainted results do not count (see [`schemas/party-charter.md`](party-charter.md) on taint).
- **Self-forks excluded.** A fork or remix by the same Soul, or by another Soul controlled by the same operator, does not increase `fork_remix_count`. Repeated forks of the same artifact by the same Soul count once.
- **Forks must verify.** A fork counts only if the fork's own chain verifies and records its origin.
- **Invalidated checkpoints.** When a checkpoint is invalidated, every metric derived from it is recomputed downward. The reduction is recorded; history is not silently rewritten.
- **No tier effect.** Commitment tier, billing tier, and payment never change how a metric is counted.

## 4. Attribution on forks

- A fork or remix keeps a reference to the origin artifact and its creator's `soul_id`. Forking does not transfer authorship.
- The original creator's `fork_remix_count` is credited for a verified fork by another Soul. The forking Soul is credited only for its own verified work on the fork.
- Removing or rewriting origin attribution invalidates the fork for metric purposes.

## 5. Bridge to merit credits and compute step rebates

Creator telemetry may inform two separate downstream effects. They must not be merged.

| Effect | What it is | What it is not |
|---|---|---|
| Merit | A permanent, non-transferable, non-purchasable record of verified contribution (GS-FND-002 §3, GS-CHR-002). Metrics may be evidence a reviewer considers; they are not themselves Merit and are not converted into Merit. | Not spendable, not purchasable, not a rebate. |
| Compute step rebate | A utilization allowance, denominated in state steps ([`schemas/step-costs.md`](step-costs.md)), that may be granted for verified creator activity on `CostumeStylePack` and `world:game` shards. | Not Merit, not a Guild Credit balance that can be converted, and never a change to verification. |

Rules:

1. A compute step rebate increases available utilization only. It never changes `LEARNED_STRUCTURAL` promotion, `conflicts_with_core_facts()`, `checkpoint_hash` verification, crest validity, or reviewer weight ([`charters/compute-fairness.md`](../charters/compute-fairness.md)).
2. A rebate is not convertible to Merit, to Guild Credits, to Resileos commercial credits, or to external value (GS-FND-002 Article II; GS-OPS-010).
3. Guild Credits remain a separate internal accounting unit, burn-on-use and non-convertible (GS-CHR-003, GS-OPS-011).
4. A rebate is granted only from metrics that the Guild System has validated against the `checkpoint_hash` chain.
5. Rebate rates are not fixed by this draft. Until they are published, no runtime may grant a rebate on the basis of these metrics.

## 6. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/save-format.md`](save-format.md) | `metrics` field of `guild_ledger.json` |
| [`operations/rs-inf-002-ledger-schema.md`](../operations/rs-inf-002-ledger-schema.md) | Ledger data contract |
| [`schemas/achievements.md`](achievements.md) | Crests grounded in the same provenance |
| GS-CHR-002 | Merit protocol; award on verification |
| GS-OPS-011 | Merit and credit are different records |
