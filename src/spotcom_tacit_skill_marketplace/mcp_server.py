"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for spotcom-tacit-skill-marketplace."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from . import __version__
from .marketplace import (
    detect_duplicate_skills,
    index_skill_capabilities,
    lint_skill_manifest,
)
from .spotcom import match_crisis_playbooks

MCP_PROTOCOL_VERSION = "2026-07-28"
SERVER_NAME = "spotcom-tacit-skill-marketplace-mcp"
SERVER_VERSION = __version__
MAX_PAYLOAD_BYTES = 4 * 1024 * 1024  # 4 MiB payload guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "spotcom_match_playbook",
        "description": "Match a crisis scenario against veteran tacit-competency playbooks.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "playbooks": {"type": "array", "items": {"type": "object"}},
                "top_k": {"type": "integer", "minimum": 1},
            },
            "required": ["query"],
        },
    },
    {
        "name": "skill_lint_manifest",
        "description": "Score a SKILL.md manifest for frontmatter, <4KB budget, and security.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "markdown_text": {"type": "string"},
                "max_bytes": {"type": "integer", "minimum": 1},
            },
            "required": ["markdown_text"],
        },
    },
    {
        "name": "skill_index_capabilities",
        "description": "Index skill documents into normalized capability vectors.",
        "inputSchema": {
            "type": "object",
            "properties": {"skills": {"type": "array", "items": {"type": "object"}}},
            "required": ["skills"],
        },
    },
    {
        "name": "skill_detect_duplicates",
        "description": "Detect near-duplicate skill manifests above a similarity threshold.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "skills": {"type": "array", "items": {"type": "object"}},
                "threshold": {"type": "number", "minimum": 0.0, "maximum": 1.0},
            },
            "required": ["skills"],
        },
    },
]


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_text_response(data: dict[str, Any], is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(data, sort_keys=True)}],
        "isError": is_error,
    }


def _dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "spotcom_match_playbook":
        query = arguments.get("query")
        if not isinstance(query, str):
            return _tool_text_response({"error": "'query' string required"}, is_error=True)
        pbs = arguments.get("playbooks")
        top_k = arguments.get("top_k", 3)
        if not isinstance(top_k, int) or top_k <= 0:
            return _tool_text_response({"error": "'top_k' must be positive int"}, is_error=True)
        rep = match_crisis_playbooks(
            query,
            playbooks=pbs if isinstance(pbs, list) else None,
            top_k=top_k,
        )
        return _tool_text_response(rep.to_dict())

    if name == "skill_lint_manifest":
        md = arguments.get("markdown_text")
        if not isinstance(md, str):
            return _tool_text_response({"error": "'markdown_text' string required"}, is_error=True)
        max_b = arguments.get("max_bytes", 4096)
        if not isinstance(max_b, int) or max_b <= 0:
            return _tool_text_response({"error": "'max_bytes' must be positive int"}, is_error=True)
        lint_rep = lint_skill_manifest(md, max_bytes=max_b)
        return _tool_text_response(lint_rep.to_dict(), is_error=not lint_rep.valid)

    if name == "skill_index_capabilities":
        skills = arguments.get("skills")
        if not isinstance(skills, list):
            return _tool_text_response({"error": "'skills' array required"}, is_error=True)
        return _tool_text_response(index_skill_capabilities(skills).to_dict())

    if name == "skill_detect_duplicates":
        skills = arguments.get("skills")
        threshold = arguments.get("threshold", 0.75)
        if not isinstance(skills, list) or not isinstance(threshold, (int, float)):
            return _tool_text_response(
                {"error": "'skills' array and 'threshold' number required"},
                is_error=True,
            )
        try:
            dup = detect_duplicate_skills(skills, threshold=float(threshold))
            return _tool_text_response(dup.to_dict())
        except ValueError as exc:
            return _tool_text_response({"error": str(exc)}, is_error=True)

    raise KeyError(name)


def handle_raw_line(raw_line: str) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request line with a 4 MiB payload guard."""
    encoded_len = len(raw_line.encode("utf-8"))
    if encoded_len > MAX_PAYLOAD_BYTES:
        return _jsonrpc_error(
            None,
            -32600,
            f"Payload exceeds 4 MiB limit ({encoded_len} bytes > {MAX_PAYLOAD_BYTES})",
        )
    try:
        req = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        return _jsonrpc_error(None, -32700, f"Parse error: {exc}")

    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0":
        return _jsonrpc_error(None, -32600, "Invalid JSON-RPC 2.0 request")

    req_id = req.get("id")
    method = req.get("method")
    params = req.get("params") or {}
    if not isinstance(method, str):
        return _jsonrpc_error(req_id, -32600, "Missing method name")

    if req_id is None and method.startswith("notifications/"):
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        if not isinstance(params, dict):
            return _jsonrpc_error(req_id, -32602, "params must be an object")
        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid tool name or arguments")
        try:
            res = _dispatch_tool(tool_name, arguments)
            return _jsonrpc_result(req_id, res)
        except KeyError:
            return _jsonrpc_error(req_id, -32602, f"Unknown tool: {tool_name}")

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO | None = None, stdout: TextIO | None = None) -> int:
    """Run blocking stdio JSON-RPC 2.0 loop."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        stripped = line.strip()
        if not stripped:
            continue
        response = handle_raw_line(stripped)
        if response is not None:
            out_stream.write(json.dumps(response, separators=(",", ":")) + "\n")
            out_stream.flush()
    return 0


def main() -> int:
    """MCP server entrypoint."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
