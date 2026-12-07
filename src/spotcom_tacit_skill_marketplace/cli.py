"""CLI entrypoint for spotcom-tacit-skill-marketplace."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from . import __version__
from .marketplace import (
    detect_duplicate_skills,
    index_skill_capabilities,
    lint_skill_manifest,
)
from .spotcom import match_crisis_playbooks


def _emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        for key, value in payload.items():
            print(f"{key}: {value}")


def _load_skills_dir(skills_dir: Path) -> list[dict[str, str]]:
    skills: list[dict[str, str]] = []
    for path in sorted(skills_dir.glob("*.md")):
        skills.append({"name": path.stem, "content": path.read_text(encoding="utf-8")})
    return skills


def _run_selftest() -> dict[str, Any]:
    pb = match_crisis_playbooks("postgres deadlock during migration timeout")
    lint_rep = lint_skill_manifest(
        "---\nname: demo-skill\ndescription: Clean demo skill.\n---\n# Demo\n"
    )
    skills = [
        {"name": "s1", "content": "postgres deadlock migration lock timeout"},
        {"name": "s2", "content": "kubernetes pod oomkill memory leak"},
    ]
    idx = index_skill_capabilities(skills)
    dup = detect_duplicate_skills(skills, threshold=0.8)
    ok = (
        len(pb.matches) >= 1
        and pb.matches[0].playbook_id == "PB-DB-LOCK"
        and lint_rep.valid
        and idx.skill_count == 2
        and len(dup.duplicates) == 0
    )
    return {
        "ok": ok,
        "top_playbook": pb.matches[0].playbook_id if pb.matches else None,
        "lint_valid": lint_rep.valid,
        "indexed_skills": idx.skill_count,
        "duplicates_found": len(dup.duplicates),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="spotcom-tacit-skill-marketplace",
        description="SpotCom tacit-playbook matcher and Agent Skill Marketplace linter.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pb = sub.add_parser("match-playbook", help="Match crisis JSON against veteran playbooks.")
    p_pb.add_argument("crisis_json", type=Path)
    p_pb.add_argument("--top-k", type=int, default=3)
    p_pb.add_argument("--json", action="store_true")

    p_lint = sub.add_parser("lint-skill", help="Lint a SKILL.md manifest.")
    p_lint.add_argument("skill_path", type=Path)
    p_lint.add_argument("--max-bytes", type=int, default=4096)
    p_lint.add_argument("--json", action="store_true")

    p_idx = sub.add_parser("index-skills", help="Index capability vectors for *.md in dir.")
    p_idx.add_argument("skills_dir", type=Path)
    p_idx.add_argument("--json", action="store_true")

    p_dup = sub.add_parser("detect-duplicates", help="Detect near-duplicate *.md skills in dir.")
    p_dup.add_argument("skills_dir", type=Path)
    p_dup.add_argument("--threshold", type=float, default=0.75)
    p_dup.add_argument("--json", action="store_true")

    p_self = sub.add_parser("selftest", help="Run internal smoke verification.")
    p_self.add_argument("--json", action="store_true")

    p_ver = sub.add_parser("version", help="Print package version.")
    p_ver.add_argument("--json", action="store_true")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "version":
        _emit({"name": "spotcom-tacit-skill-marketplace", "version": __version__}, args.json)
        return 0

    if args.command == "selftest":
        res = _run_selftest()
        _emit(res, args.json)
        return 0 if res["ok"] else 1

    if args.command == "match-playbook":
        data = json.loads(args.crisis_json.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("query"), str):
            print("error: crisis_json must be an object with 'query' string", file=sys.stderr)
            return 2
        playbooks = data.get("playbooks")
        rep = match_crisis_playbooks(
            data["query"],
            playbooks=playbooks if isinstance(playbooks, list) else None,
            top_k=args.top_k,
        )
        _emit(rep.to_dict(), args.json)
        return 0

    if args.command == "lint-skill":
        text = args.skill_path.read_text(encoding="utf-8")
        lint_rep = lint_skill_manifest(text, max_bytes=args.max_bytes)
        _emit(lint_rep.to_dict(), args.json)
        return 0 if lint_rep.valid else 1

    if args.command == "index-skills":
        skills = _load_skills_dir(args.skills_dir)
        _emit(index_skill_capabilities(skills).to_dict(), args.json)
        return 0

    if args.command == "detect-duplicates":
        skills = _load_skills_dir(args.skills_dir)
        _emit(detect_duplicate_skills(skills, threshold=args.threshold).to_dict(), args.json)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
