"""Best-practice page. The gate stays closed until a human marks a practice file.

Reasoning logs, ADRs, and digests are not candidates. The page lists a path and
a title. The practice file body stays in that file.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

_SHARE = re.compile(r"^\s*-\s+\*\*Share:\*\*\s*(\S+)", re.MULTILINE)
_PRACTICE = re.compile(r"^\.calyx/reasoning/practices/[^/]+\.md$")
_SENSITIVE = re.compile(
    r"https?://|\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b|\b(?:api[_-]?key|secret|password|jwt|bearer)\b",
    re.IGNORECASE,
)


def _title(text: str) -> str | None:
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            if title and not _SENSITIVE.search(title):
                return title
            return None
    return None


def listed_practices(files: dict[str, str]) -> list[dict[str, str | None]]:
    rows = []
    for path in sorted(files):
        if not _PRACTICE.match(path) or _SENSITIVE.search(path):
            continue
        text = files[path]
        match = _SHARE.search(text)
        if not match or match.group(1).lower() != "org":
            continue
        rows.append({"path": path, "title": _title(text)})
    return rows


def build_practices(files: dict[str, str], scope: str, source: str, as_of: str) -> dict:
    patterns = listed_practices(files)
    return {
        "schema_version": 1,
        "record_scope": scope,
        "source": source,
        "as_of": as_of,
        "gate": "open" if patterns else "closed",
        "patterns": patterns,
        "inbox_is_health": False,
    }


def _scope_line(payload: dict) -> str:
    if payload["record_scope"] == "calyx/record":
        return "Source is `calyx/record`."
    return (
        f"Source is the `{payload['source']}` checkout, not the whole memory. "
        "`calyx/record` has no memory yet."
    )


def render_practices(payload: dict) -> str:
    lines = [
        f"# Best practice — {payload['as_of']}",
        "",
        _scope_line(payload),
        "",
    ]
    if payload["gate"] == "closed":
        lines.extend(
            [
                "The gate is closed. No pattern is recommended.",
                "",
                "A pattern is listed only from `.calyx/reasoning/practices/<name>.md` when a human set `Share: org`.",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "The gate is open because a human set `Share: org` on each file below.",
                "",
            ]
        )
        for row in payload["patterns"]:
            title = row["title"] or "untitled"
            lines.append(f"- {title} — `{row['path']}`")
        lines.append("")
    lines.extend(
        [
            "The page shows the path and the title. This page does not score people.",
            "",
            "Inbox emptiness is not a health signal.",
            "",
        ]
    )
    return "\n".join(lines)


def publish_practices(repo: Path, payload: dict, record_script: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / ".calyx" / "reasoning" / "reports" / "best-practice"
        folder.mkdir(parents=True)
        (folder / "latest.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        (folder / "latest.md").write_text(render_practices(payload), encoding="utf-8")
        subprocess.run(
            [
                "bash",
                str(record_script),
                "--repo",
                str(repo),
                "import",
                "--from-dir",
                str(root),
                "--message",
                "calyx: best practice",
            ],
            check=True,
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the best-practice page onto calyx/record.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--now", default="")
    args = parser.parse_args(argv)
    from calyx_record_sweep import load_source, require_project_root

    repo = require_project_root(Path(args.project_root))
    script = Path(__file__).resolve().parent / "calyx-record.sh"
    scope, source, files = load_source(repo)
    if scope == "checkout":
        subprocess.run(["bash", str(script), "--repo", str(repo), "sync-worktree"], check=True)
        scope, source, files = load_source(repo)
    today = date.fromisoformat(args.now) if args.now else datetime.now(timezone.utc).date()
    payload = build_practices(files, scope, source, today.isoformat())
    existing = files.get(".calyx/reasoning/reports/best-practice/latest.json")
    if existing:
        try:
            if json.loads(existing) == payload:
                print("calyx-best-practice: already current")
                return 0
        except json.JSONDecodeError:
            pass
    publish_practices(repo, payload, script)
    print(f"calyx-best-practice: gate {payload['gate']}, from {scope}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
