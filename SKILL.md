---
name: spotcom-tacit-skill-marketplace
description: Zero-dependency SpotCom veteran-to-operator tacit-competency & crisis-playbook matcher and Agent Skill Marketplace SKILL.md security/token-budget/frontmatter linter, capability indexer, and duplicate detector with CLI and MCP 2026-07-28 stdio server.
---

# `spotcom-tacit-skill-marketplace`

Deterministic tacit-transfer & skill-marketplace toolkit (`dependencies=[]`, Python 3.11+).

## CLI Usage

```bash
spotcom-tacit-skill-marketplace match-playbook path/to/crisis.json --json
spotcom-tacit-skill-marketplace lint-skill path/to/SKILL.md --json
spotcom-tacit-skill-marketplace index-skills path/to/skills_dir --json
spotcom-tacit-skill-marketplace detect-duplicates path/to/skills_dir --threshold 0.75 --json
spotcom-tacit-skill-marketplace selftest --json
spotcom-tacit-skill-marketplace version --json
```

## MCP Server (`2026-07-28` stdio JSON-RPC 2.0)

Start via `spotcom-tacit-skill-marketplace-mcp` (4 MiB frame guard):
- `spotcom_match_playbook`: Match crisis context to ranked veteran tacit playbooks.
- `skill_lint_manifest`: Score `SKILL.md` for frontmatter, <4KB budget, and security hygiene.
- `skill_index_capabilities`: Build normalized capability vectors for skill manifests.
- `skill_detect_duplicates`: Identify near-duplicate skill manifests.
