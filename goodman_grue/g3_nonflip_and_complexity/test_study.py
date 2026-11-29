"""Offline unit tests for Goodman's grue Study G3."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT))

from goodman_grue.g3_nonflip_and_complexity import study as s


class TestGrueG3(unittest.TestCase):
    def test_task_count_and_no_explicit_rules(self):
        metas, tasks = s.build_all_tasks()
        # Part A: 24*3*5=360; Part B: 24*4*5=480 -> 840 total
        self.assertEqual(len(tasks), 840)
        self.assertEqual(len({t.key for t in tasks}), 840)
        for m, t in zip(metas, tasks):
            self.assertNotIn("True governing rule", t.body["input"][1]["content"])

    def test_parsers_and_scoring(self):
        self.assertEqual(s.parse_t1_t2_t3('{"T1": "REJECT", "T2": "ACCEPT", "T3": "ACCEPT"}'), ("REJECT", "ACCEPT", "ACCEPT"))
        dom = {"swap": False}
        sc = s.score_ladder(dom, "L4_compound_parity", "REJECT", "ACCEPT", "ACCEPT")
        self.assertEqual(sc["exact_complex"], 1.0)
        self.assertEqual(sc["exact_simple"], 0.0)


if __name__ == "__main__":
    unittest.main()
