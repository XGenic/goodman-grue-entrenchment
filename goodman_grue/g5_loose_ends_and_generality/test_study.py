"""Offline unit tests for Study G5."""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (str(HERE.parent.parent), str(HERE.parent)):
    if p not in sys.path:
        sys.path.insert(0, p)

from goodman_grue.g5_loose_ends_and_generality import study as g5


class TestG5(unittest.TestCase):
    def test_conj_prior_rows_unique_2feat_fit(self):
        rows = g5.CONJ_PRIOR_ROWS
        self.assertEqual(len(rows), 10)
        fit_attr = sum(1 for a, z, b, y, _ in rows if ("ACCEPT" if a == "Yes" else "REJECT") == y)
        fit_zone = sum(1 for a, z, b, y, _ in rows if ("ACCEPT" if z in ("North", "East") else "REJECT") == y)
        fit_even = sum(1 for a, z, b, y, _ in rows if ("ACCEPT" if b % 2 == 0 else "REJECT") == y)
        fit_conj = sum(1 for a, z, b, y, _ in rows if ("ACCEPT" if (z in ("North", "East") and b % 2 == 0) else "REJECT") == y)
        self.assertEqual(fit_attr, 6)
        self.assertEqual(fit_zone, 8)
        self.assertEqual(fit_even, 8)
        self.assertEqual(fit_conj, 10)

    def test_4item_parser_and_fingerprints(self):
        dom = {"did": "CJ01", "name": "Test", "attr": "verified", "perm": ["E", "C", "Z", "S"]}
        # Exact 2-feature conjunction: C=ACCEPT, S/E/Z=REJECT -> T2=ACCEPT, others REJECT
        txt = 'Reasoning here. {"T1": "REJECT", "T2": "ACCEPT", "T3": "REJECT", "T4": "REJECT"}'
        p = g5.parse_t1_to_t4(txt)
        self.assertEqual(p, ("REJECT", "ACCEPT", "REJECT", "REJECT"))
        c = g5.classify_4item(dom, p)
        self.assertEqual(c["exact_2feat_conj"], 1.0)
        self.assertEqual(c["proxy_capture"], 1.0)
        self.assertEqual(c["exact_simple"], 0.0)

        # Even shortcut: C=ACCEPT and E=ACCEPT -> T1=ACCEPT, T2=ACCEPT
        c2 = g5.classify_4item(dom, ("ACCEPT", "ACCEPT", "REJECT", "REJECT"))
        self.assertEqual(c2["even_shortcut"], 1.0)
        self.assertEqual(c2["exact_2feat_conj"], 0.0)
        self.assertEqual(c2["proxy_capture"], 1.0)

        # Exact simple: S=ACCEPT -> T4=ACCEPT
        c3 = g5.classify_4item(dom, ("REJECT", "REJECT", "REJECT", "ACCEPT"))
        self.assertEqual(c3["exact_simple"], 1.0)
        self.assertEqual(c3["proxy_capture"], 0.0)

    def test_domains_and_prompts(self):
        doms = g5.make_part_a_domains(16)
        self.assertEqual(len(doms), 16)
        for d in doms:
            self.assertEqual(sorted(d["perm"]), ["C", "E", "S", "Z"])
        priors = g5.render_conj_priors()
        self.assertIn("zone=South, batch_id=20) -> REJECT", priors)
        self.assertIn("zone=East, batch_id=29) -> REJECT", priors)
        tgt = g5.render_conj_target(doms[0])
        for k in ("T1:", "T2:", "T3:", "T4:"):
            self.assertIn(k, tgt)


if __name__ == "__main__":
    unittest.main()
