"""Hybrid keyword + semantic job matching scorer (Week 3 Task 1).

Blends two signals:
- Keyword: Jaccard overlap over canonical skill IDs. Both sides are run
  through the Week 2 taxonomy normalizer first, so "JS" and "JavaScript"
  align to the same canonical ID before overlap is measured.
- Semantic: TF-IDF cosine similarity over resume/job text, implemented
  in pure Python (no external dependency) with sublinear term frequency
  and smoothed inverse document frequency over the two documents.

hybrid = alpha * keyword + (1 - alpha) * semantic, alpha default 0.6.
Scores are always in [0, 1]; empty skills/text return 0.0, never NaN.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .taxonomy import TAXONOMY
from .taxonomy.normalizer import extract_skills

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+#.]*")
_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "have", "in", "is", "it", "of", "on", "or", "our", "that",
    "the", "this", "to", "we", "will", "with", "you", "your",
}


@dataclass(frozen=True)
class HybridScore:
    """Typed breakdown so callers can explain a score, not just rank by it."""

    score: float
    keyword: float
    semantic: float
    alpha: float
    matched_skills: tuple[str, ...]


def _canonical(skills) -> set[str]:
    """Normalize raw skill strings to canonical IDs via the taxonomy."""
    if not skills:
        return set()
    if isinstance(skills, str):
        return set(extract_skills(skills)["canonical_skills"])
    found: set[str] = set()
    for item in skills:
        if item:
            found.update(extract_skills(str(item))["canonical_skills"])
            # Already-canonical IDs pass through unchanged.
            token = str(item).strip().lower()
            if token in TAXONOMY:
                found.add(token)
    return found


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _tokens(text: str) -> list[str]:
    if not text:
        return []
    return [t for t in _TOKEN_RE.findall(text.lower()) if t not in _STOPWORDS]


def tfidf_cosine(text_a: str, text_b: str) -> float:
    """TF-IDF cosine over the two documents; 0.0 for empty/zero vectors."""
    docs = [_tokens(text_a), _tokens(text_b)]
    if not docs[0] or not docs[1]:
        return 0.0
    df = Counter()
    for doc in docs:
        df.update(set(doc))
    vectors = []
    for doc in docs:
        tf = Counter(doc)
        vec = {}
        for term, count in tf.items():
            idf = math.log((1 + len(docs)) / (1 + df[term])) + 1.0
            vec[term] = (1.0 + math.log(count)) * idf
        vectors.append(vec)
    dot = sum(vectors[0][t] * vectors[1].get(t, 0.0) for t in vectors[0])
    norm = math.sqrt(sum(v * v for v in vectors[0].values())) * math.sqrt(
        sum(v * v for v in vectors[1].values())
    )
    if norm == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / norm))


def hybrid_score(candidate_skills, job_skills, candidate_text, job_text,
                 alpha: float = 0.6) -> float:
    """Blended score in [0, 1]. Empty inputs return 0.0, never NaN."""
    return hybrid_score_detailed(
        candidate_skills, job_skills, candidate_text, job_text, alpha
    ).score


def hybrid_score_detailed(candidate_skills, job_skills, candidate_text,
                          job_text, alpha: float = 0.6) -> HybridScore:
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha must be in [0, 1]")
    cand = _canonical(candidate_skills)
    job = _canonical(job_skills)
    keyword = jaccard(cand, job)
    semantic = tfidf_cosine(candidate_text or "", job_text or "")
    score = alpha * keyword + (1.0 - alpha) * semantic
    return HybridScore(
        score=max(0.0, min(1.0, score)),
        keyword=keyword,
        semantic=semantic,
        alpha=alpha,
        matched_skills=tuple(sorted(cand & job)),
    )


def rank_candidates(candidates, job_skills, job_text, alpha: float = 0.6):
    """Rank (name, skills, text) candidates; ties break by name, so the
    ordering is deterministic across runs."""
    scored = [
        (name, hybrid_score(skills, job_skills, text, job_text, alpha))
        for name, skills, text in candidates
    ]
    return sorted(scored, key=lambda item: (-item[1], item[0]))
