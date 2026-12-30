"""Canonical skill taxonomy: canonical skill -> list of aliases.

The same taxonomy is exported to ``data/taxonomy.json`` (reviewers can diff
it there) with::

    python -m src.matcher.taxonomy --export data/taxonomy.json

Canonical keys are lowercase and hyphenated (for example
``machine-learning``). Coverage spans ML, Data, Backend, Frontend, DevOps,
Web, and Cloud skills: 60+ canonical skills and 80+ aliases.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

TAXONOMY: dict[str, list[str]] = {
    # --- Programming languages ---
    "python": ["py", "python3", "py3"],
    "javascript": ["js", "ecmascript"],
    "typescript": ["ts"],
    "java": ["core java"],
    "cpp": ["c++", "cplusplus"],
    "csharp": ["c#", "c sharp"],
    "go": ["golang"],
    "rust": ["rustlang"],
    "php": ["php8"],
    "ruby": ["ruby on rails", "rails"],
    "kotlin": ["kotlin android"],
    "swift": ["swift ios"],
    "scala": ["scala jvm"],
    "r": ["r programming"],
    # --- Frontend / Web ---
    "html": ["html5"],
    "css": ["css3"],
    "react": ["reactjs", "react.js", "react js"],
    "angular": ["angularjs", "angular.js"],
    "vue": ["vuejs", "vue.js"],
    "nodejs": ["node", "node.js", "node js"],
    "express": ["expressjs", "express.js"],
    "next-js": ["nextjs", "next.js"],
    "tailwind-css": ["tailwind", "tailwindcss"],
    "redux": ["redux toolkit"],
    # --- Backend ---
    "django": ["django rest framework", "drf"],
    "flask": ["flask api"],
    "fastapi": ["fast api"],
    "spring-boot": ["spring boot", "spring"],
    "laravel": ["laravel php"],
    "dotnet": [".net", "asp.net", "dotnet core"],
    "rest-api": ["rest", "restful", "restful api"],
    "graphql": ["graph ql"],
    "microservices": ["micro services", "microservice architecture"],
    # --- Data ---
    "sql": ["structured query language"],
    "postgresql": ["postgres", "psql"],
    "mysql": ["my sql"],
    "sqlite": ["sqlite3"],
    "mongodb": ["mongo", "mongo db"],
    "redis": ["redis cache"],
    "elasticsearch": ["elastic search", "es"],
    "data-analysis": ["data analytics", "analytics"],
    "data-engineering": ["data engineer"],
    "etl": ["etl pipelines", "extract transform load"],
    "data-warehousing": ["data warehouse", "data warehousing"],
    "apache-spark": ["spark", "pyspark"],
    "apache-kafka": ["kafka"],
    "apache-airflow": ["airflow"],
    "hadoop": ["hdfs", "apache hadoop"],
    "pandas": ["pd"],
    "numpy": ["np"],
    "tableau": ["tableau desktop"],
    "power-bi": ["powerbi", "power bi"],
    "excel": ["ms excel", "microsoft excel", "spreadsheets"],
    # --- ML / AI ---
    "machine-learning": ["ml", "machine learning"],
    "deep-learning": ["dl", "deep learning", "neural networks"],
    "natural-language-processing": ["nlp", "natural language processing"],
    "computer-vision": ["cv", "computer vision", "image processing"],
    "scikit-learn": ["sklearn", "scikit learn"],
    "tensorflow": ["tf", "tensor flow"],
    "pytorch": ["torch", "py torch"],
    "statistics": ["stats", "statistical analysis"],
    # --- DevOps / Cloud ---
    "git": ["github", "version control"],
    "docker": ["containers", "containerization"],
    "kubernetes": ["k8s"],
    "aws": ["amazon web services"],
    "azure": ["microsoft azure"],
    "google-cloud": ["gcp", "google cloud platform"],
    "linux": ["linux shell", "bash", "shell scripting"],
    "ci-cd": ["cicd", "continuous integration", "continuous delivery"],
    "terraform": ["iac", "infrastructure as code"],
    "jenkins": ["jenkins ci"],
    # --- Practice / soft skills ---
    "testing": ["unit testing", "pytest", "test automation"],
    "communication": ["communications", "verbal communication"],
    "agile": ["scrum", "agile methodology"],
}

# Stable numeric IDs, assigned alphabetically so they never depend on
# dict insertion order.
SKILL_IDS: dict[str, int] = {
    canonical: index + 1 for index, canonical in enumerate(sorted(TAXONOMY))
}


def export_taxonomy(path: str | Path) -> Path:
    """Write TAXONOMY to ``path`` as JSON (canonical -> aliases)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(TAXONOMY, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Export the skill taxonomy.")
    parser.add_argument(
        "--export",
        required=True,
        help="Output JSON path, e.g. data/taxonomy.json",
    )
    args = parser.parse_args()
    written = export_taxonomy(args.export)
    alias_count = sum(len(aliases) for aliases in TAXONOMY.values())
    print(
        f"Wrote {len(TAXONOMY)} canonical skills and {alias_count} aliases "
        f"to {written}"
    )


if __name__ == "__main__":
    main()
