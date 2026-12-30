"""Unit tests for the resume parser and skill cleaner.

Run from the project root:  python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cleaner import SkillCleaner
from parser import parse_candidate_record


class TestSkillNormalization(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cleaner = SkillCleaner()

    def test_alias_mapping(self):
        # 'Py', 'python3', and 'PYTHON' all normalize to the same skill.
        for variant in ("Py", "python3", "PYTHON", " python "):
            self.assertEqual(
                self.cleaner.normalize_skill(variant), ("python", 1), variant
            )
        self.assertEqual(self.cleaner.normalize_skill("js"), ("javascript", 2))
        self.assertEqual(self.cleaner.normalize_skill("reactjs"), ("react", 3))
        self.assertEqual(self.cleaner.normalize_skill("React.js"), ("react", 3))

    def test_deduplication(self):
        parsed = parse_candidate_record(
            {
                "name": "Synthetic Candidate",
                "skills": ["Py", "python3", "PYTHON", "SQL", "sql"],
                "years_experience": 3,
            }
        )
        cleaned = self.cleaner.clean_candidate(parsed)
        self.assertEqual(
            cleaned["skills"],
            [
                {"skill_name": "python", "skill_id": 1},
                {"skill_name": "sql", "skill_id": 4},
            ],
        )

    def test_missing_fields_do_not_crash(self):
        for record in (
            {},
            {"name": "", "skills": [], "years_experience": None},
            {"skills": "js, reactjs"},
            "malformed row",
            None,
        ):
            parsed = parse_candidate_record(record)
            cleaned = self.cleaner.clean_candidate(parsed)
            self.assertIn("flags", cleaned)
        missing = parse_candidate_record({"skills": []})
        self.assertIn("missing_name", missing["flags"])
        self.assertIn("missing_skills", missing["flags"])

    def test_unknown_skills_are_logged_not_dropped(self):
        cleaned, report = self.cleaner.clean_dataset(
            [
                {
                    "name": "Synthetic Candidate",
                    "skills": ["python", "underwater basket weaving"],
                    "years_experience": 1,
                }
            ]
        )
        self.assertEqual(cleaned[0]["unknown_skills"], ["underwater basket weaving"])
        self.assertEqual(report["total_candidates"], 1)
        self.assertEqual(report["percent_skills_matched"], 50.0)
        self.assertEqual(
            report["unknown_skills"],
            [{"skill": "underwater basket weaving", "count": 1}],
        )

    def test_years_experience_parsing(self):
        self.assertEqual(
            parse_candidate_record({"years_experience": "3 years"})[
                "years_experience"
            ],
            3,
        )
        self.assertEqual(
            parse_candidate_record({"years_experience": "5+ yrs"})[
                "years_experience"
            ],
            5,
        )
        self.assertIsNone(
            parse_candidate_record({"years_experience": "lots"})["years_experience"]
        )


if __name__ == "__main__":
    unittest.main()
