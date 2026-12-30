---
doc: GS-SCH-party-charter
title: Least-Privilege Multi-Soul Party Charter
status: draft
category: schema
depends_on: [GS-FND-002, GS-CHR-002, schemas/tier-quotas.md, charters/compute-fairness.md]
runtime_refs: [party_orchestrator.py]
review_cycle: annual
---

# Least-Privilege Multi-Soul Party Charter

**Status: Draft.** Not in force. Not ratified.

This document defines the rules for a party: two or more Souls coordinated by the Resileos party orchestrator (`party_orchestrator.py`) to work together.

## Architectural boundary

**Guild System validates; it does not generate.**

- **Resileos** writes locally to `.rslz`, the canonical append-only checkpoint chain and save file. It evaluates crests locally and instantly from `.rslz`, and batch-pushes `{soul_id, chain_head, new_lessons, new_crests, metrics}` every 5 dream cycles or on session end.
- **Guild System** validates the `checkpoint_hash` chain in each batch-push and mirrors the accepted result in the global ledger (`guild_ledger.json`). It never originates checkpoints, lessons, crests, or metrics, and it never edits `.rslz`.
- `.rslz` remains the source of truth. The Guild mirror is a validated copy. Where the two disagree, the verified `.rslz` chain governs and the mirror is not advanced.

## 1. Scope and bounds

- Party size, including the initiating Soul, must not exceed the initiating tier's `max_party` in [`schemas/tier-quotas.md`](tier-quotas.md): Visitor 1, Companion 1, Specialist 4, Architect 16.
- `party_orchestrator.py` reads this charter and the mirrored ledger ([`operations/rs-inf-002-ledger-schema.md`](../operations/rs-inf-002-ledger-schema.md)) as read-only inputs. It does not write crests, metrics, or ledger state.
- Each party step is charged `party_step` ([`schemas/step-costs.md`](step-costs.md)).

## 2. Each Soul keeps its own narrow charter

- Every Soul acts only within the charter and capabilities granted to it individually.
- Joining a party never widens a Soul's charter. A Soul in a party has exactly the permissions it had alone, or fewer.
- A party has no charter of its own that could exceed the intersection of its members' charters for any shared action.
- Leaving a party restores nothing and removes nothing; the Soul's own charter was never changed.

## 3. Zero cross-Soul permission grants

- Capabilities are scoped strictly per Soul.
- The orchestrator cannot delegate Soul A's permissions, tools, credentials, or authority to Soul B.
- A Soul cannot lend, pool, or inherit another Soul's permissions by being in the same party.
- A request that would require a permission the acting Soul does not hold is refused, even if another party member holds it. The permitted pattern is for the Soul that holds the permission to perform the action itself and hand off the **result**, which is data, not authority.
- Party membership never grants access to another Soul's `.rslz`, keys, or private state.

## 4. Taint propagation

An input or output is **tainted** if it is unverified, scaffolded, generated without verification, or derived from such material.

1. **Taint follows handoffs.** When Soul A hands a tainted result to Soul B, the result remains tainted for Soul B and for every later recipient.
2. **No laundering.** A tainted result cannot become untainted by passing through another Soul, by being re-rendered, summarized, reformatted, or re-signed, or by being included in a party output.
3. **No promotion from taint.** A tainted result cannot be promoted to `LEARNED_STRUCTURAL`, cannot support a merit-eligible claim, cannot count toward `verified_quest_clears`, and cannot unlock a crest.
4. **Clearing taint** requires independent verification of the result itself against the same rules that apply to any Soul, recorded in the verifying Soul's `checkpoint_hash` chain. Verification rules are identical across tiers ([`charters/compute-fairness.md`](../charters/compute-fairness.md)).
5. **Provenance is recorded.** Each handoff records the producing Soul, the receiving Soul, and the taint status, so a verifier can trace the result.

## 5. Attribution

- Work in a party is attributed to the Soul that produced and verified it.
- A party output does not create shared Merit. Merit is recorded per Soul against verified contribution (GS-CHR-002).
- One Soul's failure or rescission does not erase another Soul's independently verified work, but any result that depended on the rescinded work is re-evaluated.

## 6. Chain integrity

If any participating Soul's chain fails verification, that Soul's contributions to the party are not accepted for mirroring until the chain is recovered ([`schemas/save-format.md`](save-format.md), "Chain break during sync"). Other Souls' verified work is unaffected.

## 7. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/tier-quotas.md`](tier-quotas.md) | `max_party` and `max_souls` |
| [`schemas/step-costs.md`](step-costs.md) | `party_step` cost |
| [`operations/rs-inf-002-ledger-schema.md`](../operations/rs-inf-002-ledger-schema.md) | Read-only ledger contract for `party_orchestrator.py` |
| [`charters/compute-fairness.md`](../charters/compute-fairness.md) | Verification identical across tiers |
| GS-CHR-002 §9 | Anti-gaming |
