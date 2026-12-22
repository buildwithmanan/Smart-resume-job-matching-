# Smart Resume-to-Job Matching Assistant

A Python machine-learning project that will match candidate profiles to suitable
job posts by comparing their skills. The project is being built step by step
during the Placement.pk Applied AI & Machine Learning virtual internship,
with a focus on Pakistani graduates entering the job market.

Week 1 sets up the project foundation: a clean repository structure, a
reproducible Python environment, and a small sample dataset of job posts and
candidate profiles that later weeks will use for skill extraction, matching,
and ranking.

## Project structure

```text
smart-resume-job-matching/
├── data/
│   ├── jobs.csv            # 24 sample job posts with required skills
│   └── candidates.csv      # 24 sample candidate profiles with skills
├── notebooks/
│   └── 01_explore_sample_data.ipynb
├── src/
│   ├── generate_sample_data.py
│   └── validate_dataset.py
├── .gitignore
├── README.md
└── requirements.txt
```

## How to run

Requires Python 3.11 or newer.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Regenerate the sample dataset
python src/generate_sample_data.py

# 4. Validate the dataset
python src/validate_dataset.py
```

The validation script loads both CSV files with pandas and checks that:

- there are at least 20 job posts and 20 candidate profiles,
- every record has a non-empty `skills` field,
- IDs are unique, and
- no email addresses or phone numbers appear in the data.

## Sample dataset

| File | Records | Key fields |
| --- | --- | --- |
| `data/jobs.csv` | 24 job posts | `job_id`, `title`, `company`, `location`, `experience_level`, `skills`, `description` |
| `data/candidates.csv` | 24 candidate profiles | `candidate_id`, `headline`, `location`, `experience_years`, `education`, `skills`, `summary` |

Skills are stored as semicolon-separated values (for example,
`python; sql; pandas`) so they are easy to split into lists during matching.

## Data privacy note

All records in this dataset are fictional and were created only for learning
and development. Candidate profiles use anonymous IDs instead of names, and
the data contains no real personal information — no real names, email
addresses, phone numbers, or CVs. Real user data must never be committed to
this repository.

## Roadmap

- **Week 1:** Project setup, sample dataset, matching pipeline design
- **Later weeks:** Skill extraction, semantic search with embeddings, hybrid
  ranking with scikit-learn, explainable match scores, and a FastAPI service

## Author

Abdul Manan — AI / ML Engineering Intern, Placement.pk Virtual Internship
(Track ID: PK-AI-SYS-2026)
