from __future__ import annotations

import copy
import hashlib

from jsonschema import Draft202012Validator

from tests.conftest import EXAMPLES_DIR, ROOT, load_json

MONIKER_SCHEMA = load_json(ROOT / "schemas" / "moniker.v1.json")
MONIKER = load_json(EXAMPLES_DIR / "moniker-sample.json")
CONSENSUS_TEXT = (
    "Consensus is observation, not authority. A pattern is promoted only when "
    "independent Souls converge above threshold. It is a default, not a rule. "
    "It is reversible. It is transparent. It decays. No Soul is forced. No vote "
    "is taken. The system watches. It doesn't decide."
)
ANTI_GAMING_TEXT = (
    "Anti-gaming is two-layer: economic (merit decay, batched settlement, tier "
    "gates) and operational (temporal anomaly, auto-pause, human resume). Neither "
    "is ML. Neither is adaptive. The economic layer makes gaming lose money. The "
    "operational layer makes gaming visible within 15 minutes. Humans decide "
    "consequences."
)


def _errors(schema: object, instance: object) -> list[str]:
    validator = Draft202012Validator(schema)
    return [error.message for error in validator.iter_errors(instance)]


def test_moniker_schema_locks_packet5_invariants() -> None:
    assert MONIKER_SCHEMA["additionalProperties"] is False
    description = MONIKER_SCHEMA["description"]
    assert "per-hub setting, not a global identity" in description
    assert "sha3_256(soul_id + alias)[:12]" in description
    properties = MONIKER_SCHEMA["properties"]
    assert properties["moniker_id"]["pattern"] == "^[a-z0-9_]{1,12}$"
    assert "sha3_256(soul_id + alias)[:12]" in properties["moniker_id"]["description"]
    assert properties["alias"]["pattern"] == "^[a-z0-9-]{2,32}$"
    assert "Canonical lowercase id" in properties["alias"]["description"]
    assert "issuer_moniker" in properties["alias"]["description"]
    assert "beneficiary_moniker" in properties["alias"]["description"]
    assert 'slug.replace("_", "-")' in properties["alias"]["description"]
    assert "display_alias" not in MONIKER_SCHEMA["required"]
    assert "case-preserving" in properties["display_alias"]["description"]
    assert "character_anchor" in properties["soul_ref"]["description"]
    assert "immutable" in properties["soul_ref"]["description"]
    assert "hub_id" in MONIKER_SCHEMA["required"]
    assert properties["share_individual"]["enum"] == ["anonymous", "alias", "full"]
    assert properties["share_group"]["enum"] == ["private", "contribute", "open"]
    assert properties["legion"]["enum"] == ["cinema", "code", "world", "open", None]


def test_moniker_sample_matches_derived_id_and_validates() -> None:
    derived = hashlib.sha3_256(b"soul_demo" + b"ash-smith").hexdigest()[:12]
    assert MONIKER["moniker_id"] == derived
    assert MONIKER["display_alias"] == "Ash"
    assert not _errors(MONIKER_SCHEMA, MONIKER)


def test_moniker_sample_without_display_alias_validates() -> None:
    instance = copy.deepcopy(MONIKER)
    del instance["display_alias"]
    assert not _errors(MONIKER_SCHEMA, instance)


def test_null_legion_validates() -> None:
    instance = copy.deepcopy(MONIKER)
    instance["legion"] = None
    assert not _errors(MONIKER_SCHEMA, instance)


def test_bad_alias_charset_fails() -> None:
    instance = copy.deepcopy(MONIKER)
    instance["alias"] = "Ash"
    assert _errors(MONIKER_SCHEMA, instance)

    underscored = copy.deepcopy(MONIKER)
    underscored["alias"] = "ash_smith"
    assert _errors(MONIKER_SCHEMA, underscored)


def test_hyphenated_alias_validates() -> None:
    instance = copy.deepcopy(MONIKER)
    instance["alias"] = "ash-one"
    assert not _errors(MONIKER_SCHEMA, instance)


def test_bad_alias_length_fails() -> None:
    too_short = copy.deepcopy(MONIKER)
    too_short["alias"] = "a"
    assert _errors(MONIKER_SCHEMA, too_short)

    too_long = copy.deepcopy(MONIKER)
    too_long["alias"] = "a" * 33
    assert _errors(MONIKER_SCHEMA, too_long)


def test_invalid_share_individual_enum_fails() -> None:
    instance = copy.deepcopy(MONIKER)
    instance["share_individual"] = "public"
    assert _errors(MONIKER_SCHEMA, instance)


def test_extra_property_fails() -> None:
    instance = copy.deepcopy(MONIKER)
    instance["soul_id"] = "soul_demo"
    assert _errors(MONIKER_SCHEMA, instance)


def test_consensus_invariant_charter_keeps_verbatim_text_and_thresholds() -> None:
    text = (ROOT / "charters" / "consensus-invariant.md").read_text(encoding="utf-8")
    assert CONSENSUS_TEXT in text
    assert ">=2 Souls" in text
    assert ">=0.75" in text
    assert ">=5 hubs" in text
    assert ">=0.80" in text
    assert ">=3 legions" in text
    assert ">=0.90" in text
    assert "30-day recency" in text or "30 days" in text


def test_anti_gaming_charter_keeps_verbatim_text_and_packet7_numbers() -> None:
    text = (ROOT / "charters" / "anti-gaming.md").read_text(encoding="utf-8")
    assert ANTI_GAMING_TEXT in text
    assert "0.5" in text
    assert ">=10% invalid" in text
    assert "24h suspension" in text
    assert ">=25% invalid" in text
    assert ">=50% invalid" in text
    assert "50 shards per hour" in text
    assert "30 days" in text
    assert "<=1% invalid" in text
    assert "10/hr" in text
    assert "100/hr" in text
    assert "500/hr" in text
    assert (
        "Auto-pause is a deterministic threshold trigger (circuit breaker), not a "
        "decision. Resileos observes and reports. The load_shedder pauses. A human "
        "resumes. Scope: flagged node by default. Global only when all nodes breach "
        "simultaneously."
    ) in text
    assert (
        "Node-level pause: automatic on threshold. Global pause: automatic on "
        "all-nodes-breach. Resume: always human. Scope: narrowest possible "
        "(node > hub > global)."
    ) in text
    assert "| Scope | Trigger | Effect | Resume |" in text
    assert "1 node > 25% invalid" in text
    assert "Pauses new dispatch to that node only; in-flight work continues" in text
    assert "all nodes > 25% within 1h" in text
    assert "Pauses all new dispatch" in text
    assert "Human + quorum" in text
