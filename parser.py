"""Parse messy candidate/resume records into structured fields.

The parser is deliberately defensive: missing names, empty skill lists,
malformed rows, and odd years_experience values are flagged on the record
instead of crashing the pipeline. Only synthetic data should be used.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any


def _parse_years(value: Any) -> tuple[float | int | None, bool]:
    """Return (years_experience, is_valid).

    Accepts numbers and strings such as "3", "3.5 years", or "5+ yrs".
    Missing values return (None, False); unparseable values do the same so
    the caller can flag the record rather than crash.
    """
    if value is None or (isinstance(value, str) and not value.strip()):
        return None, False
    if isinstance(value, bool):  # bool is an int subclass; never valid here
        return None, False
    if isinstance(value, (int, float)):
        years = value
    elif isinstance(value, str):
        match = re.search(r"\d+(?:\.\d+)?", value)
        if not match:
            return None, False
        years = float(match.group())
    else:
        return None, False
    if years < 0:
        return None, False
    return (int(years) if float(years).is_integer() else years), True


def _parse_skills(value: Any) -> list[str]:
    """Return raw skill strings from a list or a delimited string."""
    if value is None:
        return []
    if isinstance(value, str):
        parts = re.split(r"[,;|/]", value)
        return [part.strip() for part in parts if part.strip()]
    if isinstance(value, (list, tuple, set)):
        return [str(item).strip() for item in value if str(item).strip()]
    return [str(value).strip()] if str(value).strip() else []


def parse_candidate_record(record: Any) -> dict[str, Any]:
    """Extract name, raw skills, and years_experience from one record.

    The returned dict always has the same shape. Problems are reported in
    ``flags`` (for example ``missing_name``) instead of raising.
    """
    if not isinstance(record, dict):
        return {
            "name": None,
            "raw_skills": [],
            "years_experience": None,
            "flags": ["malformed_record"],
        }

    flags: list[str] = []

    raw_name = record.get("name")
    name = str(raw_name).strip() if raw_name is not None else ""
    if not name:
        name = None
        flags.append("missing_name")

    raw_skills = _parse_skills(record.get("skills", record.get("raw_skills")))
    if not raw_skills:
        flags.append("missing_skills")

    years, years_valid = _parse_years(
        record.get("years_experience", record.get("experience_years"))
    )
    if not years_valid:
        flags.append("missing_or_invalid_years_experience")

    return {
        "name": name,
        "raw_skills": raw_skills,
        "years_experience": years,
        "flags": flags,
    }


def parse_candidates(records: Any) -> list[dict[str, Any]]:
    """Parse a list of records, or a dict with a ``candidates`` list."""
    if isinstance(records, dict):
        records = records.get("candidates", [])
    if not isinstance(records, list):
        return [parse_candidate_record(records)]
    return [parse_candidate_record(record) for record in records]


def load_candidates(path: str | Path) -> list[dict[str, Any]]:
    """Load candidate records from a JSON or CSV file and parse them."""
    path = Path(path)
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8") as handle:
            return parse_candidates(list(csv.DictReader(handle)))
    with path.open(encoding="utf-8") as handle:
        return parse_candidates(json.load(handle))
