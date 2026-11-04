"""ADR status resolution and the catch-up sweep."""

import json
import os
import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from calyx_best_practice import build_practices, render_practices
from calyx_ui import render_ui
from calyx_dashboard import build_dashboard, missing_digests, render_dashboard
from calyx_journal import build_journal, render_journal
from calyx_report import build_report, render_report
from calyx_resolve import current_policy, resolve_adrs
from calyx_record_sweep import build_sweep, bundle_root, resolve_project_root, skipped_fridays


_TOOLING = Path(__file__).resolve().parents[1]
_SWEEP = _TOOLING / "calyx-record-sweep.sh"
_UI = _TOOLING / "calyx-ui.sh"
_GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "Calyx Test",
    "GIT_AUTHOR_EMAIL": "calyx-test@example.com",
    "GIT_COMMITTER_NAME": "Calyx Test",
    "GIT_COMMITTER_EMAIL": "calyx-test@example.com",
    "PYTHONPATH": str(_TOOLING),
}


def run(cmd, cwd):
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True, env=_GIT_ENV)


HOST = {
    ".calyx/decisions/ADR-0001-vendor.md": """# ADR-0001
- **Status:** superseded
- **Date:** 2026-05-07
- **Superseded by:** ADR-0003
## Decision
Adopt a vendor-neutral platform.
""",
    ".calyx/decisions/ADR-0003-gcp.md": """# ADR-0003
- **Status:** superseded
- **Date:** 2026-05-20
- **Supersedes:** ADR-0001
- **Superseded by:** ADR-0030
## Decision
Adopt Google Cloud.
""",
    ".calyx/decisions/ADR-0030-azure.md": """# ADR-0030
- **Status:** proposed
- **Date:** 2026-10-14
- **Supersedes:** ADR-0003
## Decision
Adopt Azure.
""",
    ".calyx/decisions/ADR-0002-auth.md": """# ADR-0002
- **Status:** accepted
- **Date:** 2026-05-08
## Decision
Use a BFF.
""",
}


class ResolveTests(unittest.TestCase):
    def test_proposed_superseder_is_not_current_policy(self):
        records = resolve_adrs(HOST.items(), date(2026, 10, 23))
        self.assertEqual(current_policy(records), [])
        by_number = {item.number: item for item in records}
        self.assertEqual(by_number["ADR-0001"].role, "historical")
        self.assertEqual(by_number["ADR-0003"].role, "historical")
        self.assertEqual(by_number["ADR-0030"].role, "proposed")
        self.assertEqual(by_number["ADR-0002"].role, "illegal")
        self.assertFalse(by_number["ADR-0002"].status_legal)
        self.assertEqual(by_number["ADR-0030"].open_action_age_days, 9)

    def test_skipped_fridays_are_the_holes_before_the_run(self):
        self.assertEqual(
            skipped_fridays(date(2026, 9, 18), date(2026, 10, 9)),
            ["2026-09-25", "2026-10-02"],
        )
        self.assertEqual(skipped_fridays(None, date(2026, 10, 9)), [])

    def test_feature_log_pointer_does_not_count_as_a_written_pass(self):
        files = dict(HOST)
        files[".calyx/reasoning/2026-08-04-hub-shell.md"] = "# Hub shell\n\n## 10th Man / pre-mortem pointer\n\npending\n"
        files[".calyx/reasoning/2026-09-18-calyx-eow-governance-weekly.md"] = (
            "# Sweep\n\n10th Man triggered on 2026-08-07 and still has no log.\n"
        )
        files[".calyx/reasoning/2026-10-20-cache.md"] = "# Cache\n\n| Option | Verdict |\n| --- | --- |\n| Redis | Chosen |\n"
        payload = build_sweep(files, "checkout", "demo", date(2026, 10, 9))
        self.assertEqual(payload["current_policy"], [])
        self.assertIn(".calyx/reasoning/2026-08-04-hub-shell.md", payload["logs_missing_options_table"])
        self.assertNotIn(".calyx/reasoning/2026-10-20-cache.md", payload["logs_missing_options_table"])
        self.assertEqual(payload["tenth_man"]["state"], "triggered_unwritten")
        self.assertEqual(payload["skipped_dates"], ["2026-09-25", "2026-10-02"])
        self.assertTrue(payload["combined"])


