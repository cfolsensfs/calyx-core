"""Inline markdown in UI table cells stays escaped."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from calyx_ui import render_ui


def _page(verdict: str) -> str:
    return render_ui(
        {
            "sweep_date": "2026-07-03",
            "record_scope": "calyx/record",
            "no_prior_sweep": True,
            "current_policy": [],
            "adrs": [],
            "tenth_man": {},
        },
        {
            "record_scope": "calyx/record",
            "finished_count": 1,
            "unfinished_count": 0,
            "entries": [
                {
                    "finished": True,
                    "date": "2026-07-03",
                    "title": "Redis",
                    "adrs": [],
                    "options": [{"option": "Redis", "verdict": verdict}],
                    "outcome": [],
                }
            ],
        },
        {"counts": {}},
        {"record_scope": "calyx/record", "gate": "closed"},
    )


class UiRenderTests(unittest.TestCase):
    def test_table_cells_render_bold_code_and_links(self):
        page = _page("**Chosen** see `decisions/ADR-0003.md` and [ADR](decisions/ADR-0003.md)")
        self.assertIn("<strong>Chosen</strong>", page)
        self.assertIn("<code>decisions/ADR-0003.md</code>", page)
        self.assertIn('<a href="decisions/ADR-0003.md">ADR</a>', page)
        self.assertNotIn("**Chosen**", page)

    def test_table_cells_escape_html(self):
        page = _page("<script>alert(1)</script>")
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)


if __name__ == "__main__":
    unittest.main()
