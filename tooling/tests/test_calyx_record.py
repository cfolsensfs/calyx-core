"""calyx/record unions filenames and refuses to silent-overwrite an ADR."""

import os
import subprocess
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "calyx-record.sh"
_TMP_BASE = Path(__file__).resolve().parents[2]


_GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "Calyx Test",
    "GIT_AUTHOR_EMAIL": "calyx-test@example.com",
    "GIT_COMMITTER_NAME": "Calyx Test",
    "GIT_COMMITTER_EMAIL": "calyx-test@example.com",
}


def run(cmd, cwd):
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True, env=_GIT_ENV)


def git(cwd, *args):
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
        env=_GIT_ENV,
    ).stdout.strip()


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(
            subprocess.run(
                ["mktemp", "-d", str(_TMP_BASE / "calyx-record-test-XXXX")],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
        )
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.tmp)], check=True)
        run(["git", "init", "-q", "-b", "main"], self.tmp)
        write(self.tmp / ".calyx/reasoning/2026-05-07-seed.md", "seed from main\n")
        write(self.tmp / ".calyx/decisions/ADR-0001-host.md", "status: proposed\n")
        write(self.tmp / ".calyx/taxonomy/local-tags.yaml", "tags: [thread-04]\n")
        write(self.tmp / ".calyx/reasoning/inbox/auto-stub.md", "inbox noise\n")
        write(self.tmp / "apps/web/app.ts", "product\n")
        run(["git", "add", "-A"], self.tmp)
        run(["git", "commit", "-q", "-m", "main memory"], self.tmp)

        run(["git", "switch", "-q", "-c", "other"], self.tmp)
        write(self.tmp / ".calyx/decisions/ADR-0001-host.md", "status: superseded\n")
        write(self.tmp / ".calyx/reasoning/2026-10-05-only-other.md", "only on other\n")
        run(["git", "add", "-A"], self.tmp)
        run(["git", "commit", "-q", "-m", "other memory"], self.tmp)
        run(["git", "switch", "-q", "main"], self.tmp)

    def record_file(self, path: str) -> str:
        return subprocess.run(
            ["git", "show", f"calyx/record:{path}"],
            cwd=self.tmp,
            check=True,
            capture_output=True,
            text=True,
            env=_GIT_ENV,
        ).stdout

    def test_union_adds_missing_log_and_notes_adr_conflict(self):
        run(
            ["bash", str(SCRIPT), "--repo", str(self.tmp), "union", "main", "other"],
            self.tmp,
        )
        self.assertEqual(self.record_file(".calyx/reasoning/2026-05-07-seed.md"), "seed from main\n")
        self.assertEqual(
            self.record_file(".calyx/reasoning/2026-10-05-only-other.md"),
            "only on other\n",
        )
        self.assertEqual(self.record_file(".calyx/decisions/ADR-0001-host.md"), "status: proposed\n")
        listed = git(self.tmp, "ls-tree", "-r", "--name-only", "calyx/record")
        self.assertNotIn(".calyx/reasoning/inbox/auto-stub.md", listed.splitlines())
        self.assertNotIn("apps/web/app.ts", listed.splitlines())
        notes = [line for line in listed.splitlines() if line.startswith(".calyx/reasoning/record-conflicts/")]
        self.assertEqual(len(notes), 1)
        note = self.record_file(notes[0])
        self.assertIn("unresolved", note)
        self.assertIn("status: proposed", note)
        self.assertIn("status: superseded", note)

        first = git(self.tmp, "rev-parse", "calyx/record")
        run(
            ["bash", str(SCRIPT), "--repo", str(self.tmp), "union", "main", "other"],
            self.tmp,
        )
        self.assertEqual(git(self.tmp, "rev-parse", "calyx/record"), first)

    def test_sync_commit_adds_log_and_does_not_replace_adr(self):
        run(["bash", str(SCRIPT), "--repo", str(self.tmp), "union", "main", "other"], self.tmp)
        write(self.tmp / ".calyx/reasoning/2026-10-06-from-main.md", "added later\n")
        write(self.tmp / ".calyx/decisions/ADR-0001-host.md", "status: ratified\n")
        run(["git", "add", ".calyx"], self.tmp)
        run(["git", "commit", "-q", "-m", "edit adr and add log"], self.tmp)
        run(["bash", str(SCRIPT), "--repo", str(self.tmp), "sync-commit", "HEAD"], self.tmp)
        self.assertEqual(
            self.record_file(".calyx/reasoning/2026-10-06-from-main.md"),
            "added later\n",
        )
        self.assertEqual(self.record_file(".calyx/decisions/ADR-0001-host.md"), "status: proposed\n")
        self.assertIn(
            "2026-10-05-only-other.md",
            git(self.tmp, "ls-tree", "-r", "--name-only", "calyx/record"),
        )
        listed = git(self.tmp, "ls-tree", "-r", "--name-only", "calyx/record")
        notes = [line for line in listed.splitlines() if "ADR-0001-host--" in line]
        self.assertEqual(len(notes), 2)

    def test_publish_reports_is_one_commit_and_skips_when_unchanged(self):
        publisher = SCRIPT.parent / "calyx-publish-reports.sh"
        run(["bash", str(SCRIPT), "--repo", str(self.tmp), "sync-worktree"], self.tmp)
        before = git(self.tmp, "rev-parse", "calyx/record")
        run(["bash", str(publisher), "--project-root", str(self.tmp), "--now", "2026-07-03"], self.tmp)
        after = git(self.tmp, "rev-parse", "calyx/record")
        self.assertNotEqual(before, after)
        subjects = git(self.tmp, "log", "--format=%s", f"{before}..{after}").splitlines()
        self.assertEqual(subjects, ["calyx: reports"])
        self.assertIn(
            ".calyx/reasoning/reports/ui/index.html",
            git(self.tmp, "ls-tree", "-r", "--name-only", "calyx/record"),
        )
        run(["bash", str(publisher), "--project-root", str(self.tmp), "--now", "2026-07-03"], self.tmp)
        self.assertEqual(git(self.tmp, "rev-parse", "calyx/record"), after)
