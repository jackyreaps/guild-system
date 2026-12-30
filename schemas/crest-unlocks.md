---
doc: GS-SCH-crest-unlocks
title: Crest Unlocks — Costume and Render Tier
status: draft
category: schema
depends_on: [GS-FND-002, GS-CHR-002, schemas/tier-quotas.md, schemas/achievements.md, charters/compute-fairness.md]
runtime_refs: [RS-INF-002, gen_contracts.py, contracts.py]
review_cycle: annual
---

# Crest Unlocks — Costume and Render Tier

**Status: Draft.** Not in force. Not ratified.

This document maps verified `HadesSkillSequence` clears, recorded in `soul:skills`, to `CostumeStylePack` and `render_tier` unlocks across the four Chiron Academy sectors.

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. Sectors

| Sector | Domain |
|---|---|
| `sector:math_proofs` | Formal proofs and formalization |
| `sector:agent_sdk` | Agent and SDK construction |
| `sector:web_forge` | Web building |
| `sector:cinema_studio` | Cinema and sequence production |

## 2. What counts as a clear

A `HadesSkillSequence` clear counts toward an unlock only if:

1. it is recorded in `soul:skills` on the Soul's `.rslz` chain;
2. the chain verifies end-to-end by `checkpoint_hash`;
3. the clear is grounded in `LEARNED_STRUCTURAL` provenance and is not tainted ([`schemas/party-charter.md`](party-charter.md) §4);
4. it has not been rescinded because its checkpoint was invalidated.

Crest definitions and verification requirements are in [`schemas/achievements.md`](achievements.md).

## 3. Unlock mapping

Unlocks are per sector and cumulative: a higher level includes the lower levels of the same sector.

| Verified clears in one sector | `CostumeStylePack` unlock | `render_tier` unlock |
|---|---|---|
| 1 | Sector apprentice pack | `2d_articulated` |
| 3 | Sector journeyman pack | `25d_physics` |
| 7 | Sector master pack | `3d_high_fidelity` |
| Guild Master Crest in the sector ([`schemas/achievements.md`](achievements.md)) | Sector Guild Master pack | `3d_high_fidelity` |

The thresholds above are a draft proposal for review. They are not ratified.

### Canonical `CREST_MAP`

This table is the canonical `CREST_MAP` source parsed by Resileos's `gen_contracts.py`. After this table is locked, `gen_contracts.py` reads these keys and `render_tier` unlocks from this file. `contracts.py` must not keep a divergent local dict.

| `CREST_MAP` key | `render_tier` unlock |
|---|---|
| `chiron_verified` | `2d_articulated` |
| `guild_cleared` | `25d_physics` |
| `guild_master` | `3d_high_fidelity` |

The three keys and their unlocks are locked. A runtime copy that disagrees with this table is non-conforming.

A `CREST_MAP` `render_tier` unlock is still usable only up to the Soul's commitment-tier `render_tier_cap` in [`schemas/tier-quotas.md`](tier-quotas.md). The render-tier ladder is `2d_medallion` < `2d_articulated` < `25d_physics` < `3d_high_fidelity`. The effective render tier is the lower of the unlocked `CREST_MAP` tier and the `render_tier_cap`. A Visitor who holds `chiron_verified` keeps that crest, while the effective render tier stays at `2d_medallion` until Companion or higher. The cap never removes a crest, and a commitment tier never grants a `CREST_MAP` unlock that has not been earned. See §4.

## 4. Render-tier cap

A `render_tier` unlock, including each `CREST_MAP` unlock above, is usable only up to the Soul's commitment-tier `render_tier_cap` ([`schemas/tier-quotas.md`](tier-quotas.md)):

| Commitment tier | `render_tier_cap` |
|---|---|
| Visitor | `2d_medallion` |
| Companion | `25d_physics` |
| Specialist | `3d_high_fidelity` |
| Architect | `3d_high_fidelity` |

Render-tier ordering: `2d_medallion` < `2d_articulated` < `25d_physics` < `3d_high_fidelity`.

The effective render tier is the lower of the unlocked render tier and the `render_tier_cap`. An unlock above the cap is retained and becomes usable if the cap later allows it. The cap never removes a crest. A Visitor with `chiron_verified` therefore keeps the crest, and the effective render tier remains `2d_medallion` until the cap rises at Companion or higher.

Conversely, a commitment tier or payment never grants an unlock that has not been earned by verified clears.

## 5. Unlocks never alter truth or verification

`CostumeStylePack` unlocks are cosmetic. `render_tier` unlocks change presentation fidelity. Neither changes:

- `LEARNED_STRUCTURAL` promotion,
- `conflicts_with_core_facts()`,
- `checkpoint_hash` verification,
- crest verification, merit awards, or reviewer weight.

See [`charters/compute-fairness.md`](../charters/compute-fairness.md).

## 6. Evaluation and mirroring

- Resileos evaluates unlocks locally and instantly from `.rslz`.
- On batch-push (`{soul_id, chain_head, new_lessons, new_crests, metrics}`, every 5 dream cycles or on session end), the Guild System validates the `checkpoint_hash` chain and the clears behind each crest, then mirrors accepted crests into `guild_ledger.json`.
- The Guild System does not grant unlocks. A locally evaluated unlock that the Guild System cannot validate is not mirrored.

## 7. Rescission

If a checkpoint supporting a clear is invalidated, the clears and unlocks that depended on it are rescinded, and the rescission is recorded ([`schemas/achievements.md`](achievements.md) §6).

## 8. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/achievements.md`](achievements.md) | Crest definitions and unlock conditions |
| [`schemas/tier-quotas.md`](tier-quotas.md) | `render_tier_cap`; `CREST_MAP` unlocks remain capped |
| [`schemas/save-format.md`](save-format.md) | `crests` in `guild_ledger.json` |
| [`charters/compute-fairness.md`](../charters/compute-fairness.md) | Unlocks never affect truth |
