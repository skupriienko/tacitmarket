"""Quickstart example for tacitmarket."""

from tacitmarket import (
    detect_duplicate_skills,
    index_skill_capabilities,
    lint_skill_manifest,
    match_crisis_playbooks,
)

matches = match_crisis_playbooks("database connection pool exhaustion during deploy", top_k=2)
assert matches.matches  # noqa: S101

lint = lint_skill_manifest("---\nname: safe-skill\ndescription: Demo\n---\n# Steps\n1. Verify.\n")
assert lint.valid is True  # noqa: S101

idx = index_skill_capabilities([{"name": "s1", "content": "audit sql queries"}])
assert idx.skill_count == 1  # noqa: S101

dups = detect_duplicate_skills([{"name": "a", "content": "x y"}, {"name": "b", "content": "p q"}])
assert dups.skills_checked == 2  # noqa: S101
print("tacitmarket quickstart OK:", matches.matches[0].playbook_id)
