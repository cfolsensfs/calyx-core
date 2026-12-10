"""The offline demo opens a UI page with a populated Learned section."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "tooling" / "calyx-demo.sh"


class DemoSmokeTests(unittest.TestCase):
    def test_demo_writes_learned_section_and_one_report_commit(self):
        dest = tempfile.mkdtemp(prefix="calyx-demo-")
        self.addCleanup(subprocess.run, ["rm", "-rf", dest], check=True)
        env = os.environ.copy()
        env["CALYX_DEMO_DIR"] = dest
        env["CALYX_DEMO_NOW"] = "2026-07-03"
        subprocess.check_call(["bash", str(DEMO), "--no-open"], cwd=ROOT, env=env)
        page = (Path(dest) / ".calyx/reasoning/reports/ui/index.html").read_text(encoding="utf-8")
        self.assertIn("Learned", page)
        self.assertIn("Redis", page)
        self.assertIn("<strong>Chosen</strong>", page)
        feedback = (Path(dest) / ".calyx/reasoning/reports/feedback/latest-feedback.json").read_text(encoding="utf-8")
        self.assertIn("architecture_binding", feedback)
        log = subprocess.check_output(
            ["git", "-C", dest, "log", "--format=%s", "calyx/record"],
            text=True,
            env=env,
        )
        self.assertEqual(log.splitlines().count("calyx: reports"), 1)


if __name__ == "__main__":
    unittest.main()
