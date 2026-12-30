from __future__ import annotations

import base64
import hashlib
from typing import Any

import rfc8785
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

# Demo seed for examples/attestation-sample.json. Not a production key.
DEMO_SIGNING_SEED = bytes.fromhex("11" * 32)


def demo_private_key() -> Ed25519PrivateKey:
    return Ed25519PrivateKey.from_private_bytes(DEMO_SIGNING_SEED)


def jcs_bytes(document: dict[str, Any]) -> bytes:
    return rfc8785.dumps(document)


def unsigned_payload(document: dict[str, Any]) -> bytes:
    unsigned = {key: value for key, value in document.items() if key != "signature"}
    return jcs_bytes(unsigned)


def attestation_id_for(document: dict[str, Any]) -> str:
    material = {
        key: value
        for key, value in document.items()
        if key not in {"attestation_id", "signature"}
    }
    digest = hashlib.sha256(jcs_bytes(material)).hexdigest()
    return f"att_{digest}"


def sign_attestation(document: dict[str, Any], private_key: Ed25519PrivateKey) -> dict[str, Any]:
    signed = dict(document)
    signed.pop("signature", None)
    signature = private_key.sign(unsigned_payload(signed))
    signed["signature"] = base64.b64encode(signature).decode("ascii")
    return signed


def verify_attestation(document: dict[str, Any], public_key: Ed25519PublicKey) -> None:
    signature_b64 = document.get("signature")
    if not isinstance(signature_b64, str) or not signature_b64:
        raise InvalidSignature("signature is missing or empty")
    signature = base64.b64decode(signature_b64, validate=True)
    public_key.verify(signature, unsigned_payload(document))
