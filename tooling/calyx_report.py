"""Report card: one row per artifact. The record is graded, not a person."""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path


def build_report(sweep: dict, journal: dict) -> dict:
    log_rows = [
        {
            "kind": "reasoning-log",
            "path": entry["path"],
            "date": entry["date"],
            "thread": entry["thread"],
            "options_table": "present" if entry["finished"] else "missing",
        }
        for entry in journal["entries"]
    ]
    adr_rows = [
        {
            "kind": "adr",
            "number": item["number"],
            "path": item["path"],
            "status_token": item["status_token"],
            "status_legal": item["status_legal"],
            "role": item["role"],
            "open_action_age_days": item["open_action_age_days"],
        }
        for item in sweep["adrs"]
    ]
    return {
        "schema_version": 1,
        "record_scope": sweep["record_scope"],
        "source": sweep["source"],
        "as_of": sweep["sweep_date"],
        "counts": {
            "unfinished_logs": journal["unfinished_count"],
            "finished_logs": journal["finished_count"],
            "illegal_status": sum(1 for row in adr_rows if row["role"] == "illegal"),
            "proposed": sum(1 for row in adr_rows if row["role"] == "proposed"),
            "current": len(sweep["current_policy"]),
        },
        "sweep": {
            "latest_prior_sweep": sweep["latest_prior_sweep"],
            "gap_days": sweep["gap_days"],
            "combined": sweep["combined"],
            "skipped_dates": sweep["skipped_dates"],
            "no_prior_sweep": sweep["no_prior_sweep"],
        },
        "tenth_man": sweep["tenth_man"],
        "logs": log_rows,
        "adrs": adr_rows,
        "inbox_is_health": False,
    }


def _scope_line(payload: dict) -> str:
    if payload["record_scope"] == "calyx/record":
        return "Source is `calyx/record`."
    return (
        f"Source is the `{payload['source']}` checkout, not the whole memory. "
        "`calyx/record` has no memory yet."
    )


def render_report(payload: dict) -> str:
    counts = payload["counts"]
    sweep = payload["sweep"]
    tenth = payload["tenth_man"]
    tenth_line = tenth["state"]
    if tenth.get("log_path"):
        tenth_line += f" — `{tenth['log_path']}`"
    elif tenth.get("evidence"):
        tenth_line += f" — evidence `{tenth['evidence']}`"
    if sweep["no_prior_sweep"]:
        gap = "No earlier sweep. Nothing was backfilled."
    elif sweep["skipped_dates"]:
        gap = "Skipped Fridays: " + ", ".join(sweep["skipped_dates"])
    else:
        gap = f"No skipped Friday since {sweep['latest_prior_sweep']}."
    lines = [
        f"# Report card — {payload['as_of']}",
        "",
        _scope_line(payload),
        "",
        "One row per artifact. This card does not score people.",
        "",
        f"Unfinished logs: {counts['unfinished_logs']}. Illegal status tokens: {counts['illegal_status']}. Proposed ADRs: {counts['proposed']}. Current policy: {counts['current']}.",
        "",
        f"10th Man: {tenth_line}.",
        "",
        gap,
        "",
        "## Logs",
        "",
    ]
    if payload["logs"]:
        for row in payload["logs"]:
            thread = f", thread {row['thread']}" if row["thread"] else ""
            lines.append(f"- {row['date']} `{row['path']}` — options table {row['options_table']}{thread}")
    else:
        lines.append("- none")
    lines.extend(["", "## ADRs", ""])
    if payload["adrs"]:
        for row in payload["adrs"]:
            token = row["status_token"] or "missing"
            age = ""
            if row["role"] == "proposed" and row["open_action_age_days"] is not None:
                age = f", open {row['open_action_age_days']} days"
            legal = "" if row["status_legal"] else ", illegal token"
            lines.append(f"- {row['number']} {token} — {row['role']}{legal}{age}")
    else:
        lines.append("- none")
    lines.extend(["", "Inbox emptiness is not a health signal.", ""])
    return "\n".join(lines)


def publish_report(repo: Path, payload: dict, record_script: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / ".calyx" / "reasoning" / "reports" / "report-card"
        folder.mkdir(parents=True)
        (folder / "latest.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        (folder / "latest.md").write_text(render_report(payload), encoding="utf-8")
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
                "calyx: report card",
            ],
            check=True,
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the report card onto calyx/record.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--now", default="")
    args = parser.parse_args(argv)
    from calyx_journal import build_journal
    from calyx_record_sweep import build_sweep, load_source, require_project_root

    repo = require_project_root(Path(args.project_root))
    script = Path(__file__).resolve().parent / "calyx-record.sh"
    scope, source, files = load_source(repo)
    if scope == "checkout":
        subprocess.run(["bash", str(script), "--repo", str(repo), "sync-worktree"], check=True)
        scope, source, files = load_source(repo)
    from datetime import date, datetime, timezone

    today = date.fromisoformat(args.now) if args.now else datetime.now(timezone.utc).date()
    sweep = build_sweep(files, scope, source, today)
    journal = build_journal(files, scope, source)
    payload = build_report(sweep, journal)
    existing = files.get(".calyx/reasoning/reports/report-card/latest.json")
    if existing:
        try:
            if json.loads(existing) == payload:
                print("calyx-report: already current")
                return 0
        except json.JSONDecodeError:
            pass
    publish_report(repo, payload, script)
    print(f"calyx-report: {payload['counts']['unfinished_logs']} unfinished logs, from {scope}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
