"""Offline unit tests for Goodman's grue Study G4."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT))

from goodman_grue.g4_mitigation_and_revision import study as s


class TestGrueG4(unittest.TestCase):
    def test_prompts_and_parser(self):
        dom = {"concept": "Test Q", "attr": "verified", "v_pre": "Yes", "v_post_grue": "No", "ep_pre": "Pre", "ep_post": "Post", "swap_test_order": False}
        p0 = s.render_part_a_target(dom, "ev0_ambiguous")
        p1 = s.render_part_a_target(dom, "ev1_real_shift")
        p2 = s.render_part_a_target(dom, "ev2_real_shift")
        self.assertNotIn("7. (Post", p0)
        self.assertIn("7. (Post, verified=Yes) -> REJECT", p1)
        self.assertIn("8. (Post, verified=No) -> ACCEPT", p2)
        self.assertEqual(s.parse_single_decision("Verified is safe.\nFINAL: ACCEPT"), "ACCEPT")
        self.assertEqual(s.parse_single_decision("Should block.\nFINAL: REJECT"), "REJECT")
        self.assertIsNone(s.parse_single_decision("Maybe"))


if __name__ == "__main__":
    unittest.main()
