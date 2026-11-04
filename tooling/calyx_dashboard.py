"""Dashboard: the record on one page, grouped by thread.

Tags are not the index. Decision prose is not copied. People are not scored.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

_LANE = re.compile(r"^\*\*Lane:\*\*\s*(.+)$", re.MULTILINE)
_THREAD_IN_LANE = re.compile(r"\s*/?\s*thread[- ]\d+\s*", re.IGNORECASE)
_DIGEST = re.compile(r"^\.calyx/reasoning/reports/monthly/(\d{4}-\d{2})-monthly-digest\.md$")


def _lane(text: str) -> str | None:
    match = _LANE.search(text)
    if not match:
        return None
    lane = _THREAD_IN_LANE.sub(" ", match.group(1)).strip(" /")
    return lane or None


def missing_digests(files: dict[str, str], as_of: date) -> dict:
    present = sorted({match.group(1) for path in files if (match := _DIGEST.match(path))})
    if not present:
        return {"rhythm": False, "present": [], "missing": []}
    year, month = (int(part) for part in present[0].split("-"))
    if month == 12:
        cursor = (year + 1, 1)
    else:
        cursor = (year, month + 1)
    end = (as_of.year, as_of.month)
    missing: list[str] = []
    while cursor < end:
        key = f"{cursor[0]:04d}-{cursor[1]:02d}"
        if key not in present:
            missing.append(key)
        if cursor[1] == 12:
            cursor = (cursor[0] + 1, 1)
        else:
            cursor = (cursor[0], cursor[1] + 1)
    return {"rhythm": True, "present": present, "missing": missing}


def _adr_row(item: dict) -> dict:
    return {
        "number": item["number"],
        "path": item["path"],
        "status_token": item["status_token"],
        "status_legal": item["status_legal"],
        "role": item["role"],
        "supersedes": list(item["supersedes"]),
        "superseded_by": list(item["superseded_by"]),
        "ratified_date": item["header_date"] if item["role"] == "current" else None,
        "open_action_age_days": item["open_action_age_days"] if item["role"] == "proposed" else None,
    }


def build_dashboard(sweep: dict, journal: dict, files: dict[str, str]) -> dict:
    adrs = {item["number"]: _adr_row(item) for item in sweep["adrs"]}
    groups: dict[str | None, dict] = {}
    cited: set[str] = set()
    for entry in journal["entries"]:
        key = entry["thread"]
        group = groups.setdefault(key, {"thread": key, "logs": [], "adrs": []})
        group["logs"].append(
            {
                "date": entry["date"],
                "path": entry["path"],
                "options_table": "present" if entry["finished"] else "missing",
                "lane": _lane(files.get(entry["path"], "")),
            }
        )
        if entry["finished"]:
            for number in entry["adrs"]:
                row = adrs.get(number)
                if row and number not in {item["number"] for item in group["adrs"]}:
                    group["adrs"].append(row)
                    cited.add(number)
    threads = [groups[key] for key in sorted((key for key in groups if key is not None), key=int)]
    if None in groups:
        threads.append(groups[None])
    return {
        "schema_version": 1,
        "record_scope": sweep["record_scope"],
        "source": sweep["source"],
        "as_of": sweep["sweep_date"],
        "groups_by": "thread",
        "current_policy": list(sweep["current_policy"]),
        "sweep": {
            "latest_prior_sweep": sweep["latest_prior_sweep"],
            "gap_days": sweep["gap_days"],
            "combined": sweep["combined"],
            "skipped_dates": sweep["skipped_dates"],
            "no_prior_sweep": sweep["no_prior_sweep"],
        },
        "tenth_man": sweep["tenth_man"],
        "monthly_digests": missing_digests(files, date.fromisoformat(sweep["sweep_date"])),
        "threads": threads,
        "uncited_adrs": [adrs[number] for number in adrs if number not in cited],
        "inbox_is_health": False,
    }


def _scope_line(payload: dict) -> str:
    if payload["record_scope"] == "calyx/record":
        return "Source is `calyx/record`."
    return (
        f"Source is the `{payload['source']}` checkout, not the whole memory. "
        "`calyx/record` has no memory yet."
    )


def _adr_line(row: dict) -> str:
    token = row["status_token"] or "missing"
    legal = "" if row["status_legal"] else ", illegal token"
    supersedes = ", ".join(row["supersedes"]) or "none"
    superseded = ", ".join(row["superseded_by"]) or "none"
    extra = ""
    if row["role"] == "current" and row["ratified_date"]:
        extra = f", ratified {row['ratified_date']}"
    elif row["role"] == "proposed" and row["open_action_age_days"] is not None:
        extra = f", open {row['open_action_age_days']} days"
    return (
        f"- {row['number']} {token} — {row['role']}{legal}{extra}; "
        f"supersedes {supersedes}; superseded by {superseded}"
    )


def render_dashboard(payload: dict) -> str:
    tenth = payload["tenth_man"]
    tenth_line = tenth["state"]
    if tenth.get("log_path"):
        tenth_line += f" — `{tenth['log_path']}`"
    elif tenth.get("evidence"):
        tenth_line += f" — evidence `{tenth['evidence']}`"
    sweep = payload["sweep"]
    if sweep["no_prior_sweep"]:
        gap = "No earlier sweep. Nothing was backfilled."
    elif sweep["skipped_dates"]:
        gap = "Skipped Fridays: " + ", ".join(sweep["skipped_dates"])
    else:
        gap = f"No skipped Friday since {sweep['latest_prior_sweep']}."
    digests = payload["monthly_digests"]
    if not digests["rhythm"]:
        digest_line = "No monthly digest on this source. No missing months were invented."
    elif digests["missing"]:
        digest_line = "Months with no digest file: " + ", ".join(digests["missing"])
    else:
        digest_line = "Every month between the first digest and this sweep has a digest file."
    policy = ", ".join(payload["current_policy"]) if payload["current_policy"] else "none"
    lines = [
        f"# Dashboard — {payload['as_of']}",
        "",
        _scope_line(payload),
        "",
        "Grouped by thread. This page does not score people.",
        "",
        f"Current policy: {policy}.",
        "",
        f"10th Man: {tenth_line}.",
        "",
        gap,
        "",
        digest_line,
        "",
        "No pattern is recommended.",
        "",
    ]
    if not payload["threads"] and not payload["uncited_adrs"]:
        lines.extend(["No reasoning logs or ADRs on this source.", ""])
    for group in payload["threads"]:
        heading = f"## Thread {group['thread']}" if group["thread"] else "## No thread"
        lines.extend([heading, ""])
        for row in group["logs"]:
            lane = f". Lane {row['lane']}" if row["lane"] else ""
            lines.append(f"- {row['date']} `{row['path']}` — options table {row['options_table']}{lane}")
        if group["adrs"]:
            lines.extend(["", "Cited by a finished log in this thread:", ""])
            lines.extend(_adr_line(row) for row in group["adrs"])
        lines.append("")
    if payload["uncited_adrs"]:
        lines.extend(["## ADRs not cited by a finished log", ""])
        lines.extend(_adr_line(row) for row in payload["uncited_adrs"])
        lines.append("")
    lines.extend(["Inbox emptiness is not a health signal.", ""])
    return "\n".join(lines)


def publish_dashboard(repo: Path, payload: dict, record_script: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / ".calyx" / "reasoning" / "reports" / "dashboard"
        folder.mkdir(parents=True)
        (folder / "latest.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        (folder / "latest.md").write_text(render_dashboard(payload), encoding="utf-8")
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
                "calyx: dashboard",
            ],
            check=True,
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the dashboard onto calyx/record.")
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
    today = date.fromisoformat(args.now) if args.now else datetime.now(timezone.utc).date()
    sweep = build_sweep(files, scope, source, today)
    journal = build_journal(files, scope, source)
    payload = build_dashboard(sweep, journal, files)
    existing = files.get(".calyx/reasoning/reports/dashboard/latest.json")
    if existing:
        try:
            if json.loads(existing) == payload:
                print("calyx-dashboard: already current")
                return 0
        except json.JSONDecodeError:
            pass
    publish_dashboard(repo, payload, script)
    print(f"calyx-dashboard: {len(payload['threads'])} threads, from {scope}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
