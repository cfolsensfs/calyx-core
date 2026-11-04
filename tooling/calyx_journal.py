"""Build Journal: one dated reasoning log, centered on the verdict.

A log with no options table is unfinished. The ship list is not shown in its place.
Lines that look like URLs, addresses, or credentials are left off the page.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

from calyx_record_sweep import has_options_table, journal_logs, load_source, require_project_root

_THREAD = re.compile(r"thread[- ](\d+)", re.IGNORECASE)
_SENSITIVE = re.compile(
    r"https?://|\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b|\b(?:api[_-]?key|secret|password|jwt|bearer)\b",
    re.IGNORECASE,
)
_HEADING = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
_ADR = re.compile(r"ADR-(\d+)", re.IGNORECASE)


def _title(text: str, path: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            title = re.sub(r"^Reasoning log:\s*", "", line[2:].strip(), flags=re.IGNORECASE)
            return title or Path(path).stem
    return Path(path).stem


def _date(path: str) -> str:
    match = re.search(r"(\d{4}-\d{2}-\d{2})", path)
    return match.group(1) if match else ""


def _thread(text: str) -> str | None:
    match = _THREAD.search(text)
    return match.group(1) if match else None


def _section(text: str, heading: str) -> str:
    match = re.search(
        rf"^##\s+{re.escape(heading)}[^\n]*\n(.*?)(?=^##\s|\Z)",
        text,
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )
    return match.group(1).strip() if match else ""


def _options(text: str) -> list[dict[str, str]]:
    if not has_options_table(text):
        return []
    lines = text.splitlines()
    header_at = None
    for index, line in enumerate(lines):
        if line.strip().startswith("|") and re.search(r"\bVerdict\b", line, re.IGNORECASE):
            header_at = index
            break
    if header_at is None:
        return []
    headers = [cell.strip().lower() for cell in lines[header_at].strip().strip("|").split("|")]
    try:
        option_at = next(index for index, name in enumerate(headers) if "option" in name)
        verdict_at = next(index for index, name in enumerate(headers) if "verdict" in name)
    except StopIteration:
        return []
    rows: list[dict[str, str]] = []
    for line in lines[header_at + 1 :]:
        if not line.strip().startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells or set(cells[0]) <= set("-: "):
            continue
        if len(cells) <= max(option_at, verdict_at):
            continue
        rows.append({"option": cells[option_at], "verdict": cells[verdict_at]})
    return rows


def _adrs(text: str) -> list[str]:
    found: list[str] = []
    for raw in _ADR.findall(_section(text, "Artifacts")):
        number = f"ADR-{int(raw):04d}"
        if number not in found:
            found.append(number)
    return found


def _outcome(text: str) -> list[str]:
    kept: list[str] = []
    for line in _section(text, "Outcome").splitlines():
        stripped = line.strip()
        if not stripped or _SENSITIVE.search(stripped):
            continue
        kept.append(stripped)
        if len(kept) == 2:
            break
    return kept


def _pointer(text: str) -> str:
    body = _section(text, "10th Man / pre-mortem pointer")
    if not body:
        for match in _HEADING.finditer(text):
            if re.search(r"10th man|pre-mortem", match.group(1), re.IGNORECASE):
                body = _section(text, match.group(1))
                break
    lines = [line.strip() for line in body.splitlines() if line.strip() and not _SENSITIVE.search(line)]
    return " ".join(lines[:2])


def build_journal(files: dict[str, str], scope: str, source: str) -> dict:
    entries = []
    for path in journal_logs(files):
        text = files[path]
        finished = has_options_table(text)
        entry = {
            "path": path,
            "date": _date(path),
            "title": _title(text, path),
            "thread": _thread(text),
            "finished": finished,
            "options": _options(text) if finished else [],
            "adrs": _adrs(text) if finished else [],
            "outcome": _outcome(text) if finished else [],
            "tenth_man_pointer": _pointer(text) if finished else "",
        }
        entries.append(entry)
    entries.sort(key=lambda item: (item["date"], item["path"]), reverse=True)
    finished_count = sum(1 for item in entries if item["finished"])
    return {
        "schema_version": 1,
        "record_scope": scope,
        "source": source,
        "finished_count": finished_count,
        "unfinished_count": len(entries) - finished_count,
        "entries": entries,
    }


def render_journal(payload: dict) -> str:
    if payload["record_scope"] == "calyx/record":
        scope = "Source is `calyx/record`."
    else:
        scope = (
            f"Source is the `{payload['source']}` checkout, not the whole memory. "
            "`calyx/record` has no memory yet."
        )
    lines = [
        "# Build journal",
        "",
        scope,
        "",
        f"{payload['finished_count']} finished. {payload['unfinished_count']} unfinished.",
        "",
    ]
    if not payload["entries"]:
        lines.append("No dated reasoning logs on this source.")
        lines.append("")
        return "\n".join(lines)
    for entry in payload["entries"]:
        thread = f" Thread {entry['thread']}." if entry["thread"] else ""
        lines.append(f"## {entry['date']} — {entry['title']}")
        lines.append("")
        if not entry["finished"]:
            lines.append(
                "Unfinished. This log has no options table, so a rejected alternative cannot be recovered from it."
            )
            lines.append("")
            lines.append(f"`{entry['path']}`")
            lines.append("")
            continue
        adrs = ", ".join(entry["adrs"]) if entry["adrs"] else "none"
        lines.append(f"{thread} ADR: {adrs}.".strip())
        lines.append("")
        for row in entry["options"]:
            lines.append(f"- {row['verdict']}: {row['option']}")
        if entry["outcome"]:
            lines.append("")
            lines.append("Outcome: " + " ".join(entry["outcome"]))
        if entry["tenth_man_pointer"]:
            lines.append("")
            lines.append("10th Man pointer, not a written pass: " + entry["tenth_man_pointer"])
        lines.append("")
        lines.append(f"`{entry['path']}`")
        lines.append("")
    return "\n".join(lines)


def publish_journal(repo: Path, payload: dict, record_script: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / ".calyx" / "reasoning" / "reports" / "journal"
        folder.mkdir(parents=True)
        (folder / "latest.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        (folder / "latest.md").write_text(render_journal(payload), encoding="utf-8")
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
                "calyx: build journal",
            ],
            check=True,
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the Build Journal onto calyx/record.")
    parser.add_argument("--project-root", default=".")
    args = parser.parse_args(argv)
    repo = require_project_root(Path(args.project_root))
    script = Path(__file__).resolve().parent / "calyx-record.sh"
    scope, source, files = load_source(repo)
    if scope == "checkout":
        subprocess.run(["bash", str(script), "--repo", str(repo), "sync-worktree"], check=True)
        scope, source, files = load_source(repo)
    payload = build_journal(files, scope, source)
    existing = files.get(".calyx/reasoning/reports/journal/latest.json")
    if existing:
        try:
            if json.loads(existing) == payload:
                print("calyx-journal: already current")
                return 0
        except json.JSONDecodeError:
            pass
    publish_journal(repo, payload, script)
    print(
        f"calyx-journal: {payload['finished_count']} finished, "
        f"{payload['unfinished_count']} unfinished, from {scope}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
