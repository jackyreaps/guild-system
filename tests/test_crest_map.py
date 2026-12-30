from __future__ import annotations

import re

from tests.conftest import CROSS_REPO_MAP_PATH, ROOT, load_json

CREST_UNLOCKS_PATH = ROOT / "schemas" / "crest-unlocks.md"
TIER_QUOTAS_PATH = ROOT / "schemas" / "tier-quotas.md"

CANONICAL_CREST_MAP = {
    "chiron_verified": "2d_articulated",
    "guild_cleared": "25d_physics",
    "guild_master": "3d_high_fidelity",
}

CREST_MAP_ROW = re.compile(
    r"^\|\s*`(?P<key>chiron_verified|guild_cleared|guild_master)`\s*\|\s*`(?P<tier>[^`]+)`\s*\|$",
    re.MULTILINE,
)


def _crest_unlocks_text() -> str:
    return CREST_UNLOCKS_PATH.read_text(encoding="utf-8")


def _parse_crest_map(text: str) -> dict[str, str]:
    marker = "### Canonical `CREST_MAP`"
    start = text.find(marker)
    assert start != -1, "schemas/crest-unlocks.md is missing the canonical CREST_MAP section"
    section = text[start:]
    next_heading = re.search(r"^## ", section[len(marker) :], re.MULTILINE)
    if next_heading:
        section = section[: len(marker) + next_heading.start()]
    parsed = {match.group("key"): match.group("tier") for match in CREST_MAP_ROW.finditer(section)}
    return parsed


def test_crest_unlocks_locks_canonical_crest_map_keys_and_tiers() -> None:
    text = _crest_unlocks_text()
    parsed = _parse_crest_map(text)
    assert parsed == CANONICAL_CREST_MAP
    assert "canonical `CREST_MAP` source parsed by Resileos's `gen_contracts.py`" in text
    assert "render_tier_cap" in text
    assert "schemas/tier-quotas.md" in text


def test_crest_map_unlocks_remain_bounded_by_render_tier_cap() -> None:
    quotas = TIER_QUOTAS_PATH.read_text(encoding="utf-8")
    for tier in ("2d_medallion", "25d_physics", "3d_high_fidelity"):
        assert f"`{tier}`" in quotas, f"tier-quotas.md is missing render_tier_cap value {tier}"
    assert "2d_articulated" not in quotas
    crest_text = _crest_unlocks_text()
    assert "usable only up to the Soul's commitment-tier `render_tier_cap`" in crest_text
    assert "| Visitor | `2d_medallion` |" in crest_text
    assert "`2d_medallion` < `2d_articulated` < `25d_physics` < `3d_high_fidelity`" in crest_text


def test_cross_repo_map_notes_crest_map_contract_readers() -> None:
    payload = load_json(CROSS_REPO_MAP_PATH)
    assert isinstance(payload, dict)
    entries = {entry["path"]: entry for entry in payload["files"]}
    crest_entry = entries["schemas/crest-unlocks.md"]
    assert "gen_contracts.py" in crest_entry["resileos"]
    assert "contracts.py" in crest_entry["resileos"]
    notes = crest_entry["notes"]
    for key, tier in CANONICAL_CREST_MAP.items():
        assert key in notes
        assert tier in notes
    assert "render_tier_cap" in notes
