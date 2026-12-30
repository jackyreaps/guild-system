from __future__ import annotations

import base64
import copy

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from tests.attestation_crypto import (
    attestation_id_for,
    demo_private_key,
    sign_attestation,
    unsigned_payload,
    verify_attestation,
)
from tests.conftest import EXAMPLES_DIR, REGISTRY_DIR, load_json

ATTESTATION = load_json(EXAMPLES_DIR / "attestation-sample.json")
REGISTRY = load_json(REGISTRY_DIR / "signing-keys.v1.json")


def _registry_key(signing_key_id: str) -> dict:
    matches = [entry for entry in REGISTRY["keys"] if entry["signing_key_id"] == signing_key_id]
    assert matches, f"signing_key_id {signing_key_id!r} is not in schemas/registry/"
    return matches[0]


def test_example_signing_key_id_resolves_in_registry() -> None:
    entry = _registry_key(ATTESTATION["signing_key_id"])
    assert entry["algorithm"] == "Ed25519"
    assert entry["status"] == "active"
    assert entry["issuer_guild"] == ATTESTATION["issuer_guild"]
    assert entry["issuer_moniker"] == ATTESTATION["issuer_moniker"]
    public_key = base64.b64decode(entry["public_key"], validate=True)
    assert len(public_key) == 32


def test_example_beneficiary_is_distinct_from_issuer() -> None:
    issuer = (ATTESTATION["issuer_guild"], ATTESTATION["issuer_moniker"])
    beneficiary = (ATTESTATION["beneficiary_guild"], ATTESTATION["beneficiary_moniker"])
    assert issuer != beneficiary


def test_example_attestation_id_matches_jcs() -> None:
    assert ATTESTATION["attestation_id"] == attestation_id_for(ATTESTATION)


def test_ed25519_jcs_round_trip_over_document_minus_signature() -> None:
    private_key = demo_private_key()
    unsigned = copy.deepcopy(ATTESTATION)
    unsigned.pop("signature")
    signed = sign_attestation(unsigned, private_key)

    payload = unsigned_payload(signed)
    assert b'"signature"' not in payload
    signature = base64.b64decode(signed["signature"], validate=True)
    assert len(signature) == 64
    assert len(signed["signature"]) == 88

    entry = _registry_key(signed["signing_key_id"])
    public_key = Ed25519PublicKey.from_public_bytes(
        base64.b64decode(entry["public_key"], validate=True)
    )
    verify_attestation(signed, public_key)
    public_key.verify(signature, payload)

    resigned = sign_attestation(unsigned, private_key)
    assert resigned["signature"] == signed["signature"]
    assert signed["signature"] == ATTESTATION["signature"]


def test_tampered_payload_fails_verification() -> None:
    entry = _registry_key(ATTESTATION["signing_key_id"])
    public_key = Ed25519PublicKey.from_public_bytes(
        base64.b64decode(entry["public_key"], validate=True)
    )
    tampered = copy.deepcopy(ATTESTATION)
    tampered["artifact_hash"] = "0" * 64
    try:
        verify_attestation(tampered, public_key)
    except InvalidSignature:
        return
    raise AssertionError("tampered attestation verified")
