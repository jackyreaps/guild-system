from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

POLICY_DIRS = (
    "foundation",
    "charters",
    "operations",
    "matrices",
    "reference",
)
SCHEMA_DIR = ROOT / "schemas"
REGISTRY_DIR = SCHEMA_DIR / "registry"
EXAMPLES_DIR = ROOT / "examples"
INDEX_PATH = ROOT / "INDEX.md"
CROSS_REPO_MAP_PATH = ROOT / "cross-repo-map.json"

GUILD_ID_PATTERN = r"^[a-z0-9_]{1,64}$"
RESILEOS_COMMIT = "cf18f2dacb428f104cddea0f89d9284cc79a8872"
ALLOWED_MAP_STATUSES = {"aligned", "drifted", "planned", "policy_only"}


def repo_path(*parts: str) -> Path:
    return ROOT.joinpath(*parts)


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def iter_json_files() -> list[Path]:
    files = sorted(SCHEMA_DIR.glob("*.json"))
    files.extend(sorted(REGISTRY_DIR.glob("*.json")))
    files.extend(sorted(EXAMPLES_DIR.glob("*.json")))
    files.append(CROSS_REPO_MAP_PATH)
    return files


def iter_schema_files() -> list[Path]:
    return sorted(SCHEMA_DIR.glob("*.json"))


def tracked_policy_schema_example_files() -> list[str]:
    paths: list[str] = []
    for directory in POLICY_DIRS:
        for path in sorted((ROOT / directory).glob("*")):
            if path.is_file():
                paths.append(path.relative_to(ROOT).as_posix())
    for path in sorted(SCHEMA_DIR.glob("*")):
        if path.is_file():
            paths.append(path.relative_to(ROOT).as_posix())
    for path in sorted(REGISTRY_DIR.glob("*")):
        if path.is_file():
            paths.append(path.relative_to(ROOT).as_posix())
    for path in sorted(EXAMPLES_DIR.glob("*")):
        if path.is_file():
            paths.append(path.relative_to(ROOT).as_posix())
    return paths


def index_listed_docs() -> list[str]:
    listed: list[str] = []
    for directory in (*POLICY_DIRS, "schemas"):
        for path in sorted((ROOT / directory).glob("*")):
            if path.is_file():
                listed.append(path.relative_to(ROOT).as_posix())
    for path in sorted(REGISTRY_DIR.glob("*")):
        if path.is_file():
            listed.append(path.relative_to(ROOT).as_posix())
    return listed
