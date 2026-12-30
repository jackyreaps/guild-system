---
doc: RS-INF-002-guild-ledger
title: guild_ledger.json Data Contract
status: draft
category: operations
depends_on: [GS-FND-002, GS-CHR-002, GS-REF-003, schemas/save-format.md, schemas/verifiable-creator-metrics.md, schemas/achievements.md]
runtime_refs: [RS-INF-002, compute_gate.py, party_orchestrator.py]
review_cycle: annual
---

# `guild_ledger.json` Data Contract

**Status: Draft.** Not in force. Not ratified.

This document specifies the `guild_ledger.json` data contract read by Resileos's `compute_gate.py` and `party_orchestrator.py`. It fulfils the Guild-side ledger contract for mirrored Soul state.

**Relationship to RS-INF-002.** RS-INF-002, the Guild Ledger Schema on Resileos `main` (`docs/320-titanos/ledger-schema.md`), defines `guild_ledger.json` as authoritative Merit and Credits balances keyed by `<guild_id>:<moniker>`. This document adds the mirrored Soul-state contract (`soul_id`, `chain_head`, `crests`, `metrics`). It does not change the Merit and Credits rules of RS-INF-002, GS-FND-002, or GS-CHR-002. How the two shapes are stored together is an open point for review before ratification.

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. Top-level fields

Each mirrored Soul record contains:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema_version` | string | yes | Version of this contract. This draft is `"1.0-draft"`. |
| `soul_id` | string | yes | The Soul the record belongs to. |
| `chain_head` | string | yes | `checkpoint_hash` of the last accepted entry of the Soul's verified chain, or `"GENESIS"` if no entry has been accepted. |
| `crests` | array | yes | Accepted crest records ([`schemas/achievements.md`](../schemas/achievements.md) §2). Empty array if none. |
| `metrics` | object | yes | `VerifiableCreatorMetrics` with exactly `verified_quest_clears`, `fork_remix_count`, `structural_integrity_score` ([`schemas/verifiable-creator-metrics.md`](../schemas/verifiable-creator-metrics.md)). |
| `sync` | object | yes | Sync metadata: `last_sync_at` (time of last accepted batch-push), `last_dream_cycle` (dream-cycle count at that push), `accepted_entries` (count of accepted chain entries). |

Unknown top-level fields are rejected by validation in this draft.

## 2. Validation invariants

1. **Continuity.** The chain verifies from index 0 as specified in "Chain break during sync" below: each entry's `prev_hash` equals the previous entry's `hash` (or `"GENESIS"`), and each entry's recomputed hash equals its stored `hash`.
2. **Append-only.** A batch-push may only extend the mirrored chain. It may not replace, reorder, or modify an already accepted entry.
3. **Head agreement.** The pushed `chain_head` must equal the `hash` of the last entry of the verified chain.
4. **No forked heads.** A push whose chain diverges from the mirrored chain at or before the mirrored `chain_head` is rejected. Recovery forks are represented as a new chain that starts from the last valid hash and are accepted only with the recovery recorded; the superseded segment stays quarantined locally and is never mirrored as valid.
5. **No unverified content.** `new_crests` and `metrics` must be supported by the verified chain. Self-reported values are rejected.
6. **Fail closed.** Any failed invariant rejects the whole payload. Partial acceptance is not allowed.

## 3. Read-only contract for runtime readers

- `compute_gate.py` and `party_orchestrator.py` **read** `guild_ledger.json`. They do not write it.
- `compute_gate.py` may read tier and quota state to admit operations ([`schemas/tier-quotas.md`](../schemas/tier-quotas.md), [`schemas/step-costs.md`](../schemas/step-costs.md)). It never treats a ledger value as permission to relax verification.
- `party_orchestrator.py` may read `soul_id`, `crests`, and `metrics` to coordinate a party within [`schemas/party-charter.md`](../schemas/party-charter.md). Reading another Soul's record does not grant that Soul's permissions.
- Only the Guild System's validation path updates the mirror, and only after a batch-push verifies.

## 4. Batch-push sync protocol

1. Resileos writes locally to `.rslz` and evaluates crests locally.
2. Every 5 dream cycles or on session end, Resileos sends `{soul_id, chain_head, new_lessons, new_crests, metrics}`.
3. The Guild System verifies the chain and the invariants in §2.
4. On success, the Guild System mirrors the accepted `chain_head`, `crests`, and `metrics`, and updates `sync`.
5. On failure, the Guild System rejects the payload with `409 chain_invalid` and makes no state change.

The protocol is idempotent: re-pushing an already accepted head changes nothing.

## Chain break during sync

A **chain break** is any failure of the verification below. A broken chain is a pause, not a loss.

### Detection (identical on Resileos and Guild System)

Both sides verify the chain the same way, walking from index 0:

1. `expected_prev = chain[i-1]["hash"] if i > 0 else "GENESIS"`
2. Verify `entry["prev_hash"] == expected_prev`.
3. Verify `recompute(entry) == entry["hash"]`.

Any mismatch fails verification. Neither side may use a weaker check, skip an entry, or accept a chain that verifies only in part. The check is identical across all tiers ([`charters/compute-fairness.md`](../charters/compute-fairness.md)).

### Layer behavior on chain break

| Layer | Behavior |
|---|---|
| Local (`.rslz`) | The dream cycle pauses. No new checkpoints are appended. |
| Sync push | The Guild rejects the payload with `409 chain_invalid`. |
| Guild mirror | No state change. The last valid mirror stays intact. |
| User surface | Shows "sync pending", not "error", because the condition is recoverable. |

### Recovery (ordered options)

1. **Fork.** Start a new chain from the last valid hash (`prev_hash` = last valid entry). Move the broken segment to `.rslz/quarantine/`. The segment is quarantined, not deleted ([`schemas/log-retention.md`](../schemas/log-retention.md)).
2. **Re-derive.** For a single-entry break (for example, disk corruption on one JSON line), recompute the entry hash from `data` + `prev_hash`. If it matches the stored hash, the break was a transient read error and the chain may be re-read. If it does not match, the entry is tampered or corrupted; use Fork.
3. **Manual.** The user deletes the corrupted `.rslz` and restores from the last known-good backup. The chain restarts from `GENESIS`.

Options are tried in this order unless the break is known to be a single-entry read failure, in which case Re-derive is attempted first.

### Mid-write atomicity invariant

`.rslz` is never written in place. A write goes to a `.tmp` file, is flushed with `fsync`, and is then installed by atomic rename (`os.replace`). A crash mid-write therefore leaves either the previous complete file or the new complete file, never a partial one.

### Core invariant

A broken chain is a pause, not a loss. The Guild never accepts a chain that does not verify end-to-end. `.rslz` remains the source of truth; the Guild is a mirror.

## Cross-references

| Document | Relationship |
|---|---|
| [`schemas/save-format.md`](../schemas/save-format.md) | Save format and batch-push payload |
| [`schemas/log-retention.md`](../schemas/log-retention.md) | Retention, quarantine, tombstones |
| [`schemas/verifiable-creator-metrics.md`](../schemas/verifiable-creator-metrics.md) | `metrics` |
| [`schemas/achievements.md`](../schemas/achievements.md) | `crests` |
| GS-REF-003 §2 | `guild_ledger.json` as the runtime surface for Merit and Credits balances |
| RS-INF-002 | Resileos Guild Ledger Schema |
