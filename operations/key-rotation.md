---
doc: GS-OPS-key-rotation
title: Signing Key Lifecycle and Rotation
status: draft
category: operations
depends_on: [GS-CHR-009, GS-OPS-002, schemas/signing-key-registry.v1.json, schemas/registry/signing-keys.v1.json]
runtime_refs: [verify_attestation]
review_cycle: annual
---

# Signing Key Lifecycle and Rotation

**Status: Draft.** Not in force. Not ratified.

This document is the operational procedure for Ed25519 attestation signing keys published in [`schemas/registry/signing-keys.v1.json`](../schemas/registry/signing-keys.v1.json). The machine-readable registry schema is [`schemas/signing-key-registry.v1.json`](../schemas/signing-key-registry.v1.json). Attestations name a key by `signing_key_id`; they do not embed an inline public key (GS-CHR-009 §3.1.1).

Key generation and rotation are strictly manual: one human decision, one pull request in this repository, one merge. There is no automated rotator and no runtime rewrite of the registry.

## 1. Status table

| Status | Can sign new attestations | Can verify existing attestations | Duration |
|---|---|---|---|
| `active` | Yes | Yes | Until rotated |
| `deprecated` | No | Yes | 30 days |
| `revoked` | No | No | Permanent audit record |

- **`active`.** The key may sign new attestations and may verify attestations that carry its `signing_key_id`.
- **`deprecated`.** The key must not sign new attestations. Attestations already issued under that `signing_key_id` still verify for 30 days after `deprecated_at`.
- **`revoked`.** The key must not sign. Verification of any attestation carrying that `signing_key_id` fails, even if the Ed25519 signature is mathematically valid. The registry entry stays forever as an audit trail.

Each key entry records lifecycle timestamps:

| Field | Meaning |
|---|---|
| `active_from` | ISO-8601 date or date-time when the key became active. Required. |
| `deprecated_at` | ISO-8601 date or date-time when the key was deprecated, or `null` while the key is not deprecated. |
| `revoked_at` | ISO-8601 date or date-time when the key was revoked, or `null` while the key is not revoked. |

## 2. Active-key bound

The registry field `max_active_keys` is `2`. At most **2** keys may have `status: "active"` at any time. If a 3rd active key is added, CI fails.

The bound allows a planned rotation overlap: the outgoing key may remain `active` only until the incoming key is published as `active` in the same pull request, after which the outgoing key is marked `deprecated`. Two concurrent active keys is the maximum. A third active key is accidental dual-signing and is rejected.

## 3. Rotation procedure

A rotation is one pull request in `guild-system` that edits [`schemas/registry/signing-keys.v1.json`](../schemas/registry/signing-keys.v1.json):

1. **Generate** a new Ed25519 keypair. Keep the private key offline. Publish only the public key.
2. **Add** a new registry entry with a new `signing_key_id`, `algorithm: "Ed25519"`, the new `public_key`, the issuer identity, `status: "active"`, `active_from` set to the activation date or date-time, and `deprecated_at` / `revoked_at` set to `null`.
3. **Deprecate** the outgoing entry in the same pull request: set `status` to `"deprecated"` and set `deprecated_at`. After this merge, the outgoing key must not sign new attestations.
4. **Sign forward.** New attestations use the new `signing_key_id`. Do not re-sign an old document with the new key.
5. **Revoke after 30 days.** In a later pull request, mark the deprecated entry `status: "revoked"` and set `revoked_at`. The 30-day window starts at `deprecated_at`.
6. **Keep history.** Old attestations still carry their original immutable `signing_key_id`. They verify while that key is `active` or `deprecated`, and they are rejected once the key is `revoked`.

Emergency compromise follows the same registry fields, but a compromised key may move from `active` or `deprecated` to `revoked` without waiting out the 30-day window. GS-OPS-002 remains the duress and member-key revocation protocol; this document is the attestation signing-key registry procedure.

## 4. Rules

1. **At most 2 active keys.** CI counts entries with `status: "active"` and fails if the count exceeds `max_active_keys` (2).
2. **`signing_key_id` is immutable.** An attestation keeps the `signing_key_id` it was issued with. Never re-sign an old document with a new key, and never reuse a retired `signing_key_id` for a new public key.
3. **Revoked keys stay in the registry forever** as an audit trail. Do not delete a revoked entry.
4. **Rotation is manual.** One human decision, one pull request, one merge. No script, CI job, or runtime process generates, activates, deprecates, or revokes a key on its own.
5. **Deprecated keys do not sign.** After `deprecated_at`, new attestations must use an `active` key.
6. **Private keys are never committed.** The registry publishes public keys only.

## 5. Resileos `verify_attestation()` behavior

Resileos is expected to resolve `signing_key_id` in this registry and then:

- If the matching entry has `status == "revoked"`, `verify_attestation()` returns `False`.
- Otherwise (`active` or `deprecated`), it verifies the Ed25519 signature over `jcs(doc - {"signature"})` (RFC 8785 JCS of the attestation minus the `signature` field) and returns the cryptographic result.

A missing `signing_key_id`, a non-Ed25519 algorithm, or a failed signature check also returns `False`. This Guild System repository encodes the registry contract and the lifecycle tests; Resileos `verify_attestation()` is not present at the pinned Resileos commit.

## 6. Cross-references

| Document | Relationship |
|---|---|
| [`schemas/signing-key-registry.v1.json`](../schemas/signing-key-registry.v1.json) | Registry schema, including lifecycle fields and `max_active_keys` |
| [`schemas/registry/signing-keys.v1.json`](../schemas/registry/signing-keys.v1.json) | Published key instance |
| [`schemas/attestation.v1.json`](../schemas/attestation.v1.json) | Signed attestation that names `signing_key_id` |
| GS-CHR-009 §3.1.1 | Ed25519 + RFC 8785 JCS signing specification |
| GS-OPS-002 | Duress and member-key revocation |
| GS-OPS-011 | Merit candidate to signed attestation path |
