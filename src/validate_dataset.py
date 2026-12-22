"""Validate the Week 1 sample dataset.

Loads ``data/jobs.csv`` and ``data/candidates.csv`` with pandas and checks
the acceptance criteria for the task. Run from the repository root:

    python src/validate_dataset.py
"""

import re
import sys
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_PATTERN = re.compile(r"(\+?\d[\d\s-]{8,}\d)")


def check(frame: pd.DataFrame, id_column: str, label: str) -> list:
    problems = []
    if len(frame) < 20:
        problems.append(f"{label}: only {len(frame)} records, need at least 20")
    if frame[id_column].duplicated().any():
        problems.append(f"{label}: duplicate values in {id_column}")
    empty_skills = frame["skills"].isna() | (frame["skills"].str.strip() == "")
    if empty_skills.any():
        problems.append(f"{label}: {empty_skills.sum()} records have no skills")
    text = " ".join(frame.astype(str).values.ravel())
    if EMAIL_PATTERN.search(text):
        problems.append(f"{label}: an email address was found in the data")
    if PHONE_PATTERN.search(text):
        problems.append(f"{label}: a phone-number-like value was found")
    return problems


def main() -> int:
    jobs = pd.read_csv(DATA_DIR / "jobs.csv")
    candidates = pd.read_csv(DATA_DIR / "candidates.csv")

    problems = check(jobs, "job_id", "jobs.csv")
    problems += check(candidates, "candidate_id", "candidates.csv")

    print(f"jobs.csv:       {len(jobs)} job posts")
    print(f"candidates.csv: {len(candidates)} candidate profiles")

    job_skills = {s.strip() for skills in jobs["skills"]
                  for s in skills.split(";")}
    candidate_skills = {s.strip() for skills in candidates["skills"]
                        for s in skills.split(";")}
    print(f"Unique job skills:       {len(job_skills)}")
    print(f"Unique candidate skills: {len(candidate_skills)}")
    print(f"Skills in both sets:     {len(job_skills & candidate_skills)}")

    if problems:
        print("\nValidation FAILED:")
        for problem in problems:
            print(f"  - {problem}")
        return 1

    print("\nValidation passed: dataset meets the Week 1 criteria.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
