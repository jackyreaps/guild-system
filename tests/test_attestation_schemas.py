from __future__ import annotations

import copy

from jsonschema import Draft202012Validator

from tests.conftest import EXAMPLES_DIR, ROOT, load_json

ATTESTATION_SCHEMA = load_json(ROOT / "schemas" / "attestation.v1.json")
CANDIDATE_SCHEMA = load_json(ROOT / "schemas" / "merit-candidate.v1.json")
ATTESTATION = load_json(EXAMPLES_DIR / "attestation-sample.json")
CANDIDATE = load_json(EXAMPLES_DIR / "merit-candidate-sample.json")


def _errors(schema: object, instance: object) -> list[str]:
    validator = Draft202012Validator(schema)
    return [error.message for error in validator.iter_errors(instance)]


def test_attestation_schema_locks_crypto_invariants() -> None:
    description = ATTESTATION_SCHEMA["description"]
    assert "jcs(doc - {signature})" in description
    assert "RFC 8785 JCS" in description
    assert "base64-encoded 64-byte Ed25519" in description
    assert "88-char standard base64" in description
    assert "signing_key_id references a key in schemas/registry/" in description
    assert "issuer_public_key" not in ATTESTATION_SCHEMA["properties"]
    assert ATTESTATION_SCHEMA["additionalProperties"] is False
    assert ATTESTATION_SCHEMA["properties"]["signature_algorithm"]["const"] == "Ed25519"
    assert ATTESTATION_SCHEMA["properties"]["canonicalization"]["const"] == "rfc8785-jcs"
    signature = ATTESTATION_SCHEMA["properties"]["signature"]
    assert signature["minLength"] == 88
    assert signature["maxLength"] == 88
    assert signature["pattern"] == "^[A-Za-z0-9+/]{86}==$"


def test_positive_attestation_and_candidate_fixtures_pass() -> None:
    assert not _errors(ATTESTATION_SCHEMA, ATTESTATION)
    assert not _errors(CANDIDATE_SCHEMA, CANDIDATE)


def test_empty_signature_fails() -> None:
    instance = copy.deepcopy(ATTESTATION)
    instance["signature"] = ""
    assert _errors(ATTESTATION_SCHEMA, instance)


def test_missing_beneficiary_fails() -> None:
    instance = copy.deepcopy(ATTESTATION)
    del instance["beneficiary_moniker"]
    assert _errors(ATTESTATION_SCHEMA, instance)

    candidate = copy.deepcopy(CANDIDATE)
    del candidate["beneficiary_guild"]
    assert _errors(CANDIDATE_SCHEMA, candidate)


def test_hyphenated_guild_id_fails() -> None:
    instance = copy.deepcopy(ATTESTATION)
    instance["issuer_guild"] = "guild-one"
    assert _errors(ATTESTATION_SCHEMA, instance)

    candidate = copy.deepcopy(CANDIDATE)
    candidate["issuer_guild"] = "guild-one"
    assert _errors(CANDIDATE_SCHEMA, candidate)


def test_extra_properties_fail() -> None:
    instance = copy.deepcopy(ATTESTATION)
    instance["issuer_public_key"] = "inline-keys-are-forbidden"
    assert _errors(ATTESTATION_SCHEMA, instance)

    candidate = copy.deepcopy(CANDIDATE)
    candidate["signature"] = ATTESTATION["signature"]
    assert _errors(CANDIDATE_SCHEMA, candidate)


def test_unsigned_candidate_rejected_by_signed_attestation_schema() -> None:
    assert _errors(ATTESTATION_SCHEMA, CANDIDATE)
    assert not _errors(CANDIDATE_SCHEMA, CANDIDATE)


def test_attestation_v2_schema_is_absent() -> None:
    assert not (ROOT / "schemas" / "attestation.v2.json").exists()
