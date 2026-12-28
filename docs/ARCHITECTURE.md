# tacitmarket — Architecture

`tacitmarket` (`v0.1.2`) is a zero-dependency Python `>=3.11` deterministic CLI, Python SDK, and stdio MCP server (`tacitmarket-mcp`, `2026-07-28`) that keeps AI agent skill libraries lean, safe, and non-redundant. It provides four orthogonal modules: **SpotCom crisis-playbook matching** (`match_crisis_playbooks`), **`<4KB` `SKILL.md` security/budget linting** (`lint_skill_manifest`), **capability indexing** (`index_skill_capabilities`), and **duplicate skill detection** (`detect_duplicate_skills`).

## System Topology & Dataflow

```text
+-------------------------------------------------------------------------+
|              Caller: Developer / CI Gate / AI Coding Agent              |
|  `tacitmarket match-playbook | lint-skill | index-skills`               |
|  `tacitmarket detect-duplicates | selftest | version`                   |
|  `tacitmarket-mcp` (Stdio JSON-RPC 2.0 MCP, 2026-07-28)                 |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                      src/tacitmarket/models.py                          |
|   SpotComMatchReport, SkillLintReport, CapabilityIndexReport,           |
|   DuplicateReport                                                       |
+------------------------------------+------------------------------------+
                                     |
        +----------------------------+----------------------------+
        |                            |                            |
        v                            v                            v
+------------------+      +---------------------+      +------------------+
|  engine.py:      |      |  engine.py:         |      |  engine.py:      |
|  SpotCom Matcher |      |  SKILL.md Linter    |      |  Index & Dedup   |
|  - match_crisis_ |      |  - lint_skill_      |      |  - index_skill_  |
|    playbooks()   |      |    manifest()       |      |    capabilities()|
|  (top_k crisis   |      |  (<4KB budget +     |      |  - detect_       |
|   playbook match)|      |   frontmatter/sec)  |      |    duplicate_    |
|                  |      |                     |      |    skills()      |
+--------+---------+      +----------+----------+      +--------+---------+
         |                           |                          |
         +-------------+-------------+-------------+------------+
                       |                           |
                       v                           v
             +-----------------------------------------------+
             |  Deterministic Reports & Exit Codes           |
             |  cli.py (6 cmds) & mcp_server.py (stdio MCP)  |
             +-----------------------------------------------+
```

## Module Breakdown

### 1. `src/tacitmarket/models.py` — Typed Report Models
- **`SpotComMatchReport`**: Wraps ranked `matches` (`playbook_id`, relevance metadata) returned by crisis-playbook matching.
- **`SkillLintReport`**: Reports `valid: bool` alongside `<4KB` byte-budget and YAML frontmatter/security diagnostics.
- **`CapabilityIndexReport`**: Summarizes indexed `skill_count` and normalized capability records across a skill catalog.
- **`DuplicateReport`**: Tracks `skills_checked` and near-duplicate skill pairs flagged for consolidation.

### 2. `src/tacitmarket/engine.py` — Four Skill-Catalog Governance Engines
- **`match_crisis_playbooks(query, top_k=2)`**: Matches an operational incident description (e.g., `"database connection pool exhaustion during deploy"`) against curated SpotCom crisis playbooks deterministically without external vector DBs.
- **`lint_skill_manifest(content)`**: Validates `SKILL.md` frontmatter (`name`, `description`), enforces `<4KB` context-budget hygiene, and flags risky or malformed patterns.
- **`index_skill_capabilities(skills)`**: Builds a compact, deterministic capability index over `{name, content}` skill records.
- **`detect_duplicate_skills(skills)`**: Compares skill bodies to surface overlapping or redundant `SKILL.md` files before they bloat agent context windows.

### 3. `src/tacitmarket/cli.py` and `src/tacitmarket/mcp_server.py`
- **`tacitmarket`**: 6 CLI subcommands (`match-playbook`, `lint-skill`, `index-skills`, `detect-duplicates`, `selftest`, `version`).
- **`tacitmarket-mcp`**: Zero-dependency stdio JSON-RPC 2.0 MCP server (`protocolVersion: 2026-07-28`).

## CLI Subcommand Surface

| Subcommand | Purpose | Key Input / Output |
| :--- | :--- | :--- |
| `match-playbook` | Match an incident query to top-K SpotCom crisis playbooks | `SpotComMatchReport` |
| `lint-skill` | Validate `<4KB` budget, frontmatter, and safety of `SKILL.md` | `SkillLintReport` |
| `index-skills` | Build deterministic capability index over skill records | `CapabilityIndexReport` |
| `detect-duplicates` | Detect overlapping/duplicate `SKILL.md` definitions | `DuplicateReport` |
| `selftest` | Run built-in self-verification checks | Pass/fail receipt |
| `version` | Emit installed package version (`0.1.2`) | Version string |

## Design Invariants

- **Zero Runtime Dependencies:** Pure Python `>=3.11` stdlib (`dependencies = []`)—no Qdrant, pgvector, PyTorch, or external embedding APIs.
- **Deterministic & Offline:** Zero network telemetry; identical inputs always yield identical match rankings, lint verdicts, and duplicate pairs.
- **`<4KB` Context-Budget Discipline:** Keeps individual `SKILL.md` files concise so skill loading never crowds out task reasoning context.
- **Strict Type Safety:** Enforced with `mypy --strict`, `ruff` (`E`, `F`, `I`, `UP`, `B`, `SIM`), and `py.typed` PEP 561 marker.

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Potential Effect | Severity (1-10) | Mitigation |
| :--- | :--- | :--- | :---: | :--- |
| **FM-01** | Oversized `SKILL.md` (`>4KB`) | Context dilution on skill load | 7 | `lint_skill_manifest()` enforces `<4KB` budget |
| **FM-02** | Missing YAML frontmatter (`name`/`description`) | Agent fails to discover/route skill | 8 | Frontmatter validation returns `valid = False` |
| **FM-03** | Duplicate/overlapping skills accumulate | Wasted tokens & routing confusion | 7 | `detect_duplicate_skills()` flags redundant pairs |
| **FM-04** | Slow incident response during outage | Extended downtime | 8 | `match_crisis_playbooks()` ranks SpotCom playbooks offline |
| **FM-05** | External vector DB unavailable | Skill lookup fails in air-gapped CI | 6 | Zero-dep local indexing via `index_skill_capabilities()` |
| **FM-06** | Expecting OS runtime sandboxing | Uncontained script execution | 9 | Explicit non-goal; pair with containers/seccomp |

## Operational Boundaries

- **Best Fit:** Curating lean local `SKILL.md` libraries, offline crisis-playbook lookup, CI/CD budget gating, and duplicate detection with zero external infrastructure.
- **Not a Replacement For:** Semantic vector databases (`Qdrant`, `pgvector`), remote package registries, or runtime OS sandboxes.

## Verification & Quality Gates

- `pytest -q` (configured in `pyproject.toml`, `pythonpath = ["src", "."]`).
- `ruff check src tests` (line-length 100, Python 3.11 target).
- `mypy --strict src/tacitmarket`.

## Python Package Entrypoints

- `tacitmarket = "tacitmarket.cli:main"` — CLI entrypoint (`pyproject.toml`).
- `tacitmarket-mcp = "tacitmarket.mcp_server:main"` — Stdio MCP server entrypoint (`pyproject.toml`).
- `tacitmarket = ["py.typed"]` — PEP 561 typed package marker.

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, SDK, and MCP usage
- [spec.md](spec.md) — Full technical specification
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Ecosystem research, competitor profiles, and primary citations
