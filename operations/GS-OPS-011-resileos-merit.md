---
doc: GS-OPS-011
title: Resileos board completion as merit and credit
status: draft
category: operations
depends_on: [GS-FND-002, GS-CHR-002, GS-CHR-009, GS-MTX-005, GS-OPS-009, schemas/merit-candidate.v1.json, schemas/attestation.v1.json]
---

# GS-OPS-011 — Resileos board completion

A completed board item from a Resileos worker may emit both a merit candidate and a credit earn. They are different.

## Merit

Permanent, non-transferable, non-purchasable attestation of verified contribution. Not spent. Signed by the guild process.

Board completion first emits an unsigned candidate conforming to `schemas/merit-candidate.v1.json`. The candidate names `issuer_guild` matching `^[a-z0-9_]{1,64}$`, `issuer_moniker`, a distinct beneficiary identity, a non-empty `artifact_ref`, structured `verification_evidence`, a `score`, and `status: "candidate"`. Resileos does not sign this record.

After the guild process verifies the artifact and evidence, it issues a signed cross-guild attestation conforming to `schemas/attestation.v1.json`. The lifecycle is:

```
merit-candidate.v1  →  guild verification  →  attestation.v1
```

The signed attestation uses this envelope:

```
payload = jcs(doc - {signature})
sig = ed25519_sign(private_key, payload)
doc["signature"] = base64(sig)
```

- **Algorithm.** Ed25519. `signature_algorithm` is `Ed25519`.
- **Canonicalization.** RFC 8785 JCS. `canonicalization` is `rfc8785-jcs`. The signature is over the JCS encoding of the document minus the `signature` field.
- **Key lookup.** `signing_key_id` references an Ed25519 public key in `schemas/registry/`. The attestation does not embed an inline public key.
- **Signature encoding.** Non-empty standard base64 of the 64-byte Ed25519 signature (88 characters including padding).

An unsigned candidate is not recognized across guilds. Cross-guild recognition requires the signed `attestation.v1` document defined by GS-CHR-009 §3.

## Credit

Internal accounting unit for compute, tools, materials, and education. Not convertible to fiat. Protocol `/transfer`, `/redeem`, and `/convert` are prohibited. Mutual credit is a facility, not a free transfer.

## Free tier

Resileos free tier remains. Credits add additional use. Work earns them. Use burns them.

## Cross-reference

Resileos: `docs/320-titanos/guild-merit.md`.
Candidate schema: `schemas/merit-candidate.v1.json`.
Signed attestation schema: `schemas/attestation.v1.json`.
Signing-key registry: `schemas/registry/signing-keys.v1.json`.
Interoperability: GS-CHR-009 §3.
Compact: GS-FND-002 Article II.
