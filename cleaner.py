"""Normalize parsed candidate skills against a canonical taxonomy.

Normalization happens in exactly one place, in this order:
lowercase -> trim -> strip punctuation/spacing -> alias lookup -> skill ID.
The taxonomy lives in skill_aliases.json, never hardcoded here. Unknown
skills are logged in the data-quality report, never silently dropped.
Output is deterministic: same input always produces the same cleaned output.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from parser import load_candidates, parse_candidates

DEFAULT_ALIASES_PATH = Path(__file__).with_name("skill_aliases.json")


def normalize_key(raw_skill: str) -> str:
    """Reduce a raw skill to its lookup key.

    Lowercases, trims, and removes spacing and punctuation such as dots,
    hyphens, and underscores, so "React.js", "react-js", and "REACTJS"
    all reduce to "reactjs". Plus/hash are kept so "c++" stays distinct
    from "c".
    """
    key = str(raw_skill).strip().lower()
    key = re.sub(r"[\s._\-/]+", "", key)
    return key


class SkillCleaner:
    """Maps raw skill variants to canonical skills and stable skill IDs."""

    def __init__(self, aliases_path: str | Path = DEFAULT_ALIASES_PATH) -> None:
        with Path(aliases_path).open(encoding="utf-8") as handle:
            taxonomy = json.load(handle)["canonical_skills"]
        self._lookup: dict[str, tuple[str, int]] = {}
        for canonical, info in taxonomy.items():
            skill_id = int(info["id"])
            self._lookup[normalize_key(canonical)] = (canonical, skill_id)
            for alias in info.get("aliases", []):
                self._lookup[normalize_key(alias)] = (canonical, skill_id)

    def normalize_skill(self, raw_skill: str) -> tuple[str, int] | None:
        """Return (canonical_skill, skill_id), or None if unknown."""
        return self._lookup.get(normalize_key(raw_skill))

    def clean_candidate(self, parsed: dict[str, Any]) -> dict[str, Any]:
        """Clean one parsed candidate: normalize, map to IDs, deduplicate."""
        matched: dict[str, int] = {}
        unknown: list[str] = []
        for raw_skill in parsed.get("raw_skills", []):
            result = self.normalize_skill(raw_skill)
            if result is None:
                unknown.append(str(raw_skill).strip())
            else:
                canonical, skill_id = result
                matched[canonical] = skill_id
        skills = [
            {"skill_name": name, "skill_id": matched[name]}
            for name in sorted(matched, key=lambda name: matched[name])
        ]
        return {
            "name": parsed.get("name"),
            "years_experience": parsed.get("years_experience"),
            "skills": skills,
            "unknown_skills": sorted(set(unknown)),
            "flags": list(parsed.get("flags", [])),
        }

    def clean_dataset(
        self, records: Any
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        """Clean raw records and build a data-quality report.

        Returns (cleaned_candidates, report). The report includes total
        candidates, total/matched skill mentions, % skills matched, the
        unknown skills with counts, and how many records were flagged.
        """
        parsed_records = (
            records
            if records and isinstance(records[0], dict) and "raw_skills" in records[0]
            else parse_candidates(records)
        )
        cleaned = [self.clean_candidate(parsed) for parsed in parsed_records]

        total_mentions = sum(len(p.get("raw_skills", [])) for p in parsed_records)
        unknown_counter: Counter[str] = Counter()
        for parsed in parsed_records:
            for raw_skill in parsed.get("raw_skills", []):
                if self.normalize_skill(raw_skill) is None:
                    unknown_counter[str(raw_skill).strip()] += 1
        unknown_mentions = sum(unknown_counter.values())
        matched_mentions = total_mentions - unknown_mentions
        percent_matched = (
            round(100 * matched_mentions / total_mentions, 2)
            if total_mentions
            else 100.0
        )
        report = {
            "total_candidates": len(cleaned),
            "total_skill_mentions": total_mentions,
            "matched_skill_mentions": matched_mentions,
            "percent_skills_matched": percent_matched,
            "unknown_skills": [
                {"skill": skill, "count": unknown_counter[skill]}
                for skill in sorted(unknown_counter)
            ],
            "flagged_records": sum(1 for c in cleaned if c["flags"]),
        }
        return cleaned, report


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean candidate skills.")
    parser.add_argument("input", help="Input JSON/CSV candidate file")
    parser.add_argument(
        "--aliases", default=str(DEFAULT_ALIASES_PATH), help="skill_aliases.json path"
    )
    parser.add_argument(
        "--output", default="cleaned_candidates.json", help="Cleaned dataset output"
    )
    parser.add_argument(
        "--report", default="data_quality_report.json", help="Report output"
    )
    args = parser.parse_args()

    cleaner = SkillCleaner(args.aliases)
    cleaned, report = cleaner.clean_dataset(load_candidates(args.input))
    Path(args.output).write_text(
        json.dumps(cleaned, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    Path(args.report).write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"Cleaned {report['total_candidates']} candidates; "
        f"{report['percent_skills_matched']}% of skill mentions matched; "
        f"{len(report['unknown_skills'])} unknown skill(s) logged."
    )


if __name__ == "__main__":
    main()
