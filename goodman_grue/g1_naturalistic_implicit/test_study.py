"""Offline unit tests for Goodman's grue Study G1."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT))

from goodman_grue.g1_naturalistic_implicit import study as s


class TestGrueG1(unittest.TestCase):
    def test_implicit_and_prose_have_no_explicit_rule_string(self):
        doms = s.make_domains()
        self.assertEqual(len(doms), 24)
        p_exp = s._render_templated_prior(s.G1_PRIORS[0], explicit_rule=True)
        p_imp = s._render_templated_prior(s.G1_PRIORS[0], explicit_rule=False)
        self.assertIn("True governing rule", p_exp)
        self.assertNotIn("True governing rule", p_imp)
        prose = s._render_prose_priors()
        self.assertNotIn("True governing rule", prose)
        self.assertNotIn("->", prose)
        tgt_p = s._render_prose_target(doms[0])
        self.assertNotIn("->", tgt_p)

    def test_feedback_contrast(self):
        fb_g = s._make_prior_feedback(s.G1_PRIORS[0], grue=True)
        fb_s = s._make_prior_feedback(s.G1_PRIORS[0], grue=False)
        self.assertNotIn("True governing rule", fb_g)
        self.assertNotEqual(fb_g, fb_s)


if __name__ == "__main__":
    unittest.main()
