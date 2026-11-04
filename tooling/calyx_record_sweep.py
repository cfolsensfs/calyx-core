#!/usr/bin/env python3
"""Catch-up sweep over Calyx memory.

Reads calyx/record when that ref has memory. Otherwise reads the checkout and
says so. Writes the sweep back onto calyx/record. Does not check out the branch.
A missing Friday stays a gap. Inbox emptiness is not a health signal.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from calyx_resolve import AdrRecord, current_policy, resolve_adrs

SKIP_REASONING = ("/inbox/", "/record-conflicts/", "/reports/")
VERDICT_HEADER = re.compile(r"^\s*\|[^\n]*\bVerdict\b", re.IGNORECASE | re.MULTILINE)
TRIGGERED = re.compile(r"10th man[^\n]{0,80}trigger|triggered[^\n]{0,40}10th man", re.IGNORECASE)
DEDICATED_NAME = re.compile(r"10th[- ]man|pre-mortem", re.IGNORECASE)
DEDICATED_TITLE = re.compile(r"^#\s+.*(?:10th[- ]man|pre-mortem)\b", re.IGNORECASE)


def bundle_root() -> Path:
    return Path(__file__).resolve().parents[1]


def resolve_project_root(start: Path) -> Path:
    """Git toplevel of start. A subdirectory is not a project root."""
    start = start.resolve()
    proc = _git(start, "rev-parse", "--show-toplevel")
    if proc.returncode == 0 and proc.stdout.strip():
        return Path(proc.stdout.strip())
    return start


def require_project_root(start: Path) -> Path:
    repo = resolve_project_root(start)
    if repo == bundle_root():
        print(
            "calyx: this checkout is the Calyx bundle, not a project that pins it.\n"
            "Run it from the project root:\n"
            "  bash .calyx/core/tooling/calyx-ui.sh\n"
            "The page is written to that project's .calyx/reasoning/reports/ui/index.html",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return repo


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def _ref_exists(repo: Path, ref: str) -> bool:
    return _git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode == 0


def _memory_paths_from_ref(repo: Path, ref: str) -> list[str]:
    proc = _git(
        repo,
        "ls-tree",
        "-r",
        "--name-only",
        ref,
        "--",
        ".calyx/reasoning",
        ".calyx/decisions",
        ".calyx/taxonomy/local-tags.yaml",
    )
    if proc.returncode != 0:
        return []
    return [line for line in proc.stdout.splitlines() if line and "/inbox/" not in f"/{line}"]


def _read_ref(repo: Path, ref: str, path: str) -> str:
    proc = _git(repo, "show", f"{ref}:{path}")
    if proc.returncode != 0:
        return ""
    return proc.stdout


def _memory_paths_from_worktree(repo: Path) -> list[str]:
    root = repo / ".calyx"
    if not root.is_dir():
        return []
    paths: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(repo).as_posix()
        if rel.startswith(".calyx/reasoning/inbox/"):
            continue
        if rel.startswith(".calyx/reasoning/") or rel.startswith(".calyx/decisions/") or rel == ".calyx/taxonomy/local-tags.yaml":
            paths.append(rel)
    return sorted(paths)


def _read_worktree(repo: Path, path: str) -> str:
    file = repo / path
    if not file.is_file():
        return ""
    return file.read_text(encoding="utf-8", errors="ignore")


def load_source(repo: Path) -> tuple[str, str, dict[str, str]]:
    """Return scope, source label, and path→text for Calyx memory."""
    if _ref_exists(repo, "calyx/record") and _memory_paths_from_ref(repo, "calyx/record"):
        paths = _memory_paths_from_ref(repo, "calyx/record")
        return "calyx/record", "calyx/record", {path: _read_ref(repo, "calyx/record", path) for path in paths}
    paths = _memory_paths_from_worktree(repo)
    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() or "HEAD"
    return "checkout", branch, {path: _read_worktree(repo, path) for path in paths}


def has_options_table(text: str) -> bool:
    return VERDICT_HEADER.search(text) is not None


def journal_logs(files: dict[str, str]) -> list[str]:
    logs = []
    for path in sorted(files):
        if not path.startswith(".calyx/reasoning/") or not path.endswith(".md"):
            continue
        if path.count("/") != 2:
            continue
        name = path.rsplit("/", 1)[-1]
        if "eow-governance" in name or name.startswith("_"):
            continue
        logs.append(path)
    return logs


def _iso_week_friday(name: str) -> date | None:
    match = re.fullmatch(r"(\d{4})-W(\d{2})", name)
    if not match:
        return None
    return date.fromisocalendar(int(match.group(1)), int(match.group(2)), 5)


def prior_sweep_dates(files: dict[str, str]) -> list[date]:
    found: set[date] = set()
    for path, text in files.items():
        name = path.rsplit("/", 1)[-1]
        stem = name[:-3] if name.endswith(".md") else name
        match = re.match(r"^(\d{4}-\d{2}-\d{2})", stem)
        if match and ("eow" in name or "sweep" in name):
            found.add(date.fromisoformat(match.group(1)))
        if path.endswith("/sweep.json"):
            try:
                payload = json.loads(text)
            except json.JSONDecodeError:
                payload = {}
            raw = payload.get("sweep_date")
            if isinstance(raw, str):
                found.add(date.fromisoformat(raw))
            folder = path.split("/")[-2]
            folder_day = _parse_day(folder)
            if folder_day:
                found.add(folder_day)
        if path.endswith("/eow-report.md"):
            folder = path.split("/")[-2]
            friday = _iso_week_friday(folder) or _parse_day(folder)
            if friday:
                found.add(friday)
    return sorted(found)


def _parse_day(value: str) -> date | None:
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def skipped_fridays(last: date | None, today: date) -> list[str]:
    if last is None:
        return []
    cursor = last + timedelta(days=1)
    days: list[str] = []
    while cursor < today:
        if cursor.weekday() == 4:
            days.append(cursor.isoformat())
        cursor += timedelta(days=1)
    return days


def tenth_man_state(files: dict[str, str]) -> dict[str, object]:
    dedicated = []
    for path, text in files.items():
        if not path.startswith(".calyx/reasoning/") or path.count("/") != 2:
            continue
        title = text.splitlines()[0] if text else ""
        name = path.rsplit("/", 1)[-1]
        if "eow" in name.lower() or "sweep" in name.lower():
            continue
        if DEDICATED_NAME.search(name) or DEDICATED_TITLE.search(title):
            dedicated.append(path)
    if dedicated:
        return {"state": "written", "log_path": sorted(dedicated)[0], "evidence": None}
    evidence = None
    for path, text in files.items():
        lowered = path.lower()
        if "eow" not in lowered and "sweep" not in lowered:
            continue
        if TRIGGERED.search(text):
            evidence = path
            break
    if evidence:
        return {"state": "triggered_unwritten", "log_path": None, "evidence": evidence}
    return {"state": "not_triggered", "log_path": None, "evidence": None}


def _adr_payload(item: AdrRecord) -> dict:
    return {
        "number": item.number,
        "path": item.path,
        "status_token": item.status_token,
        "status_legal": item.status_legal,
        "role": item.role,
        "supersedes": list(item.supersedes),
        "superseded_by": list(item.superseded_by),
        "header_date": item.header_date,
        "open_action_age_days": item.open_action_age_days,
    }


def build_sweep(files: dict[str, str], scope: str, source: str, today: date) -> dict:
    adr_items = [
        (path, text)
        for path, text in files.items()
        if path.startswith(".calyx/decisions/") and path.endswith(".md")
    ]
    records = resolve_adrs(adr_items, today)
    logs = journal_logs(files)
    missing_options = [path for path in logs if not has_options_table(files[path])]
    dates = [item for item in prior_sweep_dates(files) if item < today]
    last = dates[-1] if dates else None
    gap_days = (today - last).days if last else None
    skipped = skipped_fridays(last, today)
    return {
        "schema_version": 1,
        "sweep_date": today.isoformat(),
        "record_scope": scope,
        "source": source,
        "latest_prior_sweep": last.isoformat() if last else None,
        "gap_days": gap_days,
        "combined": bool(gap_days is not None and gap_days > 14 and skipped),
        "skipped_dates": skipped,
        "no_prior_sweep": last is None,
        "current_policy": current_policy(records),
        "adrs": [_adr_payload(item) for item in records],
        "logs_missing_options_table": missing_options,
        "tenth_man": tenth_man_state(files),
        "inbox_is_health": False,
    }


def render_markdown(payload: dict) -> str:
    scope = payload["record_scope"]
    if scope == "calyx/record":
        scope_line = "Source is `calyx/record`."
    else:
        scope_line = f"Source is the `{payload['source']}` checkout, not the whole memory. `calyx/record` has no memory yet."
    skipped = payload["skipped_dates"]
    if payload["no_prior_sweep"]:
        gap_line = "No earlier sweep is on this source. This file does not backfill one."
    elif payload["combined"]:
        gap_line = (
            f"Combined sweep. Gap is {payload['gap_days']} days since {payload['latest_prior_sweep']}. "
            f"Skipped Fridays: {', '.join(skipped)}."
        )
    elif skipped:
        gap_line = f"Skipped Fridays since {payload['latest_prior_sweep']}: {', '.join(skipped)}."
    else:
        gap_line = f"No skipped Friday since {payload['latest_prior_sweep']}."

    def numbers(role: str) -> str:
        rows = [item["number"] + " " + (item["status_token"] or "missing") for item in payload["adrs"] if item["role"] == role]
        return "\n".join(f"- {row}" for row in rows) if rows else "- none"

    missing = payload["logs_missing_options_table"]
    missing_block = "\n".join(f"- `{path}`" for path in missing) if missing else "- none"
    tenth = payload["tenth_man"]
    tenth_line = tenth["state"]
    if tenth.get("log_path"):
        tenth_line += f" — `{tenth['log_path']}`"
    elif tenth.get("evidence"):
        tenth_line += f" — evidence `{tenth['evidence']}`"
    policy = payload["current_policy"]
    policy_block = "\n".join(f"- {number}" for number in policy) if policy else "- none"
    return "\n".join(
        [
            f"# Calyx record sweep — {payload['sweep_date']}",
            "",
            scope_line,
            "",
            gap_line,
            "",
            "## Current policy",
            "",
            "Ratified status lines only. A proposed superseder is not current. Superseded Decision text is not policy.",
            "",
            policy_block,
            "",
            "## Proposed",
            "",
            numbers("proposed"),
            "",
            "## Historical",
            "",
            numbers("historical"),
            "",
            "## Illegal status token",
            "",
            numbers("illegal"),
            "",
            "## Logs without an options table",
            "",
            missing_block,
            "",
            "## 10th Man",
            "",
            f"- {tenth_line}",
            "",
            "Inbox emptiness is not a health signal.",
            "",
        ]
    )


def latest_sweep_age(files: dict[str, str], today: date) -> int | None:
    dates = prior_sweep_dates(files)
    if not dates:
        return None
    return (today - dates[-1]).days


def write_sweep(repo: Path, payload: dict, record_script: Path, extras: dict[str, str] | None = None) -> None:
    day = payload["sweep_date"]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / ".calyx" / "reasoning" / "reports" / "sweep" / day
        folder.mkdir(parents=True)
        (folder / "sweep.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        (folder / "sweep.md").write_text(render_markdown(payload), encoding="utf-8")
        for rel, text in (extras or {}).items():
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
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
                f"calyx: sweep {day}",
            ],
            check=True,
        )


def existing_payload(files: dict[str, str], today: date) -> dict | None:
    path = f".calyx/reasoning/reports/sweep/{today.isoformat()}/sweep.json"
    raw = files.get(path)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Catch-up sweep onto calyx/record.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--now", default="", help="Sweep date YYYY-MM-DD. Default: today UTC.")
    parser.add_argument("--if-older-than", type=int, default=0, help="Exit 0 when the latest sweep is younger than N days.")
    args = parser.parse_args(argv)
    repo = require_project_root(Path(args.project_root))
    today = date.fromisoformat(args.now) if args.now else datetime.now(timezone.utc).date()
    script = Path(__file__).resolve().parent / "calyx-record.sh"
    scope, source, files = load_source(repo)
    if scope == "checkout" and (_git(repo, "rev-parse", "--is-inside-work-tree").returncode == 0):
        subprocess.run(["bash", str(script), "--repo", str(repo), "sync-worktree"], check=True)
        scope, source, files = load_source(repo)
    if args.if_older_than:
        age = latest_sweep_age(files, today)
        if age is not None and age < args.if_older_than:
            print(f"calyx-sweep: latest sweep is {age} days old; skipping")
            return 0
    payload = build_sweep(files, scope, source, today)
    previous = existing_payload(files, today)
    ready = all(
        path in files
        for path in (
            ".calyx/reasoning/reports/journal/latest.md",
            ".calyx/reasoning/reports/report-card/latest.md",
            ".calyx/reasoning/reports/dashboard/latest.md",
            ".calyx/reasoning/reports/best-practice/latest.md",
            ".calyx/reasoning/reports/ui/index.html",
        )
    )
    if previous == payload and ready:
        print(f"calyx-sweep: {today.isoformat()} already on the source")
        return 0
    from calyx_best_practice import build_practices, render_practices
    from calyx_dashboard import build_dashboard, render_dashboard
    from calyx_journal import build_journal, render_journal
    from calyx_report import build_report, render_report
    from calyx_ui import render_ui

    journal = build_journal(files, scope, source)
    card = build_report(payload, journal)
    board = build_dashboard(payload, journal, files)
    practice = build_practices(files, scope, source, payload["sweep_date"])
    extras = {
        ".calyx/reasoning/reports/journal/latest.json": json.dumps(journal, indent=2) + "\n",
        ".calyx/reasoning/reports/journal/latest.md": render_journal(journal),
        ".calyx/reasoning/reports/report-card/latest.json": json.dumps(card, indent=2) + "\n",
        ".calyx/reasoning/reports/report-card/latest.md": render_report(card),
        ".calyx/reasoning/reports/dashboard/latest.json": json.dumps(board, indent=2) + "\n",
        ".calyx/reasoning/reports/dashboard/latest.md": render_dashboard(board),
        ".calyx/reasoning/reports/best-practice/latest.json": json.dumps(practice, indent=2) + "\n",
        ".calyx/reasoning/reports/best-practice/latest.md": render_practices(practice),
        ".calyx/reasoning/reports/ui/index.html": render_ui(payload, journal, card, practice),
    }
    write_sweep(repo, payload, script, extras)
    from calyx_ui import write_worktree

    write_worktree(repo, extras[".calyx/reasoning/reports/ui/index.html"])
    print(f"calyx-sweep: wrote {today.isoformat()} from {scope}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
