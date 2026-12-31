from __future__ import annotations

import json

from jsonschema import Draft202012Validator

from tests.conftest import (
    EXAMPLES_DIR,
    REGISTRY_DIR,
    ROOT,
    iter_json_files,
    iter_schema_files,
    load_json,
)


def test_all_json_files_parse() -> None:
    files = iter_json_files()
    assert files, "expected JSON files under schemas/, examples/, and cross-repo-map.json"
    for path in files:
        assert path.is_file(), f"missing JSON file: {path.relative_to(ROOT)}"
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise AssertionError(f"{path.relative_to(ROOT)} is not valid JSON: {exc}") from exc


def test_schemas_are_valid_draft_2020_12() -> None:
    schemas = iter_schema_files()
    assert schemas, "expected schemas/*.json"
    for path in schemas:
        schema = load_json(path)
        Draft202012Validator.check_schema(schema)


def test_json_examples_validate_against_schemas() -> None:
    mapping = {
        EXAMPLES_DIR / "attestation-sample.json": ROOT / "schemas" / "attestation.v1.json",
        EXAMPLES_DIR / "merit-candidate-sample.json": ROOT / "schemas" / "merit-candidate.v1.json",
        EXAMPLES_DIR / "moniker-sample.json": ROOT / "schemas" / "moniker.v1.json",
    }
    json_examples = sorted(EXAMPLES_DIR.glob("*.json"))
    assert json_examples, "expected examples/*.json"
    for example_path in json_examples:
        schema_path = mapping.get(example_path)
        assert schema_path is not None, (
            f"no schema mapping for example {example_path.relative_to(ROOT)}"
        )
        schema = load_json(schema_path)
        instance = load_json(example_path)
        validator = Draft202012Validator(schema)
        errors = sorted(validator.iter_errors(instance), key=lambda err: list(err.path))
        assert not errors, (
            f"{example_path.relative_to(ROOT)} failed {schema_path.relative_to(ROOT)}: "
            + "; ".join(error.message for error in errors)
        )


def test_signing_key_registry_validates() -> None:
    schema = load_json(ROOT / "schemas" / "signing-key-registry.v1.json")
    instance = load_json(REGISTRY_DIR / "signing-keys.v1.json")
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(instance), key=lambda err: list(err.path))
    assert not errors, "; ".join(error.message for error in errors)


def test_markdown_charter_example_guild_id_matches_schema() -> None:
    stub = EXAMPLES_DIR / "local-charter-stub.md"
    schema = load_json(ROOT / "schemas" / "local-charter.checklist.json")
    pattern = schema["properties"]["guild_identity"]["properties"]["guild_id"]["pattern"]
    guild_id = None
    for line in stub.read_text(encoding="utf-8").splitlines():
        if line.startswith("guild_id:"):
            guild_id = line.split(":", 1)[1].strip().strip("\"'")
            break
    assert guild_id, "examples/local-charter-stub.md is missing guild_id"
    validator = Draft202012Validator({"type": "string", "pattern": pattern})
    errors = list(validator.iter_errors(guild_id))
    assert not errors, f"example guild_id {guild_id!r} does not match {pattern}"
