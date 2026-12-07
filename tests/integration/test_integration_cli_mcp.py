"""Integration tests for CLI and MCP 2026-07-28 stdio server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from spotcom_tacit_skill_marketplace.cli import main as cli_main
from spotcom_tacit_skill_marketplace.mcp_server import (
    MCP_PROTOCOL_VERSION,
    TOOLS,
    serve_stdio,
)


def test_integration_cli_commands(tmp_path: Path) -> None:
    assert cli_main(["version", "--json"]) == 0
    assert cli_main(["selftest", "--json"]) == 0

    crisis = tmp_path / "crisis.json"
    crisis.write_text(json.dumps({"query": "postgres deadlock timeout"}), encoding="utf-8")
    assert cli_main(["match-playbook", str(crisis), "--json"]) == 0

    skills_dir = tmp_path / "skills"
    skills_dir.mkdir()
    s1 = skills_dir / "s1.md"
    s1.write_text("---\nname: s1\ndescription: Skill one.\n---\n# S1\npostgres lock\n")
    s2 = skills_dir / "s2.md"
    s2.write_text("---\nname: s2\ndescription: Skill two.\n---\n# S2\npostgres lock\n")

    assert cli_main(["lint-skill", str(s1), "--json"]) == 0
    assert cli_main(["index-skills", str(skills_dir), "--json"]) == 0
    assert cli_main(["detect-duplicates", str(skills_dir), "--threshold", "0.7", "--json"]) == 0


def test_integration_mcp_stdio_roundtrip() -> None:
    assert len(TOOLS) >= 4
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "spotcom_match_playbook",
                "arguments": {"query": "secret token compromise"},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "skill_lint_manifest",
                "arguments": {
                    "markdown_text": "---\nname: ok\ndescription: Clean.\n---\n# Ok\n"
                },
            },
        },
    ]
    in_buf = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    out_buf = io.StringIO()
    assert serve_stdio(stdin=in_buf, stdout=out_buf) == 0

    lines = [json.loads(line) for line in out_buf.getvalue().splitlines() if line.strip()]
    assert len(lines) == 4
    assert lines[0]["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION
    assert len(lines[1]["result"]["tools"]) == 4
    pb_out = json.loads(lines[2]["result"]["content"][0]["text"])
    assert pb_out["matches"][0]["playbook_id"] == "PB-AUTH-ROTATE"
    lint_out = json.loads(lines[3]["result"]["content"][0]["text"])
    assert lint_out["valid"] is True
