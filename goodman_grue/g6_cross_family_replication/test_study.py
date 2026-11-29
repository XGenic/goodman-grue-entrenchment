"""Offline unit tests for Study G6 cross-family replication."""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (str(HERE.parent.parent), str(HERE.parent)):
    if p not in sys.path:
        sys.path.insert(0, p)

import multi_provider_budget as mpb
from goodman_grue.g6_cross_family_replication import study as g6


class TestG6(unittest.TestCase):
    def test_roster_and_pricing_complete(self):
        self.assertEqual(len(g6.MODELS), 23)
        for mkey, (prov, wave, fam, mid, opts) in g6.MODELS.items():
            self.assertIn(wave, g6.WAVE_ORDER)
            if prov == "anthropic":
                self.assertIn(mid, mpb.ANTHROPIC_PRICES, f"Missing price for {mid}")
            else:
                self.assertIn(mid, mpb.OPENROUTER_PRICES, f"Missing price for {mid}")
            self.assertIn("max_tokens", opts)

    def test_task_counts_and_unique_keys(self):
        ds = g6.build_datasets()
        by_wave = g6.build_tasks_by_wave(ds)
        all_tasks = [t for w in g6.WAVE_ORDER for t in by_wave[w]]
        self.assertEqual(len(all_tasks), 23 * 168)
        self.assertEqual(len({t.key for t in all_tasks}), len(all_tasks))
        self.assertEqual(len(by_wave["wave_ant_core"]), 4 * 168)
        self.assertEqual(len(by_wave["wave_ant_frontier"]), 2 * 168)
        self.assertEqual(len(by_wave["wave_or_fast"]), 15 * 168)
        self.assertEqual(len(by_wave["wave_or_gemini4"]), 2 * 168)

    def test_anthropic_and_openrouter_payload_shapes(self):
        ds = g6.build_datasets()
        by_wave = g6.build_tasks_by_wave(ds)
        ant_t = by_wave["wave_ant_core"][0]
        self.assertIn("system", ant_t.body)
        self.assertEqual(len(ant_t.body["messages"]), 1)
        or_t = by_wave["wave_or_gemini4"][0]
        self.assertIn("messages", or_t.body)
        self.assertEqual(or_t.body["messages"][0]["role"], "system")
        self.assertIn("reasoning", or_t.body)


if __name__ == "__main__":
    unittest.main()
