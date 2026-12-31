---
doc: GS-CHR-consensus-invariant
title: Consensus Invariant
status: draft
category: charter
depends_on: [GS-FND-002, GS-CHR-002, schemas/moniker.v1.json]
review_cycle: annual
---

# Consensus Invariant

**Status: Draft.** Not in force. Not ratified.

This charter states the consensus invariant for Packet 5 social observation. Consensus records what independent Souls already did. It does not grant authority, take a vote, or force a Soul.

## 1. Invariant

Consensus is observation, not authority. A pattern is promoted only when independent Souls converge above threshold. It is a default, not a rule. It is reversible. It is transparent. It decays. No Soul is forced. No vote is taken. The system watches. It doesn't decide.

## 2. Thresholds

A pattern is eligible for promotion only when the matching row is met, and only from observations within 30-day recency.

| Level | Convergence | Confidence | Recency |
|---|---|---|---|
| Hub | >=2 Souls | >=0.75 | 30 days |
| Legion | >=5 hubs | >=0.80 | 30 days |
| Global | >=3 legions | >=0.90 | 30 days |

- **Hub.** At least 2 independent Souls on the same hub, each at confidence >=0.75, within 30 days.
- **Legion.** At least 5 hubs, each at confidence >=0.80, within 30 days.
- **Global.** At least 3 legions, each at confidence >=0.90, within 30 days.

A promoted pattern remains a default. It is reversible, transparent, and subject to decay. Falling below threshold, aging past 30-day recency, or a later independent observation can withdraw the default. No Soul is required to follow it.

## 3. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/moniker.v1.json`](../schemas/moniker.v1.json) | Per-hub Soul alias and sharing settings observed by consensus |
| [`charters/anti-gaming.md`](anti-gaming.md) | Economic and operational limits on gaming observed patterns |
| GS-FND-002 | Compact; no central authority |
| GS-CHR-002 | Merit remains a verified record, not a vote |
