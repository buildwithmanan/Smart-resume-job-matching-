"""List-returning wrapper around the taxonomy normalizer.

``extract_skills(text, taxonomy) -> list[str]`` returns canonical skill
names deduplicated and sorted by their stable skill ID, for callers that
only need the canonical list. The full result (including which aliases
matched) is available from
:func:`src.matcher.taxonomy.normalizer.extract_skills`.
"""

from __future__ import annotations

from .taxonomy import SKILL_IDS
from .taxonomy.normalizer import extract_skills as _extract_skills_detailed


def extract_skills(
    text: str, taxonomy: dict[str, list[str]] | None = None
) -> list[str]:
    """Return canonical skills found in ``text``, sorted by skill ID."""
    result = _extract_skills_detailed(text, taxonomy)
    return sorted(
        result["canonical_skills"], key=lambda name: SKILL_IDS.get(name, 10**9)
    )
