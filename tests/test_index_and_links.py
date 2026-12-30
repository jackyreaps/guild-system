from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlparse

from tests.conftest import INDEX_PATH, ROOT, index_listed_docs

MARKDOWN_LINK = re.compile(r"\[[^\]]*]\(([^)]+)\)")
SKIP_SCHEMES = {"http", "https", "mailto"}


def test_index_lists_every_policy_and_schema_doc() -> None:
    index_text = INDEX_PATH.read_text(encoding="utf-8")
    missing = [path for path in index_listed_docs() if path not in index_text]
    assert not missing, "INDEX.md is missing:\n" + "\n".join(missing)


def _is_external(target: str) -> bool:
    parsed = urlparse(target)
    return parsed.scheme in SKIP_SCHEMES or target.startswith("//")


def _resolve_link(source: Path, target: str) -> Path:
    cleaned = target.split("#", 1)[0].split("?", 1)[0]
    cleaned = unquote(cleaned)
    if cleaned.startswith("/"):
        return (ROOT / cleaned.lstrip("/")).resolve()
    return (source.parent / cleaned).resolve()


def test_internal_relative_markdown_links_resolve() -> None:
    markdown_files = sorted(ROOT.rglob("*.md"))
    failures: list[str] = []
    for source in markdown_files:
        if ".git" in source.parts:
            continue
        text = source.read_text(encoding="utf-8")
        for match in MARKDOWN_LINK.finditer(text):
            raw_target = match.group(1).strip()
            if not raw_target or raw_target.startswith("#") or _is_external(raw_target):
                continue
            resolved = _resolve_link(source, raw_target)
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                failures.append(
                    f"{source.relative_to(ROOT)} -> {raw_target} escapes the repository"
                )
                continue
            if not resolved.exists():
                failures.append(f"{source.relative_to(ROOT)} -> {raw_target} does not exist")
    assert not failures, "broken internal Markdown links:\n" + "\n".join(failures)
