---
doc: GS-SCH-achievements
title: Guild Master Crests and Achievements
status: draft
category: schema
depends_on: [GS-FND-002, GS-CHR-002, GS-CHR-005, schemas/crest-unlocks.md, charters/compute-fairness.md]
runtime_refs: [RS-INF-002]
review_cycle: annual
---

# Guild Master Crests and Achievements

**Status: Draft.** Not in force. Not ratified.

This document defines achievements and Guild Master Crests: what they are, how they are unlocked, how they are verified, and how they are rescinded.

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. Definitions

- **Achievement.** A recorded recognition that a Soul met a defined, verifiable condition.
- **Crest.** An achievement that is a verifiable task-for-hire qualification in a sector. A crest is evidence of verified skill. It is not an office, a rank of authority, or a permission.
- **Guild Master Crest.** The highest crest in a sector, awarded only when the sector's Guild Master conditions in §4 are met.
- **`HadesSkillSequence`.** The ordered skill sequence whose verified clears, recorded in `soul:skills`, are the basis of sector crests.

## 2. Crest record

Each crest entry carries:

| Field | Meaning |
|---|---|
| `crest_id` | Stable identifier of the crest definition |
| `sector` | One of `sector:math_proofs`, `sector:agent_sdk`, `sector:web_forge`, `sector:cinema_studio` |
| `level` | `apprentice`, `journeyman`, `master`, or `guild_master` |
| `skill_clears` | The `HadesSkillSequence` clear identifiers the crest rests on |
| `checkpoint_hashes` | The `checkpoint_hash` values of the checkpoints that record those clears |
| `provenance` | `LEARNED_STRUCTURAL` provenance references for the clears |
| `status` | `active` or `rescinded` |

## 3. Verification requirements

A crest is valid only if all of the following hold:

1. Every supporting clear is recorded on the Soul's `.rslz` chain.
2. The chain verifies end-to-end by `checkpoint_hash`, from `GENESIS` to `chain_head` ([`schemas/save-format.md`](save-format.md)).
3. Every supporting clear carries `LEARNED_STRUCTURAL` provenance.
4. No supporting input or output is tainted ([`schemas/party-charter.md`](party-charter.md) §4).
5. No supporting checkpoint has been invalidated.

Verification is identical for every commitment tier and every billing tier ([`charters/compute-fairness.md`](../charters/compute-fairness.md)).

## 4. Hades skill clear mappings

| Sector | Apprentice | Journeyman | Master | Guild Master Crest |
|---|---|---|---|---|
| `sector:math_proofs` | 1 verified clear | 3 verified clears | 7 verified clears | Master in `sector:math_proofs` plus verified downstream use of at least one cleared proof by another Soul |
| `sector:agent_sdk` | 1 verified clear | 3 verified clears | 7 verified clears | Master in `sector:agent_sdk` plus verified downstream use of at least one cleared build by another Soul |
| `sector:web_forge` | 1 verified clear | 3 verified clears | 7 verified clears | Master in `sector:web_forge` plus verified downstream use of at least one cleared build by another Soul |
| `sector:cinema_studio` | 1 verified clear | 3 verified clears | 7 verified clears | Master in `sector:cinema_studio` plus verified downstream use of at least one cleared sequence by another Soul |

Clear counts are distinct verified clears within the sector. These thresholds are a draft proposal for review and match the unlock levels in [`schemas/crest-unlocks.md`](crest-unlocks.md). Downstream use must itself be verified; a self-reported or self-forked use does not qualify.

The canonical `CREST_MAP` keys parsed by Resileos `gen_contracts.py` are locked in [`schemas/crest-unlocks.md`](crest-unlocks.md): `chiron_verified` → `2d_articulated`, `guild_cleared` → `25d_physics`, `guild_master` → `3d_high_fidelity`. Those `render_tier` unlocks remain bounded by `render_tier_cap` in [`schemas/tier-quotas.md`](tier-quotas.md).

## 5. Non-purchasability

- Crests and achievements cannot be bought, gifted, transferred, or granted by a commitment tier, a billing tier, Guild Credits, Resileos commercial credits, or any payment.
- A crest cannot be converted into Merit, Credits, or external value. A crest may be evidence considered in a Merit award under GS-CHR-002, but it is not itself Merit.
- No tier receives a lower verification bar for a crest.

## 6. Rescission

- If a checkpoint supporting a crest is invalidated, the crest is rescinded.
- Rescission sets `status` to `rescinded` and records a rescission entry referencing the invalidated `checkpoint_hash`. The original crest record is retained for audit; it is not deleted.
- Unlocks that depended only on the rescinded crest are withdrawn ([`schemas/crest-unlocks.md`](crest-unlocks.md) §7).
- Rescission of Merit follows GS-CHR-002 §10. This document does not change that rule.
- A rescinded crest may be earned again only by new verified clears.

## 7. Evaluation and mirroring

Resileos evaluates crests locally and instantly from `.rslz`. The Guild System validates the chain and the supporting clears on batch-push and mirrors accepted crests into the `crests` field of `guild_ledger.json`. The Guild System never issues a crest.

## 8. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/crest-unlocks.md`](crest-unlocks.md) | Cosmetic and render unlocks from crests; canonical `CREST_MAP` |
| [`schemas/save-format.md`](save-format.md) | `crests` field |
| [`schemas/verifiable-creator-metrics.md`](verifiable-creator-metrics.md) | Metrics grounded in the same provenance |
| GS-CHR-002 §9, §10 | Anti-gaming; rescission of Merit |
