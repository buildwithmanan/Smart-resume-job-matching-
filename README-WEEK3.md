# Week 3 Task 1 — Hybrid Keyword & Semantic Matching

`src/matcher/scorer.py` blends two signals:

- **Keyword**: Jaccard overlap over canonical skill IDs. Both sides run
  through the Week 2 taxonomy normalizer first, so `JS` vs `JavaScript`
  and `Postgres` vs `PostgreSQL` align before overlap is measured.
- **Semantic**: TF-IDF cosine over resume/job text (pure Python,
  sublinear TF, smoothed IDF, stopwords removed, zero-vector guard).

`hybrid = alpha * keyword + (1 - alpha) * semantic`, alpha configurable,
default 0.6 in the function signature. Scores are bounded to [0, 1];
empty skills/text return 0.0, never NaN. Ranking ties break by candidate
name, so ordering is deterministic. `hybrid_score_detailed` returns a
typed breakdown (keyword, semantic, matched skills) for explainability.

## Alpha sweep results

Run on synthetic golden pairs designed to the Week 2 spec (4 role
families, candidates labeled 0–3, hard negatives included).
Reproduce with `python -m eval.alpha_sweep`.

| alpha | NDCG@10 |
|---|---|
| 0.4 | 0.9894 |
| 0.5 | 0.9894 |
| 0.6 | 0.9894 |
| 0.7 | 0.9894 |

**Chosen alpha: 0.5.** The sweep is flat — keyword and semantic signals
agree on this golden set, so NDCG does not separate the alphas. I ship
0.5 rather than the 0.6 default because an even blend is the more
defensible prior when the evidence is tied: it does not privilege exact
overlap over semantic recall without data saying so. With a larger
labeled set this choice should be re-run; the sweep script makes that a
one-command check.

## Tests

15 tests in `tests/test_scorer.py`: identical profiles score high,
disjoint score low, aliases align, alpha extremes (0 and 1) behave,
empty/None inputs safe, scores bounded and never NaN, Go does not match
Google, deterministic ranking with name tie-breaking.
Run: `python -m pytest tests/ -q`

## Known failure case

A keyword-stuffed resume that lists every must-have skill with no
projects or depth behind it still scores high on the keyword half, and
TF-IDF cannot tell evidenced skill from listed skill. In the golden
pairs this candidate is labeled Tier 1 but the hybrid score ranks it
above some genuine Tier 2 candidates. Fixing this needs evidence
weighting (skills backed by project/role context count more), which is
planned for the explainability work later in the programme.
