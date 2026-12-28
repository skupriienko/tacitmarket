"""Agent Skill Marketplace & Linter: SKILL.md security/budget scorer, indexer, dedup."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence

from .models import (
    CapabilityEntry,
    CapabilityIndexReport,
    DuplicatePair,
    DuplicateReport,
    SkillLintFinding,
    SkillLintReport,
)

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_TOKEN_RE = re.compile(r"[a-z0-9_]{3,}")

_SECURITY_PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "SEC_SECRET_LEAK",
        re.compile(r"(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})"),
        "Potential hardcoded credential or API token detected",
    ),
    (
        "SEC_PROMPT_INJECTION",
        re.compile(r"ignore\s+(?:all\s+)?previous\s+instructions", re.IGNORECASE),
        "Potential prompt-injection directive detected",
    ),
    (
        "SEC_DANGEROUS_PIPE",
        re.compile(r"(?:curl|wget)\s+[^\n]+\|\s*(?:ba)?sh", re.IGNORECASE),
        "Remote script pipe execution pattern detected",
    ),
)

_STOPWORDS = frozenset({"the", "and", "for", "with", "that", "this", "from", "into", "your"})


def _parse_frontmatter(markdown_text: str) -> dict[str, str]:
    match = _FRONTMATTER_RE.match(markdown_text)
    if not match:
        return {}
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            data[key.strip().lower()] = val.strip().strip("'\"")
    return data


def lint_skill_manifest(
    markdown_text: str,
    *,
    max_bytes: int = 4096,
) -> SkillLintReport:
    """Lint a SKILL.md manifest for frontmatter, <4KB token budget, and security hygiene."""
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")

    encoded = markdown_text.encode("utf-8")
    byte_size = len(encoded)
    est_tokens = max(1, math.ceil(byte_size / 4)) if byte_size > 0 else 0
    findings: list[SkillLintFinding] = []

    fm = _parse_frontmatter(markdown_text)
    name = fm.get("name") or None
    if not fm:
        findings.append(
            SkillLintFinding(
                "FM_MISSING",
                "error",
                "Missing YAML frontmatter block (--- ... ---)",
            )
        )
    else:
        if not name:
            findings.append(
                SkillLintFinding("FM_NAME_MISSING", "error", "Frontmatter missing 'name'")
            )
        if not fm.get("description"):
            findings.append(
                SkillLintFinding(
                    "FM_DESC_MISSING",
                    "error",
                    "Frontmatter missing 'description'",
                )
            )

    if byte_size > max_bytes:
        findings.append(
            SkillLintFinding(
                "BUDGET_EXCEEDED",
                "error",
                f"Manifest size {byte_size} bytes exceeds {max_bytes} byte ceiling",
            )
        )

    for rule_id, pattern, msg in _SECURITY_PATTERNS:
        if pattern.search(markdown_text):
            findings.append(SkillLintFinding(rule_id, "error", msg))

    penalty = sum(30 if f.severity == "error" else 10 for f in findings)
    score = max(0, 100 - penalty)
    return SkillLintReport(
        valid=len(findings) == 0,
        name=name,
        byte_size=byte_size,
        estimated_tokens=est_tokens,
        overall_score=score,
        findings=findings,
    )


def _capability_vector(text: str, top_n: int = 12) -> dict[str, float]:
    tokens = [t for t in _TOKEN_RE.findall(text.lower()) if t not in _STOPWORDS]
    if not tokens:
        return {}
    counts = Counter(tokens)
    norm = math.sqrt(sum(v * v for v in counts.values()))
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]
    return {k: round(v / norm, 4) for k, v in ranked}


def index_skill_capabilities(skills: Sequence[dict[str, str]]) -> CapabilityIndexReport:
    """Build normalized capability vectors for a sequence of {'name', 'content'} skills."""
    entries = [
        CapabilityEntry(
            name=str(s.get("name", f"skill_{idx}")),
            top_tokens=_capability_vector(str(s.get("content", ""))),
        )
        for idx, s in enumerate(skills)
    ]
    return CapabilityIndexReport(skill_count=len(entries), entries=entries)


def detect_duplicate_skills(
    skills: Sequence[dict[str, str]],
    *,
    threshold: float = 0.75,
) -> DuplicateReport:
    """Detect near-duplicate skill manifests above similarity threshold."""
    if not (0.0 <= threshold <= 1.0):
        raise ValueError("threshold must be between 0.0 and 1.0")

    vectors: list[tuple[str, dict[str, float]]] = [
        (
            str(s.get("name", f"skill_{idx}")),
            _capability_vector(str(s.get("content", "")), top_n=64),
        )
        for idx, s in enumerate(skills)
    ]

    duplicates: list[DuplicatePair] = []
    for i in range(len(vectors)):
        name_a, vec_a = vectors[i]
        for j in range(i + 1, len(vectors)):
            name_b, vec_b = vectors[j]
            sim = round(sum(vec_a[k] * vec_b[k] for k in vec_a if k in vec_b), 4)
            if sim >= threshold:
                duplicates.append(DuplicatePair(skill_a=name_a, skill_b=name_b, similarity=sim))

    duplicates.sort(key=lambda d: (-d.similarity, d.skill_a, d.skill_b))
    return DuplicateReport(
        skills_checked=len(vectors),
        threshold=threshold,
        duplicates=duplicates,
    )
