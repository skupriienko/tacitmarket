# tacitmarket Technical Specification

**Version:** `0.1.1`  
**License:** `Apache-2.0`  
**Package:** `tacitmarket`

## 1. Problem & Scope

Stop bloating agent context with oversized, duplicate, or risky SKILL.md files: SpotCom crisis-playbook matcher, <4KB SKILL.md security/budget linter, capability indexer, and duplicate skill detector.

## 2. Module Architecture

- **`engine.py` / submodules**: Crisis playbook matcher (`match_crisis_playbooks`), SKILL.md linter (`lint_skill_manifest`), capability indexer (`index_skill_capabilities`), duplicate detector (`detect_duplicate_skills`).
- **`models.py`**: Typed reports (`SpotComMatchReport`, `SkillLintReport`, `CapabilityIndexReport`, `DuplicateReport`).
- **`cli.py` & `mcp_server.py`**: CLI (`match-playbook`, `lint-skill`, `index-skills`, `detect-duplicates`, `selftest`, `version`) and MCP server.

## 3. CLI & MCP Interface

- **CLI binary:** `tacitmarket` (subcommands: `match-playbook`, `lint-skill`, `index-skills`, `detect-duplicates`, `selftest`, `version`)
- **MCP server:** `tacitmarket-mcp` (stdio JSON-RPC 2.0, protocol `2026-07-28`)

## 4. Invariants

- Zero third-party runtime dependencies (`dependencies = []`).
- Deterministic outputs for identical inputs.
- Strict type checking (`mypy --strict`) and zero-warning test suite (`pytest -q`).
