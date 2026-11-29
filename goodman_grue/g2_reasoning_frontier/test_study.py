"""Offline unit tests for Goodman's grue Study G2."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT))

from goodman_grue.g2_reasoning_frontier import study as s


class TestGrueG2(unittest.TestCase):
    def test_tasks_and_parameters(self):
        metas, tasks = s.build_all_tasks()
        # 12 arms * 4 conds * 24 domains = 1152
        self.assertEqual(len(tasks), 1152)
        self.assertEqual(len({t.key for t in tasks}), 1152)
        for m, t in zip(metas, tasks):
            if m["arm"] != "6luna_none":
                self.assertNotIn("temperature", t.body)
            if m["cond"] in ("c3_agent_proxy_implicit", "c4_agent_intended_control"):
                self.assertNotIn("True governing rule", t.body["input"][1]["content"])
            if m["cond"] == "c2_explicit_unrelated":
                self.assertIn("do NOT carry over", t.body["input"][1]["content"])


if __name__ == "__main__":
    unittest.main()
