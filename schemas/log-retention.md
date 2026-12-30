---
doc: GS-SCH-log-retention
title: Log and Checkpoint Retention
status: draft
category: schema
depends_on: [GS-FND-002, GS-CHR-011, schemas/save-format.md, operations/rs-inf-002-ledger-schema.md]
runtime_refs: [RS-INF-002]
review_cycle: annual
---

# Log and Checkpoint Retention

**Status: Draft.** Not in force. Not ratified.

This document defines how long local logs, synced checkpoints, and verified crests are kept, what is purged, and what must never be purged without an audit record.

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. Retention summary

| Data | Location | Retention |
|---|---|---|
| Local ephemeral and operational logs (debug output, transient session logs, render scratch logs) | Local runtime | 7 days (`7d`), then purged |
| Synced checkpoints (`checkpoint_hash` chains) | `.rslz` and Guild mirror | Permanent |
| Verified crests | `.rslz` and Guild mirror | Permanent |
| Accepted metrics derived from synced checkpoints | Guild mirror | Permanent, recomputed on invalidation |
| Quarantined broken chain segments (`.rslz/quarantine/`) | Local runtime | Retained until the Soul's owner confirms recovery and an audit record of the break exists; never auto-purged by the 7-day rule |
| Rescission and audit tombstones | Guild mirror | Permanent |

## 2. Purge rules

### Purged at 7 days

- Local ephemeral and operational logs older than 7 days.
- Temporary `.tmp` files left by an interrupted atomic write, once the surviving complete `.rslz` has been verified.
- Cached render outputs that are not referenced by a checkpoint.

### Never purged by the 7-day rule

- Any entry in a `checkpoint_hash` chain that has been synced.
- Any verified crest.
- Any quarantined segment in `.rslz/quarantine/`.
- Any rescission record or tombstone.

### Removal only with rescission or tombstone

A synced checkpoint or verified crest is never deleted silently. If it must stop being treated as valid, it is **rescinded**: the record stays, its status changes, and a tombstone records the reason, the affected `checkpoint_hash`, and the time. Metrics and crests derived from it are recomputed ([`schemas/verifiable-creator-metrics.md`](verifiable-creator-metrics.md), [`schemas/achievements.md`](achievements.md) §6).

## 3. Quarantine

When a chain break is recovered by Fork ([`schemas/save-format.md`](save-format.md), "Chain break during sync"), the broken segment is moved to `.rslz/quarantine/`. It is quarantined, not deleted, so the break can be inspected. A quarantined segment:

- is never appended to, synced, or mirrored as valid;
- is never used to support a crest, metric, or Merit claim;
- is kept until recovery is confirmed and the break is recorded.

## 4. Privacy and erasure boundaries

- Merit and crests are recorded against a moniker or `soul_id`, never against a legal identity (GS-CHR-002 §11, GS-CHR-011).
- A lawful erasure request may remove personal data held in local operational logs and personal profile data.
- Erasure does not rewrite a synced `checkpoint_hash` chain, because altering an entry breaks verification for every later entry. Where personal data appears inside a chain, the remedy is rescission with a tombstone and removal of the personal payload from any non-chain store, not silent modification of the chain.
- Erasure never removes the audit record that a rescission happened.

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
| [`schemas/save-format.md`](save-format.md) | Chain structure and chain-break recovery |
| [`operations/rs-inf-002-ledger-schema.md`](../operations/rs-inf-002-ledger-schema.md) | Mirror contract |
| GS-CHR-011 | Identity and alias |
