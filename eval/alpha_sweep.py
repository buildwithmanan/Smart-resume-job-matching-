"""Alpha sweep on synthetic golden pairs (Week 2 golden-set design).

Four jobs, each with candidates labeled 0-3 by the Week 2 rubric.
Reports NDCG@10 per alpha so the chosen alpha is evidence-based.
Run: python -m eval.alpha_sweep
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.matcher.scorer import hybrid_score

JOBS = [
    {
        "skills": ["python", "fastapi", "postgresql", "pytest"],
        "text": "Backend engineer building REST APIs with Python FastAPI "
                "PostgreSQL and automated tests",
        "candidates": [
            (3, ["Python", "FastAPI", "Postgres", "Pytest"],
             "Built REST APIs in Python with FastAPI and PostgreSQL, "
             "pytest coverage on every endpoint"),
            (2, ["Python", "Flask", "MySQL"],
             "Python backend developer, Flask services and MySQL schemas"),
            (1, ["Python", "Pandas", "NumPy"],
             "Data analysis in Python with Pandas and NumPy notebooks"),
            (0, ["Java", "Spring Boot", "Oracle"],
             "Backend engineer with Java Spring Boot and Oracle database"),
            (2, ["JS", "Node.js", "PostgreSQL"],
             "API developer using Node.js and PostgreSQL, some Python scripts"),
            (1, ["Python", "FastAPI", "PostgreSQL", "Pytest", "Docker",
                 "Kubernetes", "React", "Kafka", "Spark"],
             "Skills list only, no projects or roles described"),
        ],
    },
    {
        "skills": ["machine-learning", "python", "scikit-learn", "sql"],
        "text": "ML engineer training models with Python scikit-learn and SQL "
                "feature pipelines",
        "candidates": [
            (3, ["ML", "Python", "sklearn", "SQL"],
             "Machine learning models in Python, sklearn pipelines, SQL features"),
            (2, ["Python", "TensorFlow", "SQL"],
             "Deep learning with TensorFlow, Python and SQL data prep"),
            (1, ["Excel", "Power BI"],
             "Business reporting with Excel dashboards and Power BI"),
            (0, ["React", "CSS", "HTML"],
             "Frontend developer building React interfaces with CSS"),
            (2, ["Python", "scikit-learn", "Pandas"],
             "sklearn classification models and Pandas analysis in Python"),
            (0, ["Data Engineer", "Excel", "Power BI"],
             "Data Engineer title, reporting in Excel and Power BI only"),
        ],
    },
    {
        "skills": ["react", "javascript", "css", "html"],
        "text": "Frontend developer building React interfaces with JavaScript "
                "CSS and HTML",
        "candidates": [
            (3, ["React.js", "JS", "CSS", "HTML"],
             "React applications with JavaScript, responsive CSS layouts"),
            (2, ["Vue", "JavaScript", "CSS"],
             "Vue frontend work, JavaScript and CSS styling"),
            (1, ["Java", "Spring"],
             "Java backend services with Spring framework"),
            (0, ["Python", "Django", "PostgreSQL"],
             "Django backend APIs with PostgreSQL database"),
            (2, ["React", "TypeScript", "HTML"],
             "React components in TypeScript with semantic HTML"),
            (1, ["WordPress", "PHP"],
             "WordPress sites and PHP theme customization"),
        ],
    },
    {
        "skills": ["spark", "kafka", "airflow", "python"],
        "text": "Data engineer building Spark and Kafka pipelines orchestrated "
                "with Airflow in Python",
        "candidates": [
            (3, ["Apache Spark", "Kafka", "Airflow", "Python"],
             "Spark streaming pipelines, Kafka topics, Airflow DAGs in Python"),
            (2, ["Spark", "Python", "SQL"],
             "Spark batch jobs in Python with SQL transformations"),
            (1, ["SQL", "Excel"],
             "SQL queries and Excel reporting for operations team"),
            (0, ["React", "Node.js"],
             "Full stack web apps with React and Node.js"),
            (2, ["Kafka", "Airflow", "Java"],
             "Kafka consumers and Airflow scheduling, Java services"),
            (1, ["Python", "Pandas"],
             "Python scripts and Pandas data cleaning"),
        ],
    },
]


def ndcg_at_k(ranked_labels, k=10):
    dcg = sum(
        (2 ** label - 1) / math.log2(rank + 2)
        for rank, label in enumerate(ranked_labels[:k])
    )
    ideal = sorted(ranked_labels, reverse=True)[:k]
    idcg = sum(
        (2 ** label - 1) / math.log2(rank + 2)
        for rank, label in enumerate(ideal)
    )
    return dcg / idcg if idcg else 0.0


def sweep(alphas=(0.4, 0.5, 0.6, 0.7)):
    results = {}
    for alpha in alphas:
        per_job = []
        for job in JOBS:
            scored = [
                (hybrid_score(skills, job["skills"], text, job["text"], alpha),
                 label)
                for label, skills, text in job["candidates"]
            ]
            ranked = [label for _, label in
                      sorted(scored, key=lambda item: -item[0])]
            per_job.append(ndcg_at_k(ranked))
        results[alpha] = sum(per_job) / len(per_job)
    return results


if __name__ == "__main__":
    for alpha, value in sweep().items():
        print(f"alpha={alpha:.1f}  NDCG@10={value:.4f}")
