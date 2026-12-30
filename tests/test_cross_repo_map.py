from __future__ import annotations

from tests.conftest import (
    ALLOWED_MAP_STATUSES,
    CROSS_REPO_MAP_PATH,
    RESILEOS_COMMIT,
    load_json,
    tracked_policy_schema_example_files,
)


def test_cross_repo_map_covers_every_tracked_policy_schema_example_file() -> None:
    payload = load_json(CROSS_REPO_MAP_PATH)
    assert isinstance(payload, dict)
    assert payload.get("resileos_commit") == RESILEOS_COMMIT
    entries = payload.get("files")
    assert isinstance(entries, list) and entries, "cross-repo-map.json must list files"

    mapped: dict[str, dict] = {}
    for entry in entries:
        assert isinstance(entry, dict)
        path = entry.get("path")
        assert isinstance(path, str) and path, "each map entry needs a path"
        assert path not in mapped, f"duplicate map entry for {path}"
        status = entry.get("status")
        assert status in ALLOWED_MAP_STATUSES, f"{path} has invalid status {status!r}"
        resileos = entry.get("resileos")
        assert isinstance(resileos, list), f"{path} resileos must be a list"
        notes = entry.get("notes")
        assert isinstance(notes, str) and notes.strip(), f"{path} needs notes"
        mapped[path] = entry

    expected = tracked_policy_schema_example_files()
    missing = [path for path in expected if path not in mapped]
    extra = [path for path in mapped if path not in expected]
    assert not missing, "cross-repo-map.json missing:\n" + "\n".join(missing)
    assert not extra, "cross-repo-map.json has unexpected paths:\n" + "\n".join(extra)

    attestation = mapped["schemas/attestation.v1.json"]
    assert attestation["status"] == "drifted"
    assert "Ed25519" in attestation["notes"]
    assert "merit-candidate.v1" in attestation["notes"]
    candidate = mapped["schemas/merit-candidate.v1.json"]
    assert candidate["status"] == "drifted"
    registry = mapped["schemas/registry/signing-keys.v1.json"]
    assert registry["status"] == "planned"
