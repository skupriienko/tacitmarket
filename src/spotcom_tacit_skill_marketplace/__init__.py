"""spotcom-tacit-skill-marketplace public API."""

from __future__ import annotations

from .marketplace import (
    detect_duplicate_skills,
    index_skill_capabilities,
    lint_skill_manifest,
)
from .models import (
    CapabilityEntry,
    CapabilityIndexReport,
    DuplicatePair,
    DuplicateReport,
    PlaybookMatch,
    SkillLintFinding,
    SkillLintReport,
    SpotComMatchReport,
)
from .spotcom import DEFAULT_PLAYBOOKS, match_crisis_playbooks

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "DEFAULT_PLAYBOOKS",
    "CapabilityEntry",
    "CapabilityIndexReport",
    "DuplicatePair",
    "DuplicateReport",
    "PlaybookMatch",
    "SkillLintFinding",
    "SkillLintReport",
    "SpotComMatchReport",
    "detect_duplicate_skills",
    "index_skill_capabilities",
    "lint_skill_manifest",
    "match_crisis_playbooks",
]
