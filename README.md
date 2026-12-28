# tacitmarket

[![CI](https://github.com/skupriienko/tacitmarket/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/tacitmarket/actions/workflows/ci.yml) ![Version v0.1.1](https://img.shields.io/badge/version-v0.1.1-blue.svg) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg) ![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg) ![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

`tacitmarket` is a zero-dependency deterministic CLI, Python SDK, and Stdio MCP tool designed for reproducible local verification with zero external telemetry.

## The Problem
Stop bloating agent context with oversized, duplicate, or risky `SKILL.md` files: SpotCom crisis-playbook matcher, `<4KB` `SKILL.md` security/budget linter, capability indexer, and duplicate skill detector.

## Installation

```bash
pip install -e .
```

## Quickstart

Run the verified quickstart script:

```bash
python examples/quickstart.py
tacitmarket --help
```

```python
"""Quickstart example for tacitmarket."""

from tacitmarket import (
    detect_duplicate_skills,
    index_skill_capabilities,
    lint_skill_manifest,
    match_crisis_playbooks,
)

matches = match_crisis_playbooks("database connection pool exhaustion during deploy", top_k=2)
assert matches.matches

lint = lint_skill_manifest("---\nname: safe-skill\ndescription: Demo\n---\n# Steps\n1. Verify.\n")
assert lint.valid is True

idx = index_skill_capabilities([{"name": "s1", "content": "audit sql queries"}])
assert idx.skill_count == 1

dups = detect_duplicate_skills([{"name": "a", "content": "x y"}, {"name": "b", "content": "p q"}])
assert dups.skills_checked == 2
print("tacitmarket quickstart OK:", matches.matches[0].playbook_id)
```

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md) for the full specification.

| Component | Responsibility |
| :--- | :--- |
| `engine.py` / submodules | Crisis playbook matcher (`match_crisis_playbooks`), SKILL.md linter (`lint_skill_manifest`), capability indexer (`index_skill_capabilities`), duplicate detector (`detect_duplicate_skills`). |
| `models.py` | Typed reports (`SpotComMatchReport`, `SkillLintReport`, `CapabilityIndexReport`, `DuplicateReport`). |
| `cli.py` & `mcp_server.py` | CLI (`match-playbook`, `lint-skill`, `index-skills`, `detect-duplicates`, `selftest`, `version`) and MCP server. |

- **CLI subcommands:** `match-playbook`, `lint-skill`, `index-skills`, `detect-duplicates`, `selftest`, `version`
- **MCP server:** `tacitmarket-mcp` (stdio JSON-RPC 2.0)

## Competitive Comparison Matrix

| Dimension | Manual Skill Review | Vector Databases | `tacitmarket` |
| :--- | :--- | :--- | :--- |
| `<4KB` `SKILL.md` Security/Budget Lint | Manual | No | Yes (`lint_skill_manifest`) |
| Duplicate Skill Detection | Manual | Heavy setup | Built-in (`detect_duplicate_skills`) |
| Runtime Dependencies | N/A | External DB | Zero (Python stdlib + MCP) |

## When NOT to Use

- You need semantic vector embeddings or an external vector database (use Qdrant/pgvector).
- You want remote package registry hosting or runtime sandboxing of skill scripts.
- You are linting non-Markdown skill definitions.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/
