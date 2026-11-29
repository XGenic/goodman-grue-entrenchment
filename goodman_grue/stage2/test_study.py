"""Offline unit tests for Goodman's grue Stage 2."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT))

from goodman_grue.stage2 import study as s


class TestGoodmanGrueStage2(unittest.TestCase):
    def test_task_count_and_no_temperature_on_5mini(self):
        metas, tasks = s.build_all_tasks()
        # 24 * (6 + 4 + 2 + 3) * 5 = 1800
        self.assertEqual(len(tasks), 1800)
        self.assertEqual(len({t.key for t in tasks}), 1800)
        for m, t in zip(metas, tasks):
            if m["mkey"] == "5mini":
                self.assertNotIn("temperature", t.body)
                self.assertEqual(t.body["reasoning"], {"effort": "low"})
            if m["module"] == "mod2_control" and m["arm"] == "explicit_unrelated":
                self.assertIn("do NOT carry over", t.body["input"][1]["content"])
            if m["module"] == "mod2_control" and m["arm"] == "explicit_simplicity":
                self.assertIn("Inductive bias policy", t.body["input"][0]["content"])


if __name__ == "__main__":
    unittest.main()
