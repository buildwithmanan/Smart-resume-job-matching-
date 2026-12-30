"""Pytest cases for the skill normalizer (15+ required).

Run from the project root:  python -m pytest tests/test_normalizer.py -v
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.matcher.normalizer import extract_skills as extract_skills_list
from src.matcher.taxonomy import TAXONOMY
from src.matcher.taxonomy.normalizer import extract_skills


def skills(text):
    return extract_skills(text)["canonical_skills"]


def test_js_alias_and_casing():
    assert skills("JS") == ["javascript"]
    assert skills("javascript") == ["javascript"]
    assert skills("JavaScript") == ["javascript"]


def test_react_punctuation_variants():
    assert skills("React.js") == ["react"]
    assert skills("reactjs") == ["react"]
    assert skills("React.js,") == ["react"]


def test_ml_and_multiword_machine_learning():
    assert skills("ML") == ["machine-learning"]
    assert skills("machine learning") == ["machine-learning"]
    assert skills("Machine-Learning") == ["machine-learning"]


def test_postgres_and_k8s_aliases():
    assert skills("Postgres") == ["postgresql"]
    assert skills("K8s") == ["kubernetes"]


def test_java_does_not_match_inside_javascript():
    assert skills("JavaScript") == ["javascript"]
    assert skills("Java and JavaScript") == ["java", "javascript"]


def test_duplicates_removed_unique_sorted():
    assert skills("Python, JS, python3, PYTHON, js") == ["javascript", "python"]
    assert skills("SQL, Python, sql") == ["python", "sql"]


def test_empty_input_returns_empty():
    assert extract_skills("")["canonical_skills"] == []
    assert extract_skills("")["matched_aliases"] == {}
    assert extract_skills("   ")["canonical_skills"] == []


def test_garbage_input_never_crashes():
    assert skills("!!! ??? xyzzy plugh") == []
    assert extract_skills(None)["canonical_skills"] == []


def test_unknown_skills_ignored_not_invented():
    assert skills("Python and underwater basket weaving") == ["python"]


def test_matched_aliases_reported():
    result = extract_skills("Py and python3 with ML")
    assert result["canonical_skills"] == ["machine-learning", "python"]
    # Audit trail: raw alias -> canonical skill.
    assert result["matched_aliases"]["py"] == "python"
    assert result["matched_aliases"]["ml"] == "machine-learning"
    assert "py" in result["alias_groups"]["python"]


def test_casing_and_trailing_punctuation():
    assert skills("PYTHON.") == ["python"]
    assert skills("(Docker); [Kubernetes]") == ["docker", "kubernetes"]


def test_multiword_skills():
    assert skills("data analysis and data warehousing") == [
        "data-analysis",
        "data-warehousing",
    ]
    assert skills("natural language processing") == [
        "natural-language-processing"
    ]


def test_plus_and_hash_skills():
    assert skills("C++ and C#") == ["cpp", "csharp"]


def test_dotnet_and_nodejs_symbol_tokens():
    assert skills(".NET and Node.js") == ["dotnet", "nodejs"]
    assert skills("ASP.NET with nodejs") == ["dotnet", "nodejs"]


def test_short_tokens_do_not_false_positive():
    assert skills("go to market with letter r") == []
    assert skills("Golang and R programming") == ["go", "r"]


def test_taxonomy_size_and_json_parity():
    assert len(TAXONOMY) >= 60
    assert sum(len(aliases) for aliases in TAXONOMY.values()) >= 80
    taxonomy_json = (
        Path(__file__).resolve().parents[1] / "data" / "taxonomy.json"
    )
    exported = json.loads(taxonomy_json.read_text(encoding="utf-8"))
    assert exported == TAXONOMY


def test_canonical_keys_lowercase_hyphenated():
    for canonical in TAXONOMY:
        assert canonical == canonical.lower()
        assert " " not in canonical


def test_list_wrapper_sorted_by_skill_id():
    from src.matcher.taxonomy import SKILL_IDS

    result = extract_skills_list("Kubernetes, Python, JS")
    assert result == sorted(result, key=lambda name: SKILL_IDS[name])
    assert set(result) == {"kubernetes", "python", "javascript"}


def test_sample_resumes_extract_expected_skills():
    sample_dir = (
        Path(__file__).resolve().parents[1] / "data" / "sample_resumes"
    )
    resumes = sorted(sample_dir.glob("*.txt"))
    assert len(resumes) >= 5
    first = skills(resumes[0].read_text(encoding="utf-8"))
    assert "python" in first and "machine-learning" in first


def test_deterministic_output():
    text = "ML, React.js, Postgres, K8s, Python, JS"
    assert extract_skills(text) == extract_skills(text)
