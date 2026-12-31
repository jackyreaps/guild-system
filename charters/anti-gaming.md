---
doc: GS-CHR-anti-gaming
title: Anti-Gaming
status: draft
category: charter
depends_on: [GS-FND-002, GS-CHR-002, GS-MTX-003, charters/consensus-invariant.md]
review_cycle: annual
---

# Anti-Gaming

**Status: Draft.** Not in force. Not ratified.

This charter states the Packet 5 anti-gaming invariant and the Packet 7 numeric gates that back it. Detection and settlement use published constants. They do not train a model and they do not adapt thresholds at runtime.

## 1. Invariant

Anti-gaming is two-layer: economic (merit decay, batched settlement, tier gates) and operational (temporal anomaly, auto-pause, human resume). Neither is ML. Neither is adaptive. The economic layer makes gaming lose money. The operational layer makes gaming visible within 15 minutes. Humans decide consequences.

## 2. Packet 7 numbers

| Control | Threshold | Effect |
|---|---|---|
| Merit multiplier | >=10% invalid | Multiplier 0.5 |
| Suspension | >=25% invalid | 24h suspension |
| Revocation | >=50% invalid | Revoke |
| Batched settlement | 50 shards per hour | Settle in batches of 50 shards per hour |
| Promotion | 30 days with <=1% invalid | Promote from new to trusted |
| Rate limit, new | 10/hr | Cap of 10 actions per hour |
| Rate limit, trusted | 100/hr | Cap of 100 actions per hour |
| Rate limit, veteran | 500/hr | Cap of 500 actions per hour |

These numbers are fixed. Crossing a published invalid-rate, settlement, promotion, or rate-limit bound applies the listed effect. A human reviews consequences after the operational layer has made the gaming visible.

## 3. Auto-pause (circuit breaker)

Auto-pause is a deterministic threshold trigger (circuit breaker), not a decision. Resileos observes and reports. The load_shedder pauses. A human resumes. Scope: flagged node by default. Global only when all nodes breach simultaneously.

Node-level pause: automatic on threshold. Global pause: automatic on all-nodes-breach. Resume: always human. Scope: narrowest possible (node > hub > global).

| Scope | Trigger | Effect | Resume |
|---|---|---|---|
| Node | 1 node > 25% invalid | Pauses new dispatch to that node only; in-flight work continues | Human |
| Global | all nodes > 25% within 1h | Pauses all new dispatch | Human + quorum |

## 4. Cross-references

| Document | Relationship |
|---|---|
| [`charters/consensus-invariant.md`](consensus-invariant.md) | Consensus observes; it does not decide consequences |
| GS-CHR-002 | Merit Protocol |
| GS-MTX-003 | Merit anti-gaming matrix |
| GS-FND-002 | Compact |