class JournalTests(unittest.TestCase):
    def test_missing_options_table_stays_unfinished_and_secrets_stay_off(self):
        files = {
            ".calyx/reasoning/2026-08-04-hub-shell.md": "# Hub IA shell\n\n**Lane:** HRX_UI / thread 11\n\n## Shipped\n\nNav, benchmark, ask.\n",
            ".calyx/reasoning/2026-10-20-cache.md": """# Reasoning log: Shared cache
- **Tags:** thread-11

## Options considered

| Option | Verdict |
| --- | --- |
| Redis | Chosen |
| Memcached | Rejected |

## Outcome

Use the cache ops already runs.
Hosted at https://example.internal/app with api_key sk-test.

## 10th Man / pre-mortem pointer

Failover is still a pointer.

## Artifacts

- ADR: ADR-0003
""",
        }
        payload = build_journal(files, "calyx/record", "calyx/record")
        self.assertEqual(payload["finished_count"], 1)
        self.assertEqual(payload["unfinished_count"], 1)
        page = render_journal(payload)
        self.assertIn("Unfinished", page)
        self.assertNotIn("Nav, benchmark", page)
        self.assertIn("Rejected: Memcached", page)
        self.assertIn("Chosen: Redis", page)
        self.assertIn("Use the cache ops already runs.", page)
        self.assertNotIn("https://", page)
        self.assertNotIn("api_key", page)
        self.assertIn("Thread 11", page)
        self.assertIn("ADR: ADR-0003", page)
        self.assertIn("not a written pass", page)


class ReportTests(unittest.TestCase):
    def test_card_is_one_row_per_artifact_and_names_no_person(self):
        files = {
            ".calyx/decisions/ADR-0002-auth.md": """# ADR-0002
- **Status:** accepted
- **Date:** 2026-05-08
## Decision
Use a BFF.
""",
            ".calyx/decisions/ADR-0021-rls.md": """# ADR-0021
- **Status:** proposed
- **Date:** 2026-08-18
## Decision
Add row security.
""",
            ".calyx/reasoning/2026-08-04-hub-shell.md": "# Hub shell\n\n**Lane:** thread 11\n\nShipped nav.\n",
            ".calyx/reasoning/2026-09-18-calyx-eow-governance-weekly.md": "10th Man triggered\n",
        }
        today = date(2026, 10, 9)
        sweep = build_sweep(files, "calyx/record", "calyx/record", today)
        journal = build_journal(files, "calyx/record", "calyx/record")
        card = build_report(sweep, journal)
        page = render_report(card)
        self.assertEqual(card["counts"]["illegal_status"], 1)
        self.assertEqual(card["counts"]["unfinished_logs"], 1)
        self.assertEqual(card["counts"]["current"], 0)
        proposed = next(row for row in card["adrs"] if row["number"] == "ADR-0021")
        self.assertEqual(proposed["open_action_age_days"], 52)
        self.assertEqual(card["tenth_man"]["state"], "triggered_unwritten")
        self.assertEqual(card["sweep"]["skipped_dates"], ["2026-09-25", "2026-10-02"])
        self.assertIn("does not score people", page)
        self.assertNotIn("owner", page.lower())
        self.assertNotIn("Use a BFF", page)


