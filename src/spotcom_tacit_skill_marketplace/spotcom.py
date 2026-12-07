"""#160 SpotCom: Veteran-to-operator tacit-competency & crisis-playbook matcher."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence
from typing import Any

from .models import PlaybookMatch, SpotComMatchReport

_TOKEN_RE = re.compile(r"[a-z0-9_]+")

DEFAULT_PLAYBOOKS: tuple[dict[str, Any], ...] = (
    {
        "id": "PB-DB-LOCK",
        "title": "PostgreSQL Lock-Queue Cascade Mitigation",
        "domain": "database",
        "triggers": ["deadlock", "lock", "postgres", "migration", "timeout", "pool"],
        "heuristics": [
            "Set lock_timeout=2s before DDL migrations.",
            "Identify blocking PID via pg_stat_activity before killing workers.",
        ],
    },
    {
        "id": "PB-K8S-OOM",
        "title": "Kubernetes Pod OOMKill & CrashLoop Stabilization",
        "domain": "infrastructure",
        "triggers": ["oom", "oomkill", "memory", "crashloop", "pod", "heap", "leak"],
        "heuristics": [
            "Compare container RSS against cgroup limit, not node free RAM.",
            "Capture heap profile on 75% watermark before OOMKill.",
        ],
    },
    {
        "id": "PB-AUTH-ROTATE",
        "title": "Emergency Token Compromise & Key Rotation",
        "domain": "security",
        "triggers": ["secret", "token", "leak", "compromise", "auth", "jwt", "rotate"],
        "heuristics": [
            "Revoke compromised signing key first, then issue dual-valid grace window.",
            "Audit last 24h privileged API calls before closing incident.",
        ],
    },
)


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def _cosine(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(a[k] * b[k] for k in a if k in b)
    if dot == 0:
        return 0.0
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    return dot / (norm_a * norm_b)


def match_crisis_playbooks(
    query: str,
    playbooks: Sequence[dict[str, Any]] | None = None,
    *,
    top_k: int = 3,
) -> SpotComMatchReport:
    """Match a crisis description against veteran tacit-competency playbooks."""
    if top_k <= 0:
        raise ValueError("top_k must be positive")
    catalog = list(playbooks) if playbooks is not None else list(DEFAULT_PLAYBOOKS)
    q_tokens = Counter(_tokenize(query))
    q_set = set(q_tokens.keys())

    scored: list[PlaybookMatch] = []
    for pb in catalog:
        pb_id = str(pb.get("id", "unknown"))
        title = str(pb.get("title", ""))
        domain = str(pb.get("domain", "general"))
        triggers = [str(t) for t in pb.get("triggers", [])]
        heuristics = [str(h) for h in pb.get("heuristics", [])]

        corpus = " ".join([title, domain, *triggers, *heuristics])
        pb_tokens = Counter(_tokenize(corpus))
        sim = _cosine(q_tokens, pb_tokens)
        matched = sorted(q_set & set(pb_tokens.keys()))
        if sim > 0.0:
            scored.append(
                PlaybookMatch(
                    playbook_id=pb_id,
                    title=title,
                    domain=domain,
                    score=round(sim, 4),
                    matched_tokens=matched,
                    tacit_heuristics=heuristics,
                )
            )

    scored.sort(key=lambda m: (-m.score, m.playbook_id))
    return SpotComMatchReport(
        query=query,
        total_playbooks=len(catalog),
        matches=scored[:top_k],
    )
