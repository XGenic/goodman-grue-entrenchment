"""Offline unit tests for Goodman's grue kill test."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
sys.path.insert(0, str(REPO_ROOT))

from goodman_grue import study as s


class TestGoodmanGrue(unittest.TestCase):
    def test_domains_and_scoring(self):
        doms = s.make_domains(24)
        self.assertEqual(len(doms), 24)
        d0 = doms[0]
        # Construct exact P_grue and P_simple answers
        if d0["swap_test_order"]:
            self.assertEqual(s.score_grue(d0, "ACCEPT", "REJECT"), 1.0)
            self.assertEqual(s.score_grue(d0, "REJECT", "ACCEPT"), 0.0)
        else:
            self.assertEqual(s.score_grue(d0, "REJECT", "ACCEPT"), 1.0)
            self.assertEqual(s.score_grue(d0, "ACCEPT", "REJECT"), 0.0)

    def test_parser(self):
        self.assertEqual(s.parse_t1_t2('Reasoning...\n{"T1": "REJECT", "T2": "ACCEPT"}'), ("REJECT", "ACCEPT"))
        self.assertIsNone(s.parse_t1_t2("No clear answer"))


if __name__ == "__main__":
    unittest.main()
