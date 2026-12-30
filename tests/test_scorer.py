"""Tests for the hybrid scorer. Run: python -m pytest tests/ -q"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.matcher.scorer import hybrid_score, hybrid_score_detailed, rank_candidates

JOB_SKILLS = ["python", "fastapi", "postgresql", "pytest"]
JOB_TEXT = "Backend engineer building REST APIs with Python FastAPI PostgreSQL"


def test_identical_profiles_score_high():
    score = hybrid_score(JOB_SKILLS, JOB_SKILLS, JOB_TEXT, JOB_TEXT)
    assert score > 0.95


def test_disjoint_profiles_score_low():
    score = hybrid_score(["react", "css"], JOB_SKILLS,
                         "Frontend React interfaces", JOB_TEXT)
    assert score < 0.2


def test_aliases_align_before_overlap():
    # JS vs JavaScript must count as the same canonical skill.
    score = hybrid_score(["JS"], ["javascript"], "", "")
    assert score == 0.6  # alpha * jaccard(1.0), semantic 0


def test_alpha_one_is_keyword_only():
    score = hybrid_score(JOB_SKILLS, JOB_SKILLS, "unrelated words", JOB_TEXT,
                         alpha=1.0)
    assert score > 0.99


def test_alpha_zero_is_semantic_only():
    score = hybrid_score([], JOB_SKILLS, JOB_TEXT, JOB_TEXT, alpha=0.0)
    assert score > 0.99


def test_empty_everything_returns_zero():
    assert hybrid_score([], [], "", "") == 0.0


def test_empty_candidate_safe():
    assert hybrid_score([], JOB_SKILLS, "", JOB_TEXT) == 0.0


def test_empty_job_safe():
    assert hybrid_score(JOB_SKILLS, [], JOB_TEXT, "") == 0.0


def test_none_text_safe():
    assert hybrid_score(JOB_SKILLS, JOB_SKILLS, None, None) == 0.6


def test_score_always_bounded_and_not_nan():
    cases = [
        (["python"], JOB_SKILLS, "python python python", JOB_TEXT),
        (JOB_SKILLS, JOB_SKILLS, JOB_TEXT * 50, JOB_TEXT),
        (["go"], ["golang"], "Google good growth", "Go services"),
    ]
    for cand, job, ctext, jtext in cases:
        score = hybrid_score(cand, job, ctext, jtext)
        assert 0.0 <= score <= 1.0
        assert not math.isnan(score)


def test_go_does_not_match_google_text():
    detail = hybrid_score_detailed(["golang"], ["go"],
                                   "Google Analytics and good growth",
                                   "Go microservices")
    assert "go" in detail.matched_skills  # via golang alias, not Google


def test_deterministic_repeated_calls():
    args = (["Python", "Flask"], JOB_SKILLS, "Python Flask APIs", JOB_TEXT)
    assert hybrid_score(*args) == hybrid_score(*args)


def test_ranking_ties_break_by_name():
    candidates = [
        ("zara", JOB_SKILLS, JOB_TEXT),
        ("ali", JOB_SKILLS, JOB_TEXT),
    ]
    ranked = rank_candidates(candidates, JOB_SKILLS, JOB_TEXT)
    assert [name for name, _ in ranked] == ["ali", "zara"]


def test_stronger_candidate_ranks_first():
    candidates = [
        ("weak", ["excel"], "Excel reporting"),
        ("strong", JOB_SKILLS, JOB_TEXT),
    ]
    ranked = rank_candidates(candidates, JOB_SKILLS, JOB_TEXT)
    assert ranked[0][0] == "strong"


def test_invalid_alpha_rejected():
    try:
        hybrid_score(JOB_SKILLS, JOB_SKILLS, JOB_TEXT, JOB_TEXT, alpha=1.5)
    except ValueError:
        return
    raise AssertionError("alpha outside [0, 1] must raise ValueError")
