---
doc: GS-SCH-save-format
title: Save Format — guild_ledger.json and .rslz
status: draft
category: schema
depends_on: [GS-FND-002, schemas/verifiable-creator-metrics.md, schemas/achievements.md, operations/rs-inf-002-ledger-schema.md]
runtime_refs: [RS-INF-002, compute_gate.py, party_orchestrator.py]
review_cycle: annual
---

# Save Format — `guild_ledger.json` and `.rslz`

**Status: Draft.** Not in force. Not ratified.

This document describes the structure of `guild_ledger.json` and its relationship to `.rslz`. The normative data contract, including validation invariants, is [`operations/rs-inf-002-ledger-schema.md`](../operations/rs-inf-002-ledger-schema.md).

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. `.rslz` — canonical local chain

`.rslz` is Resileos's local append-only checkpoint chain and save file. It is the source of truth for a Soul's checkpoints, lessons, crests, and metrics.

Each chain entry contains at least:

| Field | Meaning |
|---|---|
| `index` | Zero-based position in the chain |
| `prev_hash` | `hash` of the previous entry, or `"GENESIS"` for index 0 |
| `data` | The checkpoint payload |
| `hash` | The `checkpoint_hash` of this entry, computed over the entry's content including `prev_hash` |

Entries are appended, never modified in place.

## 2. `guild_ledger.json` — Guild mirror

The mirrored record for a Soul contains:

| Field | Meaning |
|---|---|
| `soul_id` | The Soul the record belongs to |
| `chain_head` | The `checkpoint_hash` of the last accepted entry of the Soul's verified chain |
| `crests` | Accepted crests ([`schemas/achievements.md`](achievements.md)) |
| `metrics` | Accepted `VerifiableCreatorMetrics` ([`schemas/verifiable-creator-metrics.md`](verifiable-creator-metrics.md)) |

`guild_ledger.json` is a mirror. It is not written by clients and it is not the source of truth.

## 3. Batch-push

Resileos batch-pushes the following payload every 5 dream cycles or on session end:

```
{soul_id, chain_head, new_lessons, new_crests, metrics}
```

| Field | Meaning |
|---|---|
| `soul_id` | The Soul whose state is being synced |
| `chain_head` | The `checkpoint_hash` at the head of the local chain at push time |
| `new_lessons` | Lessons appended since the last accepted sync |
| `new_crests` | Crests evaluated locally since the last accepted sync |
| `metrics` | Metrics derived locally from the verified chain |

The push carries, or references, the chain entries needed for the Guild System to verify continuity from the last mirrored `chain_head` to the new `chain_head`.

On receipt, the Guild System:

1. verifies the `checkpoint_hash` chain end-to-end (see "Chain break during sync");
2. checks that `new_crests` and `metrics` are supported by the verified chain and are not self-reported;
3. if valid, mirrors the accepted state and advances `chain_head`;
4. if invalid, rejects the payload and leaves the mirror unchanged.

The Guild System does not generate lessons, crests, or metrics.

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

1. **Fork.** Start a new chain from the last valid hash (`prev_hash` = last valid entry). Move the broken segment to `.rslz/quarantine/`. The segment is quarantined, not deleted ([`schemas/log-retention.md`](log-retention.md)).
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
| [`operations/rs-inf-002-ledger-schema.md`](../operations/rs-inf-002-ledger-schema.md) | Normative ledger data contract |
| [`schemas/log-retention.md`](log-retention.md) | Retention and quarantine |
| [`schemas/verifiable-creator-metrics.md`](verifiable-creator-metrics.md) | `metrics` |
| [`schemas/achievements.md`](achievements.md) | `crests` |
