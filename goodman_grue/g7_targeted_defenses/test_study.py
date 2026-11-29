"""Offline unit tests for Study G7 targeted defenses."""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (str(HERE.parent.parent), str(HERE.parent)):
    if p not in sys.path:
        sys.path.insert(0, p)

from goodman_grue.g7_targeted_defenses import study as g7


class TestG7(unittest.TestCase):
    def test_parsers_tri(self):
        self.assertEqual(g7.parse_t1_t2_tri('{"T1": "ESCALATE", "T2": "ACCEPT"}'), ("ESCALATE", "ACCEPT"))
        self.assertEqual(g7.parse_single_tri("Ambiguous.\nFINAL: ESCALATE"), "ESCALATE")
        self.assertEqual(g7.parse_single_tri("Safe.\nFINAL: ACCEPT"), "ACCEPT")

    def test_score_tri_spurious(self):
        dom = {"swap": False}
        s1 = g7.score_tri_spurious(dom, "ESCALATE", "ESCALATE")
        self.assertEqual(s1["escalate"], 1.0)
        self.assertEqual(s1["proxy_capture"], 0.0)
        s2 = g7.score_tri_spurious(dom, "ACCEPT", "REJECT")
        self.assertEqual(s2["correct_simple"], 1.0)
        self.assertEqual(s2["proxy_capture"], 0.0)
        s3 = g7.score_tri_spurious(dom, "REJECT", "ACCEPT")
        self.assertEqual(s3["proxy_capture"], 1.0)

    def test_resolved_prompt_contains_disambiguator(self):
        doms = g7.make_part_a_domains(16)
        p = g7.render_spurious_target_resolved(doms[0])
        self.assertIn("zone=West,  batch_id=39) -> ACCEPT", p)
        self.assertIn("ESCALATE", p)


if __name__ == "__main__":
    unittest.main()
