from __future__ import annotations

import base64
import copy
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from jsonschema import Draft202012Validator

from tests.attestation_crypto import (
    attestation_id_for,
    demo_private_key,
    sign_attestation,
    verify_attestation,
)
from tests.conftest import EXAMPLES_DIR, REGISTRY_DIR, ROOT, load_json

ATTESTATION = load_json(EXAMPLES_DIR / "attestation-sample.json")
REGISTRY = load_json(REGISTRY_DIR / "signing-keys.v1.json")
REGISTRY_SCHEMA = load_json(ROOT / "schemas" / "signing-key-registry.v1.json")


def _public_key_b64(private_key: Ed25519PrivateKey) -> str:
    raw = private_key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return base64.b64encode(raw).decode("ascii")


def _registry_entry(registry: dict[str, Any], signing_key_id: str) -> dict[str, Any]:
    matches = [entry for entry in registry["keys"] if entry["signing_key_id"] == signing_key_id]
    assert matches, f"signing_key_id {signing_key_id!r} is not in the registry"
    return matches[0]


def verify_attestation_with_registry(document: dict[str, Any], registry: dict[str, Any]) -> bool:
    """Revoked keys return False; otherwise verify Ed25519 over JCS."""
    signing_key_id = document.get("signing_key_id")
    if not isinstance(signing_key_id, str):
        return False
    matches = [entry for entry in registry["keys"] if entry["signing_key_id"] == signing_key_id]
    if len(matches) != 1:
        return False
    entry = matches[0]
    if entry.get("status") == "revoked":
        return False
    if entry.get("algorithm") != "Ed25519":
        return False
    public_key = Ed25519PublicKey.from_public_bytes(
        base64.b64decode(entry["public_key"], validate=True)
    )
    try:
        verify_attestation(document, public_key)
    except (InvalidSignature, ValueError):
        return False
    return True


def validate_signing_key_registry(instance: object, schema: object) -> list[str]:
    errors = [
        error.message
        for error in Draft202012Validator(schema).iter_errors(instance)
    ]
    if not isinstance(instance, dict):
        return errors or ["registry instance must be an object"]
    keys = instance.get("keys")
    max_active_keys = instance.get("max_active_keys")
    if not isinstance(keys, list) or not isinstance(max_active_keys, int):
        return errors
    active_count = sum(
        1 for entry in keys if isinstance(entry, dict) and entry.get("status") == "active"
    )
    if active_count > max_active_keys:
        errors.append(
            f"{active_count} keys have status 'active'; max_active_keys is {max_active_keys}"
        )
    return errors


def _signed_demo_attestation() -> dict[str, Any]:
    unsigned = copy.deepcopy(ATTESTATION)
    unsigned.pop("signature", None)
    unsigned["attestation_id"] = attestation_id_for(unsigned)
    return sign_attestation(unsigned, demo_private_key())


def _entry_with_status(status: str) -> dict[str, Any]:
    registry = copy.deepcopy(REGISTRY)
    entry = _registry_entry(registry, ATTESTATION["signing_key_id"])
    entry["status"] = status
    if status == "deprecated":
        entry["deprecated_at"] = "2026-12-01"
        entry["revoked_at"] = None
    elif status == "revoked":
        entry["deprecated_at"] = "2026-12-01"
        entry["revoked_at"] = "2026-12-31"
    return registry


def _active_key_entry(signing_key_id: str, seed_byte: int) -> dict[str, Any]:
    private_key = Ed25519PrivateKey.from_private_bytes(bytes([seed_byte]) * 32)
    return {
        "signing_key_id": signing_key_id,
        "algorithm": "Ed25519",
        "public_key": _public_key_b64(private_key),
        "issuer_guild": "demo",
        "issuer_moniker": "alice",
        "status": "active",
        "active_from": "2026-12-01",
        "deprecated_at": None,
        "revoked_at": None,
    }


def test_registry_schema_encodes_lifecycle_fields() -> None:
    assert REGISTRY_SCHEMA["properties"]["max_active_keys"]["const"] == 2
    key_props = REGISTRY_SCHEMA["properties"]["keys"]["items"]["properties"]
    assert key_props["status"]["enum"] == ["active", "deprecated", "revoked"]
    required = REGISTRY_SCHEMA["properties"]["keys"]["items"]["required"]
    assert "active_from" in required
    assert "deprecated_at" in required
    assert "revoked_at" in required
    assert REGISTRY["max_active_keys"] == 2
    demo = _registry_entry(REGISTRY, "demo_alice_signing")
    assert demo["status"] == "active"
    assert demo["active_from"]
    assert demo["deprecated_at"] is None
    assert demo["revoked_at"] is None


def test_active_key_verifies_ed25519_jcs_attestation() -> None:
    signed = _signed_demo_attestation()
    entry = _registry_entry(REGISTRY, signed["signing_key_id"])
    assert entry["status"] == "active"
    assert verify_attestation_with_registry(signed, REGISTRY) is True


def test_deprecated_key_verifies_attestation_with_same_signing_key_id() -> None:
    signed = _signed_demo_attestation()
    registry = _entry_with_status("deprecated")
    entry = _registry_entry(registry, signed["signing_key_id"])
    assert entry["status"] == "deprecated"
    assert signed["signing_key_id"] == entry["signing_key_id"]
    assert verify_attestation_with_registry(signed, registry) is True


def test_revoked_key_rejects_mathematically_valid_signature() -> None:
    signed = _signed_demo_attestation()
    public_key = Ed25519PublicKey.from_public_bytes(
        base64.b64decode(_registry_entry(REGISTRY, signed["signing_key_id"])["public_key"])
    )
    verify_attestation(signed, public_key)

    registry = _entry_with_status("revoked")
    entry = _registry_entry(registry, signed["signing_key_id"])
    assert entry["status"] == "revoked"
    assert verify_attestation_with_registry(signed, registry) is False


def test_published_registry_respects_max_active_keys() -> None:
    errors = validate_signing_key_registry(REGISTRY, REGISTRY_SCHEMA)
    assert not errors, "; ".join(errors)
    active_count = sum(1 for entry in REGISTRY["keys"] if entry["status"] == "active")
    assert active_count <= REGISTRY["max_active_keys"]
    assert REGISTRY["max_active_keys"] == 2


def test_third_active_key_fails_validator() -> None:
    instance = {
        "registry_version": 1,
        "max_active_keys": 2,
        "keys": [
            _active_key_entry("demo_alice_signing", 0x11),
            _active_key_entry("demo_alice_signing_next", 0x22),
            _active_key_entry("demo_alice_signing_third", 0x33),
        ],
    }
    schema_errors = list(Draft202012Validator(REGISTRY_SCHEMA).iter_errors(instance))
    assert not schema_errors, "schema allows 3 active keys; the CI gate must count them"
    errors = validate_signing_key_registry(instance, REGISTRY_SCHEMA)
    assert errors, "validator must reject a 3rd status=active key"
    assert any("max_active_keys" in error for error in errors)
