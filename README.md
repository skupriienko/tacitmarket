# `spotcom-tacit-skill-marketplace`

Zero-dependency Python toolkit combining two tacit-knowledge & skill-ecosystem engines:

1. **SpotCom (`spotcom.py`)**: Veteran-to-operator tacit-competency & crisis-playbook matching engine (TF-IDF/cosine similarity over domain tags, failure triggers, and urgency).
2. **Skill Marketplace & Linter (`marketplace.py`)**: `SKILL.md` security/token-budget/frontmatter scorer, capability-vector indexer, and Jaccard/cosine duplicate detector.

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

Start via `spotcom-tacit-skill-marketplace-mcp` (4 MiB payload guard).

Tools:
- `spotcom_match_playbook`: Match a crisis scenario against veteran tacit-competency playbooks.
- `skill_lint_manifest`: Score a `SKILL.md` for frontmatter, <4KB token budget, and secret/injection hygiene.
- `skill_index_capabilities`: Index a set of skill documents into capability vectors.
- `skill_detect_duplicates`: Detect near-duplicate skills above a similarity threshold.
