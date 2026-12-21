"""Three local pages for how Calyx is operating and what the journal learned.

The sweep writes one HTML file onto calyx/record. It embeds no network assets.
Decision prose stays off the page. A closed best-practice gate recommends nothing.
"""

from __future__ import annotations

import argparse
import html
import re
import subprocess
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path


def _esc(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


_URI_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def _reading_link(target: str) -> bool:
    """Relative paths and #anchors only. A scheme stays escaped text."""
    if _URI_SCHEME.match(target):
        return False
    if target.startswith("#"):
        return True
    return not target.startswith(("/", "\\"))


def _inline(value: object) -> str:
    """Escape HTML, then render bold, inline code, and local links in a cell."""
    text = _esc(value)
    codes: list[str] = []

    def stash(match: re.Match[str]) -> str:
        codes.append(match.group(1))
        return f"@@CODE{len(codes) - 1}@@"

    def link(match: re.Match[str]) -> str:
        label, target = match.group(1), match.group(2)
        if not _reading_link(target):
            return match.group(0)
        return f'<a href="{target}">{label}</a>'

    text = re.sub(r"`([^`]+)`", stash, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)

    def restore(match: re.Match[str]) -> str:
        return f"<code>{codes[int(match.group(1))]}</code>"

    return re.sub(r"@@CODE(\d+)@@", restore, text)


def _scope_line(payload: dict) -> str:
    if payload.get("record_scope") == "calyx/record":
        return "Source is calyx/record."
    source = payload.get("source") or "HEAD"
    return f"Source is the {source} checkout, not the whole memory. calyx/record has no memory yet."


def _rows(headers: list[str], rows: list[list[object]]) -> str:
    head = "".join(f"<th>{_esc(cell)}</th>" for cell in headers)
    body = []
    for row in rows:
        cells = "".join(f"<td>{_inline(cell)}</td>" for cell in row)
        body.append(f"<tr>{cells}</tr>")
    if not body:
        body.append(f'<tr><td colspan="{len(headers)}">none</td></tr>')
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def _operating(sweep: dict, card: dict) -> str:
    policy = sweep.get("current_policy") or []
    policy_line = ", ".join(policy) if policy else "none"
    counts = card.get("counts") or {}
    tenth = sweep.get("tenth_man") or {}
    tenth_line = tenth.get("state") or "not_triggered"
    if tenth.get("log_path"):
        tenth_line += f" — {tenth['log_path']}"
    elif tenth.get("evidence"):
        tenth_line += f" — evidence {tenth['evidence']}"
    if sweep.get("no_prior_sweep"):
        gap = "No earlier sweep is on this source. This page does not backfill one."
    elif sweep.get("skipped_dates"):
        gap = "Skipped Fridays: " + ", ".join(sweep["skipped_dates"])
        if sweep.get("combined"):
            gap = f"Combined sweep. Gap is {sweep.get('gap_days')} days. " + gap
    else:
        gap = f"No skipped Friday since {sweep.get('latest_prior_sweep')}."
    proposed = [
        [
            item["number"],
            item.get("status_token") or "missing",
            item["role"],
            item.get("open_action_age_days") if item.get("open_action_age_days") is not None else "—",
            ", ".join(item.get("supersedes") or []) or "—",
        ]
        for item in sweep.get("adrs") or []
        if item.get("role") == "proposed"
    ]
    historical = [
        [
            item["number"],
            item.get("status_token") or "missing",
            ", ".join(item.get("superseded_by") or []) or "—",
        ]
        for item in sweep.get("adrs") or []
        if item.get("role") == "historical"
    ]
    illegal = [
        [item["number"], item.get("status_token") or "missing", "illegal"]
        for item in sweep.get("adrs") or []
        if item.get("role") == "illegal"
    ]
    return "\n".join(
        [
            "<section id='operating'>",
            "<h2>Operating</h2>",
            f"<p>{_esc(_scope_line(sweep))}</p>",
            f"<p>{_esc(gap)}</p>",
            "<h3>Current policy</h3>",
            "<p>Ratified status lines only. A proposed superseder is not current.</p>",
            f"<p>{_esc(policy_line)}</p>",
            "<h3>Proposed</h3>",
            _rows(["Number", "Token", "Role", "Open days", "Supersedes"], proposed),
            "<h3>Historical</h3>",
            _rows(["Number", "Token", "Superseded by"], historical),
            "<h3>Illegal status token</h3>",
            _rows(["Number", "Token", "Role"], illegal),
            "<h3>10th Man</h3>",
            f"<p>{_esc(tenth_line)}</p>",
            "<h3>Artifact counts</h3>",
            _rows(
                ["Count", "Value"],
                [
                    ["Finished logs", counts.get("finished_logs", 0)],
                    ["Unfinished logs", counts.get("unfinished_logs", 0)],
                    ["Current policy", counts.get("current", 0)],
                    ["Proposed", counts.get("proposed", 0)],
                    ["Illegal status", counts.get("illegal_status", 0)],
                ],
            ),
            "<p>These counts are artifacts. This page does not score people.</p>",
            "<p>Inbox emptiness is not a health signal.</p>",
            "</section>",
        ]
    )


def _learned(journal: dict) -> str:
    blocks = [
        "<section id='learned'>",
        "<h2>Learned</h2>",
        f"<p>{_esc(_scope_line(journal))}</p>",
        (
            f"<p>{journal.get('finished_count', 0)} finished. "
            f"{journal.get('unfinished_count', 0)} unfinished.</p>"
        ),
    ]
    finished = [entry for entry in journal.get("entries") or [] if entry.get("finished")]
    unfinished = [entry for entry in journal.get("entries") or [] if not entry.get("finished")]
    if not finished:
        blocks.append("<p>No finished reasoning log on this source.</p>")
    for entry in finished:
        thread = f" Thread {entry['thread']}." if entry.get("thread") else ""
        adrs = ", ".join(entry.get("adrs") or []) or "none"
        blocks.append(f"<h3>{_esc(entry.get('date'))} — {_esc(entry.get('title'))}</h3>")
        blocks.append(f"<p>{_esc((thread + ' ADR: ' + adrs).strip())}</p>")
        blocks.append(
            _rows(
                ["Option", "Verdict"],
                [[row.get("option"), row.get("verdict")] for row in entry.get("options") or []],
            )
        )
        outcome = entry.get("outcome") or []
        if outcome:
            items = "".join(f"<li>{_esc(line)}</li>" for line in outcome[:2])
            blocks.append(f"<ul>{items}</ul>")
        pointer = (entry.get("tenth_man_pointer") or "").strip()
        if pointer:
            blocks.append(f"<p>Pointer, not a written pass. {_esc(pointer)}</p>")
    blocks.append("<h3>Unfinished</h3>")
    blocks.append("<p>These logs have no options table. The page names the path and stops.</p>")
    if unfinished:
        blocks.append(
            _rows(
                ["Date", "Path"],
                [[entry.get("date"), entry.get("path")] for entry in unfinished],
            )
        )
    else:
        blocks.append("<p>none</p>")
    blocks.append("</section>")
    return "\n".join(blocks)


def _practice(practice: dict) -> str:
    blocks = [
        "<section id='practice'>",
        "<h2>Best practice</h2>",
        f"<p>{_esc(_scope_line(practice))}</p>",
    ]
    if practice.get("gate") != "open":
        blocks.append("<p>The gate is closed. No pattern is recommended.</p>")
    else:
        blocks.append(
            _rows(
                ["Title", "Path"],
                [[row.get("title") or "untitled", row.get("path")] for row in practice.get("patterns") or []],
            )
        )
    blocks.append("</section>")
    return "\n".join(blocks)


def render_ui(sweep: dict, journal: dict, card: dict, practice: dict) -> str:
    as_of = _esc(sweep.get("sweep_date") or practice.get("as_of") or "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Calyx — {as_of}</title>
<style>
  body {{ margin: 0; font: 16px/1.45 ui-sans-serif, system-ui, sans-serif; color: #1c1c1c; background: #f6f5f2; }}
  header, main {{ max-width: 52rem; margin: 0 auto; padding: 1.25rem 1.25rem 2rem; }}
  nav a {{ margin-right: 1rem; }}
  h1 {{ font-size: 1.5rem; font-weight: 600; margin: 0 0 0.25rem; }}
  h2 {{ font-size: 1.2rem; margin: 2rem 0 0.5rem; }}
  h3 {{ font-size: 1rem; margin: 1.25rem 0 0.35rem; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; }}
  th, td {{ text-align: left; padding: 0.35rem 0.5rem; border-bottom: 1px solid #ddd; vertical-align: top; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.92em; }}
  a {{ color: #0b57d0; }}
  p {{ margin: 0.4rem 0; }}
</style>
</head>
<body>
<header>
  <h1>Calyx</h1>
  <p>{_esc(_scope_line(sweep))}</p>
  <nav>
    <a href="#operating">Operating</a>
    <a href="#learned">Learned</a>
    <a href="#practice">Best practice</a>
  </nav>
</header>
<main>
{_operating(sweep, card)}
{_learned(journal)}
{_practice(practice)}
</main>
</body>
</html>
"""


def write_worktree(repo: Path, page: str) -> Path:
    dest = repo / ".calyx" / "reasoning" / "reports" / "ui" / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding="utf-8")
    return dest


def publish_ui(repo: Path, page: str, record_script: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / ".calyx" / "reasoning" / "reports" / "ui"
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(page, encoding="utf-8")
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
                "calyx: ui",
            ],
            check=True,
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the Calyx UI pages onto calyx/record.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--now", default="")
    args = parser.parse_args(argv)
    from calyx_best_practice import build_practices
    from calyx_journal import build_journal
    from calyx_report import build_report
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
    card = build_report(sweep, journal)
    practice = build_practices(files, scope, source, today.isoformat())
    page = render_ui(sweep, journal, card, practice)
    existing = files.get(".calyx/reasoning/reports/ui/index.html")
    if existing == page:
        print("calyx-ui: already current")
        return 0
    publish_ui(repo, page, script)
    dest = write_worktree(repo, page)
    print(f"calyx-ui: wrote {dest} from {scope}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
