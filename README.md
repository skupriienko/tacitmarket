# spotcom-tacit-skill-marketplace

[![CI](https://github.com/skupriienko/spotcom-tacit-skill-marketplace/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/spotcom-tacit-skill-marketplace/actions/workflows/ci.yml) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg)

Zero-dependency tacit skill matcher, manifest linter, capability indexer, and semantic duplicate detector.

## Why It Exists & Architecture

Agent skill libraries grow rapidly into overlapping, inconsistently formatted manifests that confuse routing. `spotcom-tacit-skill-marketplace` indexes skill capabilities, lints manifests against strict contracts, detects near-duplicate skills, and matches playbooks to task intents deterministically.

### Module Layout

- `matcher.py` — Playbook and tacit-skill routing engine.
- `linter.py` — Manifest contract validation and structural hygiene checks.
- `indexer.py` — Capability indexing and duplicate skill detection.
- `cli.py` & `mcp_server.py` — CLI subcommands (`match-playbook`, `lint-skill`, `index-skills`, `detect-duplicates`) and MCP server.

## Installation

```bash
pip install "git+https://github.com/skupriienko/spotcom-tacit-skill-marketplace.git"
```

## Quickstart

### CLI

```bash
spotcom-tacit-skill-marketplace lint-skill --input SKILL.md
spotcom-tacit-skill-marketplace index-skills --dir ./skills
spotcom-tacit-skill-marketplace selftest
```

Available CLI subcommands: `match-playbook`, `lint-skill`, `index-skills`, `detect-duplicates`, `selftest`, `version`.

### Python API

```python
from spotcom_tacit_skill_marketplace.indexer import index_capabilities

index = index_capabilities([{"name": "audit-api", "tags": ["security", "rest"]}])
print(index)
```

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "spotcom-tacit-skill-marketplace": {
      "command": "spotcom-tacit-skill-marketplace-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `spotcom_match_playbook`, `skill_lint_manifest`, `skill_index_capabilities`, `skill_detect_duplicates`.

All MCP tools communicate over newline-delimited JSON-RPC 2.0 on `stdio` with deterministic outputs and zero external network calls.

## Development & Verification

```bash
pytest -q
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
