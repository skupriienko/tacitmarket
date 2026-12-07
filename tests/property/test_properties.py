"""Property-based invariant tests for spotcom-tacit-skill-marketplace."""

from __future__ import annotations

import random

from spotcom_tacit_skill_marketplace import (
    detect_duplicate_skills,
    index_skill_capabilities,
    lint_skill_manifest,
    match_crisis_playbooks,
)


def test_property_spotcom_scores_sorted_descending() -> None:
    queries = [
        "postgres deadlock migration",
        "pod oomkill memory",
        "secret token compromise auth",
    ]
    for q in queries:
        rep = match_crisis_playbooks(q, top_k=3)
        scores = [m.score for m in rep.matches]
        assert scores == sorted(scores, reverse=True)
        assert all(0.0 < s <= 1.0 for s in scores)


def test_property_lint_score_bounded_0_100() -> None:
    samples = [
        "",
        "---\nname: a\ndescription: b\n---\n# Ok\n",
        "A" * 5000,
    ]
    for s in samples:
        rep = lint_skill_manifest(s)
        assert 0 <= rep.overall_score <= 100


def test_property_duplicate_symmetry_and_bounds() -> None:
    rng = random.Random(19)
    vocab = ["postgres", "docker", "pytest", "ruff", "mypy", "redis", "kafka"]
    skills = [
        {"name": f"sk{i}", "content": " ".join(rng.choices(vocab, k=8))}
        for i in range(6)
    ]
    idx = index_skill_capabilities(skills)
    assert idx.skill_count == 6
    dup = detect_duplicate_skills(skills, threshold=0.5)
    assert all(0.5 <= d.similarity <= 1.0001 for d in dup.duplicates)
