"""Deterministic skill extraction from free text.

Pipeline: lowercase -> safe token matching with lookarounds (longest
alias first, so multi-word skills like "machine learning" win) ->
canonical skills, unique and sorted for stable downstream comparison.
Unknown words are ignored, never invented. No LLM calls and no external
APIs: same input, same output.

The taxonomy lives in ``data/taxonomy.json`` (canonical skill -> aliases)
so reviewers can diff it; if that file is missing, the identical
``TAXONOMY`` dict from :mod:`src.matcher.taxonomy` is used.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from . import TAXONOMY

_DEFAULT_TAXONOMY_PATH = (
    Path(__file__).resolve().parents[3] / "data" / "taxonomy.json"
)

# Bare forms that are ordinary English words/letters. They only match via
# an unambiguous alias ("golang", "r programming"), never on their own,
# so prose like "go to market" or the letter "r" cannot false-positive.
_NEVER_BARE = {"go", "r"}


@dataclass
class SkillExtraction:
    """Typed result of one extraction (dataclass typing, no dependency)."""

    canonical_skills: list[str] = field(default_factory=list)
    # Audit trail: raw alias as matched -> canonical skill.
    matched_aliases: dict[str, str] = field(default_factory=dict)
    # Same information grouped the other way: canonical -> aliases found.
    alias_groups: dict[str, list[str]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _load_taxonomy() -> dict[str, list[str]]:
    try:
        with _DEFAULT_TAXONOMY_PATH.open(encoding="utf-8") as handle:
            data = json.load(handle)
        if isinstance(data, dict) and data:
            return {str(k): [str(a) for a in v] for k, v in data.items()}
    except (OSError, ValueError):
        pass
    return TAXONOMY


def _alias_pattern(alias: str) -> re.Pattern[str]:
    """Compile a safe-token pattern for one alias.

    Custom lookarounds instead of naive ``\\b``: boundaries are "not a
    letter/digit/plus/hash" (plus a dot on the left), so "Java" does not
    match inside "JavaScript", "js" does not match inside "React.js",
    while symbol tokens like "C++", "C#", ".NET" and "Node.js" still
    match as whole skills. Spaces and hyphens inside an alias match
    flexibly, so "machine learning" also matches "machine-learning".
    """
    parts = [
        re.escape(part)
        for part in re.split(r"[\s\-]+", alias.strip().lower())
        if part
    ]
    body = r"[\s\-]+".join(parts)
    return re.compile(rf"(?<![a-z0-9+#.]){body}(?![a-z0-9+#])")


def _build_matchers(
    taxonomy: dict[str, list[str]],
) -> list[tuple[str, str, re.Pattern[str]]]:
    """(canonical, alias, pattern) triples, longest alias first."""
    matchers: list[tuple[str, str, re.Pattern[str]]] = []
    for canonical, aliases in taxonomy.items():
        # The canonical name itself is always matchable (except bare
        # short tokens in _NEVER_BARE).
        names = [canonical.replace("-", " "), canonical, *aliases]
        seen: set[str] = set()
        for name in names:
            key = name.strip().lower()
            if key and key not in seen and key not in _NEVER_BARE:
                seen.add(key)
                matchers.append((canonical, key, _alias_pattern(key)))
    matchers.sort(key=lambda item: len(item[1]), reverse=True)
    return matchers


_MATCHERS = _build_matchers(_load_taxonomy())


def extract_skills_detailed(
    text: str, taxonomy: dict[str, list[str]] | None = None
) -> SkillExtraction:
    """Typed extraction; see :func:`extract_skills` for the dict shape."""
    if not text or not isinstance(text, str):
        return SkillExtraction()
    matchers = _MATCHERS if taxonomy is None else _build_matchers(taxonomy)
    lowered = text.lower()

    matched_aliases: dict[str, str] = {}
    alias_groups: dict[str, list[str]] = {}
    for canonical, alias, pattern in matchers:
        if pattern.search(lowered):
            matched_aliases[alias] = canonical
            alias_groups.setdefault(canonical, []).append(alias)

    return SkillExtraction(
        canonical_skills=sorted(alias_groups),
        matched_aliases=dict(sorted(matched_aliases.items())),
        alias_groups={key: sorted(alias_groups[key]) for key in sorted(alias_groups)},
    )


def extract_skills(
    text: str, taxonomy: dict[str, list[str]] | None = None
) -> dict[str, Any]:
    """Extract canonical skills from free text.

    Returns ``{"canonical_skills": [...], "matched_aliases": {...},
    "alias_groups": {...}}`` where ``canonical_skills`` is unique and
    sorted, ``matched_aliases`` records raw alias -> canonical skill for
    audit, and ``alias_groups`` groups aliases by canonical skill.
    Empty or garbage input returns empty results, never crashes.
    """
    return extract_skills_detailed(text, taxonomy).to_dict()
