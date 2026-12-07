"""Typed data models for spotcom-tacit-skill-marketplace."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class PlaybookMatch:
    """Single ranked veteran tacit-competency playbook match."""

    playbook_id: str
    title: str
    domain: str
    score: float
    matched_tokens: list[str]
    tacit_heuristics: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "playbook_id": self.playbook_id,
            "title": self.title,
            "domain": self.domain,
            "score": self.score,
            "matched_tokens": list(self.matched_tokens),
            "tacit_heuristics": list(self.tacit_heuristics),
        }


@dataclass(frozen=True, slots=True)
class SpotComMatchReport:
    """Aggregated SpotCom crisis-playbook matching report."""

    query: str
    total_playbooks: int
    matches: list[PlaybookMatch]

    def to_dict(self) -> dict[str, Any]:
        return {
            "query": self.query,
            "total_playbooks": self.total_playbooks,
            "matches": [m.to_dict() for m in self.matches],
        }


@dataclass(frozen=True, slots=True)
class SkillLintFinding:
    """Security, frontmatter, or token-budget finding in a SKILL.md manifest."""

    rule_id: str
    severity: str
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity,
            "message": self.message,
        }


@dataclass(frozen=True, slots=True)
class SkillLintReport:
    """Result of linting a SKILL.md manifest."""

    valid: bool
    name: str | None
    byte_size: int
    estimated_tokens: int
    overall_score: int
    findings: list[SkillLintFinding]

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "name": self.name,
            "byte_size": self.byte_size,
            "estimated_tokens": self.estimated_tokens,
            "overall_score": self.overall_score,
            "findings": [f.to_dict() for f in self.findings],
        }


@dataclass(frozen=True, slots=True)
class CapabilityEntry:
    """Normalized capability vector for a single skill."""

    name: str
    top_tokens: dict[str, float]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "top_tokens": dict(self.top_tokens),
        }


@dataclass(frozen=True, slots=True)
class CapabilityIndexReport:
    """Capability-vector index across multiple skills."""

    skill_count: int
    entries: list[CapabilityEntry]

    def to_dict(self) -> dict[str, Any]:
        return {
            "skill_count": self.skill_count,
            "entries": [e.to_dict() for e in self.entries],
        }


@dataclass(frozen=True, slots=True)
class DuplicatePair:
    """Near-duplicate skill pair above similarity threshold."""

    skill_a: str
    skill_b: str
    similarity: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "skill_a": self.skill_a,
            "skill_b": self.skill_b,
            "similarity": self.similarity,
        }


@dataclass(frozen=True, slots=True)
class DuplicateReport:
    """Duplicate detection report across skill manifests."""

    skills_checked: int
    threshold: float
    duplicates: list[DuplicatePair]

    def to_dict(self) -> dict[str, Any]:
        return {
            "skills_checked": self.skills_checked,
            "threshold": self.threshold,
            "duplicates": [d.to_dict() for d in self.duplicates],
        }
