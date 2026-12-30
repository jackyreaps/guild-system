from __future__ import annotations

import re

from tests.conftest import GUILD_ID_PATTERN, ROOT, load_json

HYPHEN_GUILD_ID = re.compile(r"a-z0-9-")
GUILD_ID_RULE_HINTS = (
    "guild id",
    "guild_id",
    "issuer_guild",
    "guild identifier",
)


def test_schema_guild_id_patterns_use_underscores() -> None:
    attestation = load_json(ROOT / "schemas" / "attestation.v1.json")
    candidate = load_json(ROOT / "schemas" / "merit-candidate.v1.json")
    charter = load_json(ROOT / "schemas" / "local-charter.checklist.json")
    issuer_guild = attestation["properties"]["issuer_guild"]["pattern"]
    candidate_issuer = candidate["properties"]["issuer_guild"]["pattern"]
    beneficiary_guild = attestation["properties"]["beneficiary_guild"]["pattern"]
    guild_id = charter["properties"]["guild_identity"]["properties"]["guild_id"]["pattern"]
    assert issuer_guild == GUILD_ID_PATTERN
    assert candidate_issuer == GUILD_ID_PATTERN
    assert beneficiary_guild == GUILD_ID_PATTERN
    assert guild_id == GUILD_ID_PATTERN
    compiled = re.compile(GUILD_ID_PATTERN)
    assert compiled.fullmatch("demo")
    assert compiled.fullmatch("guild_one")
    assert not compiled.fullmatch("guild-one")


def test_policy_docs_do_not_define_hyphenated_guild_ids() -> None:
    failures: list[str] = []
    for path in sorted(ROOT.rglob("*")):
        if path.suffix not in {".md", ".json"} or not path.is_file():
            continue
        if ".git" in path.parts or "tests" in path.parts:
            continue
        if path.name == "cross-repo-map.json":
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            lowered = line.lower()
            if not HYPHEN_GUILD_ID.search(line):
                continue
            if "moniker" in lowered and "guild id" not in lowered and "guild_id" not in lowered:
                continue
            if any(hint in lowered for hint in GUILD_ID_RULE_HINTS):
                failures.append(f"{path.relative_to(ROOT)}:{lineno}: {line.strip()}")
    assert not failures, "hyphenated guild ID rules remain:\n" + "\n".join(failures)


def test_example_guild_ids_match_underscore_pattern() -> None:
    compiled = re.compile(GUILD_ID_PATTERN)
    attestation = load_json(ROOT / "examples" / "attestation-sample.json")
    issuer_guild = attestation["issuer_guild"]
    assert compiled.fullmatch(issuer_guild), issuer_guild
    assert compiled.fullmatch(attestation["beneficiary_guild"]), attestation["beneficiary_guild"]

    candidate = load_json(ROOT / "examples" / "merit-candidate-sample.json")
    assert compiled.fullmatch(candidate["issuer_guild"]), candidate["issuer_guild"]
    assert compiled.fullmatch(candidate["beneficiary_guild"]), candidate["beneficiary_guild"]

    stub = (ROOT / "examples" / "local-charter-stub.md").read_text(encoding="utf-8")
    match = re.search(r"^guild_id:\s*(\S+)\s*$", stub, flags=re.MULTILINE)
    assert match, "local-charter-stub.md missing guild_id"
    assert compiled.fullmatch(match.group(1)), match.group(1)