class DashboardTests(unittest.TestCase):
    def test_groups_by_thread_and_leaves_decision_prose_off(self):
        files = {
            ".calyx/decisions/ADR-0002-auth.md": """# ADR-0002
- **Status:** accepted
- **Date:** 2026-05-08
## Decision
Use a BFF.
""",
            ".calyx/decisions/ADR-0003-gcp.md": """# ADR-0003
- **Status:** superseded
- **Date:** 2026-05-20
- **Supersedes:** ADR-0001
- **Superseded by:** ADR-0030
## Decision
Adopt Google Cloud.
""",
            ".calyx/decisions/ADR-0010-cache.md": """# ADR-0010
- **Status:** ratified
- **Date:** 2026-06-01
## Decision
Ship the widget.
""",
            ".calyx/decisions/ADR-0021-rls.md": """# ADR-0021
- **Status:** proposed
- **Date:** 2026-08-18
## Decision
Add row security.
""",
            ".calyx/reasoning/2026-08-04-hub-shell.md": "# Hub shell\n\n**Lane:** HRX_UI / thread 11\n\n## Shipped\n\nNav, benchmark, ask.\n",
            ".calyx/reasoning/2026-10-20-cache.md": """# Shared cache
**Lane:** HRX_UI / thread 11

## Options considered

| Option | Verdict |
| --- | --- |
| Redis | Chosen |

## Artifacts

- ADR: ADR-0003
""",
            ".calyx/reasoning/2026-09-18-calyx-eow-governance-weekly.md": "10th Man triggered\n",
            ".calyx/reasoning/reports/monthly/2026-05-monthly-digest.md": "GCP is the target.\n",
        }
        today = date(2026, 10, 9)
        sweep = build_sweep(files, "calyx/record", "calyx/record", today)
        journal = build_journal(files, "calyx/record", "calyx/record")
        board = build_dashboard(sweep, journal, files)
        page = render_dashboard(board)
        self.assertEqual(board["groups_by"], "thread")
        self.assertEqual([group["thread"] for group in board["threads"]], ["11"])
        hub = board["threads"][0]["logs"][1]
        self.assertEqual(hub["options_table"], "missing")
        self.assertEqual(hub["lane"], "HRX_UI")
        self.assertEqual(board["threads"][0]["adrs"][0]["number"], "ADR-0003")
        self.assertEqual(board["current_policy"], ["ADR-0010"])
        ratified = next(row for row in board["uncited_adrs"] if row["number"] == "ADR-0010")
        self.assertEqual(ratified["ratified_date"], "2026-06-01")
        proposed = next(row for row in board["uncited_adrs"] if row["number"] == "ADR-0021")
        self.assertEqual(proposed["open_action_age_days"], 52)
        self.assertIsNone(proposed["ratified_date"])
        self.assertEqual(board["monthly_digests"]["missing"], ["2026-06", "2026-07", "2026-08", "2026-09"])
        self.assertEqual(missing_digests({}, today), {"rhythm": False, "present": [], "missing": []})
        self.assertIn("## Thread 11", page)
        self.assertIn("does not score people", page)
        self.assertIn("No pattern is recommended.", page)
        self.assertNotIn("Nav, benchmark", page)
        self.assertNotIn("Use a BFF", page)
        self.assertNotIn("GCP", page)
        self.assertNotIn("Ship the widget", page)


class PracticeTests(unittest.TestCase):
    def test_gate_stays_closed_without_a_human_share_mark(self):
        files = {
            ".calyx/decisions/ADR-0002-auth.md": """# ADR-0002
- **Status:** accepted
## Decision
Use a BFF.
""",
            ".calyx/reasoning/2026-08-04-hub-shell.md": "# Hub shell\n\nBest practice: ship the nav.\n",
            ".calyx/reasoning/practices/cache.md": """# Cache playbook
- **Share:** project

Use Redis everywhere. https://example.internal/app
""",
            ".calyx/reasoning/reports/monthly/2026-05-monthly-digest.md": "GCP is the target.\n",
        }
        page = render_practices(build_practices(files, "calyx/record", "calyx/record", "2026-10-09"))
        payload = build_practices(files, "calyx/record", "calyx/record", "2026-10-09")
        self.assertEqual(payload["gate"], "closed")
        self.assertEqual(payload["patterns"], [])
        self.assertIn("The gate is closed.", page)
        self.assertIn("No pattern is recommended.", page)
        self.assertNotIn("Use a BFF", page)
        self.assertNotIn("ship the nav", page)
        self.assertNotIn("Redis", page)
        self.assertNotIn("GCP", page)
        self.assertNotIn("https://", page)

    def test_share_org_lists_the_path_and_leaves_the_body_off(self):
        files = {
            ".calyx/reasoning/practices/cache.md": """# Cache playbook
- **Share:** org

Hosted at https://example.internal/app with api_key sk-test.
Use a BFF.
""",
            ".calyx/reasoning/practices/notes/nested.md": """# Nested
- **Share:** org
""",
        }
        payload = build_practices(files, "calyx/record", "calyx/record", "2026-10-09")
        page = render_practices(payload)
        self.assertEqual(payload["gate"], "open")
        self.assertEqual(payload["patterns"], [{"path": ".calyx/reasoning/practices/cache.md", "title": "Cache playbook"}])
        self.assertIn("`.calyx/reasoning/practices/cache.md`", page)
        self.assertNotIn("api_key", page)
        self.assertNotIn("https://", page)
        self.assertNotIn("Use a BFF", page)
        self.assertNotIn("nested.md", page)


