"""Fuzz tests for spotcom-tacit-skill-marketplace."""

from __future__ import annotations

import json
import random

from spotcom_tacit_skill_marketplace import (
    lint_skill_manifest,
    match_crisis_playbooks,
)
from spotcom_tacit_skill_marketplace.mcp_server import MAX_PAYLOAD_BYTES, handle_raw_line


def test_fuzz_lint_and_spotcom_arbitrary_strings() -> None:
    rng = random.Random(707)
    alphabet = "abcde01234-: \n#`|"
    for _ in range(30):
        blob = "".join(rng.choice(alphabet) for _ in range(160))
        lint_rep = lint_skill_manifest(blob)
        pb_rep = match_crisis_playbooks(blob)
        assert 0 <= lint_rep.overall_score <= 100
        assert isinstance(pb_rep.matches, list)


def test_fuzz_mcp_malformed_and_oversized() -> None:
    for bad in ["", "{broken", json.dumps({"jsonrpc": "1.0", "id": 1, "method": "ping"})]:
        resp = handle_raw_line(bad)
        assert resp is not None
        assert "error" in resp

    big = "x" * (MAX_PAYLOAD_BYTES + 1)
    resp_big = handle_raw_line(big)
    assert resp_big is not None
    assert resp_big["error"]["code"] == -32600
