# tacitmarket — Competitive Research (2024–2026)

## Executive Summary

As AI coding agent ecosystems adopt portable **`SKILL.md`** bundles (`Claude Code`, `Cursor`, `Codex`, `Antigravity`), teams rapidly accumulate oversized, duplicate, or poorly structured skill files that bloat context windows and confuse routing. Existing alternatives fall into **external vector databases** (`Qdrant`, `pgvector`, `Weaviate`), **epistemic prediction/knowledge-market frameworks** (`microprediction/mechanisms`, `JakeCallcut/prediction-market-calibration`), or **manual peer review**. `tacitmarket` (`v0.1.2`) fills the **zero-dependency, offline Python skill-catalog governance niche**—combining SpotCom crisis-playbook matching, `<4KB` `SKILL.md` budget/security linting, capability indexing, and duplicate skill detection with a `2026-07-28` stdio MCP server.

## Key Research & Ecosystem Findings (Cited)

1. **Vector Database Trade-Offs (`Qdrant`, `pgvector`):** Dedicated vector stores excel at semantic search across millions of embeddings (<https://github.com/qdrant/qdrant>, <https://github.com/pgvector/pgvector>), but introduce database servers, embedding model costs, and operational overhead that are overkill for curated local catalogs of 20–500 `SKILL.md` files.
2. **Epistemic Market & Scoring Mechanisms (`microprediction/mechanisms`):** Open-source mechanism libraries formalize proper scoring rules, LMSR, and Brier calibration for surfacing high-signal tacit knowledge (<https://github.com/microprediction/mechanisms>).
3. **Calibration Audits (`prediction-market-calibration`):** Empirical tooling evaluates forecast calibration and Brier-score degradation over time across collective intelligence platforms (<https://github.com/JakeCallcut/prediction-market-calibration>).
4. **Context-Window Hygiene for Agent Skills:** Keeping individual `SKILL.md` files concise (`<4KB` budget) prevents progressive-disclosure bloat when agents dynamically inject multiple skills into a single turn.
5. **Duplicate Skill Routing Confusion:** When two skills share near-identical capability descriptions, LLM routers oscillate unpredictably or waste tokens loading both bundles.
6. **Zero-Telemetry Air-Gapped Portability:** Local pure-stdlib indexing (`index_skill_capabilities`) and linting (`lint_skill_manifest`) run cleanly inside ephemeral CI containers with zero network calls.

## Competitor & Adjacent Ecosystem Profiles

### 1. `qdrant/qdrant` (Vector Database)
- **Stack:** Rust vector search engine (gRPC / REST API, HNSW indexing, Docker/cloud).
- **Strengths:** High-throughput semantic similarity search across millions of dense vectors, payload filtering, and distributed clustering.
- **Weaknesses:** Requires running a server/container and generating embeddings; does not lint `SKILL.md` frontmatter, enforce `<4KB` budgets, or ship SpotCom crisis playbooks.

### 2. `pgvector/pgvector` (PostgreSQL Vector Extension)
- **Stack:** C extension for PostgreSQL.
- **Strengths:** Keeps embeddings inside existing ACID PostgreSQL databases with standard SQL joins and backups.
- **Weaknesses:** Requires PostgreSQL infrastructure and an embedding pipeline; overkill for static local Markdown skill catalogs.

### 3. `microprediction/mechanisms`
- **Stack:** Python reference library for proper scoring rules, LMSR, and sequential market makers.
- **Strengths:** Rigorous mathematical foundation for epistemic aggregation and automated market scoring.
- **Weaknesses:** Mathematical mechanism library—does not lint `SKILL.md` files, index capabilities, or expose a stdio MCP server.

### 4. Manual Skill Review (GitHub PR Checklists)
- **Stack:** Human reviewers reading Markdown diffs in pull requests.
- **Strengths:** Catches nuanced domain quality, clarity, and organizational relevance.
- **Weaknesses:** Rarely catches subtle cross-catalog duplicates or exact `<4KB` byte-budget regressions consistently across dozens of skills.

## Competitive Comparison Matrix (8 Dimensions)

| Dimension | `tacitmarket` | `Qdrant` | `pgvector` | `microprediction` | Manual PR Review |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Runtime Footprint** | Zero deps (Python 3.11+) | Rust server / Docker | PostgreSQL + C ext | Python math lib | Human effort |
| **2. Offline Privacy (Zero Egress)** | 100% local | Self-hosted option | Self-hosted | 100% local | 100% local |
| **3. `<4KB` `SKILL.md` Linter** | Native (`lint_skill_manifest`) | None | None | None | Manual |
| **4. Duplicate Skill Detector** | Native (`detect_duplicate_skills`) | Via embeddings | Via SQL + embeddings | None | Manual |
| **5. SpotCom Playbook Matcher** | Native (`match_crisis_playbooks`) | Custom RAG | Custom RAG | None | Manual |
| **6. Million-Scale Vector Search** | No (local catalogs) | Gold standard | Strong (SQL+HNSW) | No | No |
| **7. LMSR / Scoring Rule Math** | No | No | No | Gold standard | No |
| **8. Built-In Stdio MCP Server** | Native (`2026-07-28`) | Separate | Separate | None | None |

## When Competitors Are Strictly Superior

- **Choose `Qdrant` or `pgvector`** when searching millions of documents via dense semantic embeddings or when you already operate PostgreSQL/vector infrastructure.
- **Choose `microprediction/mechanisms`** when building formal LMSR prediction markets or proper-scoring-rule aggregation engines.
- **Choose OS containers / `seccomp`** when executing untrusted scripts referenced by skills; `tacitmarket` lints Markdown manifests, not runtime syscalls.
- **Choose manual human review** for evaluating high-level pedagogical quality and organizational fit of newly authored playbooks.

## Architectural Deep-Dive: Keeping Agent Skill Libraries Lean

Four concrete practices keep multi-skill repositories healthy:
1. **Hard `<4KB` Manifest Budget:** `lint_skill_manifest()` keeps `SKILL.md` concise so loading 2–3 skills never saturates context windows.
2. **Required YAML Frontmatter:** Missing `name` or `description` breaks automatic skill routing across agent hosts.
3. **Proactive Deduplication:** `detect_duplicate_skills()` identifies overlapping skills before they split maintainer attention and confuse router selection.
4. **Offline Incident Playbooks:** `match_crisis_playbooks()` maps operational symptoms (e.g., `"database connection pool exhaustion during deploy"`) directly to structured SpotCom playbooks with zero external dependencies.

## Threat Model & Non-Goals

- **In Scope:** `<4KB` `SKILL.md` budget enforcement, missing/malformed YAML frontmatter, duplicate skill detection, deterministic capability indexing, and offline SpotCom playbook matching.
- **Out of Scope:** Dense vector embedding storage, remote package registry hosting, runtime script sandboxing, and non-Markdown skill formats.

## Adoption & Integration Checklist

1. Install `tacitmarket` (`pip install -e .`, zero runtime dependencies, Python `>=3.11`).
2. Run `python examples/quickstart.py` and `tacitmarket selftest` to confirm clean local operation.
3. Lint every `SKILL.md` in CI using `tacitmarket lint-skill`.
4. Index your skill catalog with `tacitmarket index-skills` to verify clean capability coverage.
5. Run `tacitmarket detect-duplicates` periodically to prune overlapping skills.
6. Register `tacitmarket-mcp` (`MCP 2026-07-28`) for AI agents querying crisis playbooks or auditing skill catalogs.

## Frequently Asked Architectural Questions

- **Does `tacitmarket` require an external vector database?** No. It uses zero-dependency pure-Python indexing and matching suited for curated local skill catalogs.
- **What size cap does `lint_skill_manifest()` enforce?** A lean `<4KB` manifest budget alongside valid `name`/`description` YAML frontmatter.
- **Does it host a remote skill registry?** No. It runs strictly locally with zero external telemetry.
- **Can `tacitmarket` sandbox untrusted skill scripts?** No. It inspects Markdown manifests; use containers or `seccomp` for runtime script isolation.
- **What MCP protocol version is supported?** `tacitmarket-mcp` implements stdio JSON-RPC 2.0 (`2026-07-28`).

## Practical Skill-Catalog Hygiene Workflow

- **Authoring:** Keep `SKILL.md` focused on triggers, commands, and constraints (`<4KB`), offloading large reference docs to sibling files.
- **CI Gate:** Fail pull requests that break YAML frontmatter or introduce duplicate capability descriptions.
- **Incident Response:** Query `match_crisis_playbooks()` offline when outages degrade network access to cloud documentation.
- **Pruning:** Quarterly `detect-duplicates` runs consolidate overlapping playbooks into single authoritative sources of truth.

## Research Limitations & Future Work

- **Semantic Paraphrase Recall:** Pure lexical matching may miss heavily paraphrased incident queries; pair with `Qdrant` or `pgvector` for very large corpora.
- **Script Security Auditing:** Complement `lint_skill_manifest()` with dedicated static script scanners for shell/Python payloads inside skill directories.
- **Automated Playbook Versioning:** Linking SpotCom playbooks to historical postmortem receipts keeps remediation steps current.
- **Cross-Repo Catalog Sync:** Optional export to shared team manifests helps keep multiple repositories aligned.

## Evidence Notes & Methodology

- Vector DB and mechanism-design references draw directly from public GitHub repositories (`qdrant/qdrant`, `pgvector/pgvector`, `microprediction/mechanisms`, `JakeCallcut/prediction-market-calibration`).
- Local API symbols and CLI subcommands match `src/tacitmarket/` and `pyproject.toml` (`v0.1.2`).
- No speculative benchmarks or unverified vendor pricing metrics are claimed.

## Verified Primary Sources (2024–2026)

1. **`qdrant/qdrant`** (Rust vector search engine) — <https://github.com/qdrant/qdrant>
2. **`pgvector/pgvector`** (PostgreSQL vector similarity extension) — <https://github.com/pgvector/pgvector>
3. **`microprediction/mechanisms`** (Proper scoring rules & LMSR reference) — <https://github.com/microprediction/mechanisms>
4. **`JakeCallcut/prediction-market-calibration`** (Brier score calibration analysis) — <https://github.com/JakeCallcut/prediction-market-calibration>
5. **Model Context Protocol (MCP)** — <https://modelcontextprotocol.io/>
6. **YAML Specification** (Frontmatter format) — <https://yaml.org/>

## Ecosystem Selection Summary

- **`Qdrant`**: Best for distributed semantic vector search over millions of dense embeddings.
- **`pgvector`**: Best when keeping vector search inside existing PostgreSQL infrastructure.
- **`microprediction/mechanisms`**: Best mathematical reference for LMSR and proper scoring rules.
- **Manual PR Review**: Best for subjective clarity and organizational relevance of new playbooks.
- **`tacitmarket`**: Best zero-dependency Python CLI & MCP gate for `<4KB` `SKILL.md` linting, deduplication, and offline SpotCom playbook matching.

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, SDK, and MCP usage
- [ARCHITECTURE.md](ARCHITECTURE.md) — System topology, module breakdown, and AIAG-VDA FMEA
- [spec.md](spec.md) — Full technical specification
- [examples/quickstart.py](../examples/quickstart.py) — Runnable quickstart script
- [pyproject.toml](../pyproject.toml) — Package metadata and CLI/MCP entrypoints
- [LICENSE](../LICENSE) — Apache-2.0 license terms