class UiTests(unittest.TestCase):
    def test_pages_keep_decision_prose_and_unfinished_bodies_off(self):
        files = {
            ".calyx/decisions/ADR-0002-auth.md": """# ADR-0002
- **Status:** accepted
## Decision
Use a BFF.
""",
            ".calyx/reasoning/2026-08-04-hub-shell.md": "# Hub shell\n\n## Shipped\n\nNav, benchmark, ask.\n",
            ".calyx/reasoning/2026-10-20-cache.md": """# Shared cache

## Options considered

| Option | Verdict |
| --- | --- |
| Redis | Chosen |
| Memcached | Rejected |
""",
            ".calyx/reasoning/reports/monthly/2026-05-monthly-digest.md": "GCP is the target.\n",
        }
        today = date(2026, 10, 9)
        sweep = build_sweep(files, "calyx/record", "calyx/record", today)
        journal = build_journal(files, "calyx/record", "calyx/record")
        card = build_report(sweep, journal)
        practice = build_practices(files, "calyx/record", "calyx/record", today.isoformat())
        page = render_ui(sweep, journal, card, practice)
        self.assertIn("The gate is closed. No pattern is recommended.", page)
        self.assertIn("Chosen", page)
        self.assertIn("2026-08-04-hub-shell.md", page)
        self.assertNotIn("Nav, benchmark", page)
        self.assertNotIn("Use a BFF", page)
        self.assertNotIn("GCP is the target", page)
        self.assertNotIn("score people", page.lower().replace("does not score people", ""))

    def test_open_gate_lists_title_and_path_only(self):
        practice = {
            "record_scope": "calyx/record",
            "source": "calyx/record",
            "gate": "open",
            "patterns": [
                {"title": "Cache playbook", "path": ".calyx/reasoning/practices/cache.md"},
            ],
        }
        sweep = {
            "record_scope": "calyx/record",
            "source": "calyx/record",
            "sweep_date": "2026-10-09",
            "current_policy": [],
            "adrs": [],
            "no_prior_sweep": True,
            "skipped_dates": [],
            "combined": False,
            "tenth_man": {"state": "not_triggered"},
        }
        journal = {"record_scope": "calyx/record", "source": "calyx/record", "finished_count": 0, "unfinished_count": 0, "entries": []}
        card = {"counts": {"finished_logs": 0, "unfinished_logs": 0, "current": 0, "proposed": 0, "illegal_status": 0}}
        page = render_ui(sweep, journal, card, practice)
        self.assertIn("Cache playbook", page)
        self.assertIn(".calyx/reasoning/practices/cache.md", page)
        self.assertNotIn("The gate is closed.", page)
        self.assertNotIn("Use a BFF", page)

    def test_a_subdirectory_is_not_the_project_root(self):
        self.assertEqual(resolve_project_root(_TOOLING), bundle_root())
        self.assertEqual(bundle_root(), _TOOLING.parent)

    def test_the_bundle_checkout_does_not_open_a_record(self):
        proc = subprocess.run(
            ["bash", str(_UI), "--project-root", str(_TOOLING)],
            cwd=_TOOLING,
            capture_output=True,
            text=True,
            env=_GIT_ENV,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("Calyx bundle", proc.stderr)
        self.assertFalse((_TOOLING / ".calyx").exists())


class SweepGitTests(unittest.TestCase):
    def test_sweep_lands_on_the_record_and_is_idempotent(self):
        tmp = Path(
            subprocess.run(
                ["mktemp", "-d", str(_TOOLING.parent / "calyx-sweep-test.XXXXXX")],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
        )
        self.addCleanup(subprocess.run, ["rm", "-rf", str(tmp)], check=True)
        run(["git", "init", "-q", "-b", "main"], tmp)
        for rel, text in HOST.items():
            path = tmp / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        (tmp / ".calyx/reasoning/inbox").mkdir(parents=True)
        (tmp / ".calyx/reasoning/inbox/auto-stub.md").write_text("noise\n", encoding="utf-8")
        (tmp / ".calyx/reasoning/2026-09-18-calyx-eow-governance-weekly.md").write_text(
            "10th Man triggered\n", encoding="utf-8"
        )
        run(["git", "add", "-A"], tmp)
        run(["git", "commit", "-q", "-m", "memory"], tmp)
        run(["bash", str(_SWEEP), "--project-root", str(tmp), "--now", "2026-10-09"], tmp)
        listed = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", "calyx/record"],
            cwd=tmp,
            check=True,
            capture_output=True,
            text=True,
            env=_GIT_ENV,
        ).stdout
        self.assertIn(".calyx/decisions/ADR-0030-azure.md", listed)
        self.assertIn(".calyx/reasoning/reports/sweep/2026-10-09/sweep.json", listed)
        self.assertIn(".calyx/reasoning/reports/journal/latest.md", listed)
        self.assertIn(".calyx/reasoning/reports/report-card/latest.md", listed)
        self.assertIn(".calyx/reasoning/reports/dashboard/latest.md", listed)
        self.assertIn(".calyx/reasoning/reports/best-practice/latest.md", listed)
        self.assertIn(".calyx/reasoning/reports/ui/index.html", listed)
        self.assertNotIn("inbox/auto-stub.md", listed)
        payload = json.loads(
            subprocess.run(
                ["git", "show", "calyx/record:.calyx/reasoning/reports/sweep/2026-10-09/sweep.json"],
                cwd=tmp,
                check=True,
                capture_output=True,
                text=True,
                env=_GIT_ENV,
            ).stdout
        )
        self.assertEqual(payload["record_scope"], "calyx/record")
        self.assertEqual(payload["current_policy"], [])
        self.assertEqual(payload["skipped_dates"], ["2026-09-25", "2026-10-02"])
        self.assertTrue(payload["combined"])
        self.assertEqual(payload["tenth_man"]["state"], "triggered_unwritten")
        practice = json.loads(
            subprocess.run(
                ["git", "show", "calyx/record:.calyx/reasoning/reports/best-practice/latest.json"],
                cwd=tmp,
                check=True,
                capture_output=True,
                text=True,
                env=_GIT_ENV,
            ).stdout
        )
        self.assertEqual(practice["gate"], "closed")
        self.assertEqual(practice["patterns"], [])
        ui = subprocess.run(
            ["git", "show", "calyx/record:.calyx/reasoning/reports/ui/index.html"],
            cwd=tmp,
            check=True,
            capture_output=True,
            text=True,
            env=_GIT_ENV,
        ).stdout
        self.assertIn("The gate is closed. No pattern is recommended.", ui)
        self.assertNotIn("Use a BFF", ui)
        self.assertNotIn("Adopt Azure", ui)
        tip = subprocess.run(
            ["git", "rev-parse", "calyx/record"],
            cwd=tmp,
            check=True,
            capture_output=True,
            text=True,
            env=_GIT_ENV,
        ).stdout
        run(["bash", str(_SWEEP), "--project-root", str(tmp), "--now", "2026-10-09"], tmp)
        again = subprocess.run(
            ["git", "rev-parse", "calyx/record"],
            cwd=tmp,
            check=True,
            capture_output=True,
            text=True,
            env=_GIT_ENV,
        ).stdout
        self.assertEqual(again, tip)

    def test_ui_from_a_subdirectory_writes_at_the_git_root(self):
        tmp = Path(
            subprocess.run(
                ["mktemp", "-d", str(_TOOLING.parent / "calyx-ui-root-test.XXXXXX")],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
        )
        self.addCleanup(subprocess.run, ["rm", "-rf", str(tmp)], check=True)
        run(["git", "init", "-q", "-b", "main"], tmp)
        path = tmp / ".calyx/reasoning/2026-10-20-note.md"
        path.parent.mkdir(parents=True)
        path.write_text("# Note\n", encoding="utf-8")
        run(["git", "add", "-A"], tmp)
        run(["git", "commit", "-q", "-m", "memory"], tmp)
        sub = tmp / "tooling"
        sub.mkdir()
        run(["bash", str(_UI), "--project-root", str(sub), "--now", "2026-10-30"], sub)
        self.assertTrue((tmp / ".calyx/reasoning/reports/ui/index.html").is_file())
        self.assertFalse((sub / ".calyx").exists())
