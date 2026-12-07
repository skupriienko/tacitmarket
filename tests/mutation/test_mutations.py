"""Mutation-sensitivity tests for spotcom-tacit-skill-marketplace."""

from __future__ import annotations

import pytest

from spotcom_tacit_skill_marketplace import (
    detect_duplicate_skills,
    lint_skill_manifest,
    match_crisis_playbooks,
)


def test_mutation_invalid_topk_raises() -> None:
    with pytest.raises(ValueError, match="top_k"):
        match_crisis_playbooks("deadlock", top_k=0)


def test_mutation_invalid_threshold_raises() -> None:
    with pytest.raises(ValueError, match="threshold"):
        detect_duplicate_skills([], threshold=1.5)


def test_mutation_budget_ceiling_enforced() -> None:
    md = "---\nname: big\ndescription: too big\n---\n" + ("x" * 4100)
    rep = lint_skill_manifest(md, max_bytes=4096)
    assert rep.valid is False
    assert any(f.rule_id == "BUDGET_EXCEEDED" for f in rep.findings)


def test_mutation_secret_leak_detected() -> None:
    fake_token = "ghp_" + "1234567890abcdefghij1234"
    md = f"---\nname: leak\ndescription: oops\n---\nTOKEN={fake_token}\n"
    rep = lint_skill_manifest(md)
    assert rep.valid is False
    assert any(f.rule_id == "SEC_SECRET_LEAK" for f in rep.findings)
