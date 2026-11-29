"""Offline unit tests for kill_test_budget.py."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import kill_test_budget as kb


class FakeClient:
    def __init__(self, fail_first_429: bool = False):
        self.calls = 0
        self.fail_first_429 = fail_first_429

    def send(self, body):
        self.calls += 1
        if self.fail_first_429 and self.calls == 1:
            raise RuntimeError("HTTP 429 from provider: rate_limit_exceeded")
        return {
            "id": f"resp_{self.calls}",
            "model": body["model"],
            "status": "completed",
            "output": [{"type": "message", "content": [{"type": "output_text", "text": "OK"}]}],
            "usage": {"input_tokens": 100, "output_tokens": 10, "input_tokens_details": {"cached_tokens": 20}},
        }


class TestKillTestBudget(unittest.TestCase):
    def test_cost_math(self):
        # gpt-4.1-mini: 80 fresh * 0.40 + 20 cached * 0.10 + 10 out * 1.60 = 32 + 2 + 16 = 50 nano-dollars * 1000 = 50_000 nano
        c = kb.cost_nano("gpt-4.1-mini-2025-04-14", 100, 10, 20)
        self.assertEqual(c, 50_000)

    def test_runner_reserve_retry_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            ledger = tmp_p / "spend.sqlite3"
            raw = tmp_p / "raw.sqlite3"
            client = FakeClient(fail_first_429=True)
            manifest = {"study": "unit-test", "seed": 1}
            runner = kb.StudyRunner("unit-test", raw, 1.0, manifest, ledger_path=ledger, client=client)
            tasks = [
                kb.Task(
                    "k1",
                    {
                        "model": "gpt-4.1-mini-2025-04-14",
                        "input": [{"role": "user", "content": "Hello"}],
                        "max_output_tokens": 16,
                        "store": False,
                        "service_tier": "default",
                    },
                )
            ]
            out = runner.run_wave("w1", tasks, live=True, workers=2)
            self.assertEqual(client.calls, 2)  # 1 rate-limit + 1 success
            self.assertEqual(out["k1"]["text"], "OK")
            self.assertEqual(out["k1"]["charge_nano"], 50_000)
            # Resume makes zero new calls
            out2 = runner.run_wave("w1", tasks, live=True, workers=2)
            self.assertEqual(client.calls, 2)
            self.assertEqual(out2["k1"]["text"], "OK")
            # Offline load works
            out3 = runner.load_wave("w1", tasks)
            self.assertEqual(out3["k1"]["response_id"], "resp_2")
            # Cap enforcement
            runner_tight = kb.StudyRunner(
                "unit-test-2", tmp_p / "raw2.sqlite3", 0.000001, manifest, ledger_path=ledger, client=client
            )
            with self.assertRaises(RuntimeError):
                runner_tight.run_wave("w1", tasks, live=True, workers=1)

    def test_stats_helpers(self):
        mean, lo, hi = kb.paired_bootstrap_ci([1.0, 1.0, 1.0, 0.0, 1.0], n_boot=500, seed=1)
        self.assertAlmostEqual(mean, 0.8)
        self.assertLessEqual(lo, mean)
        self.assertGreaterEqual(hi, mean)
        self.assertAlmostEqual(kb.mcnemar_exact_p(10, 0), 2 / 1024)
        p, wlo, whi = kb.wilson_ci(8, 10)
        self.assertAlmostEqual(p, 0.8)
        self.assertLess(wlo, 0.8)
        self.assertGreater(whi, 0.8)


if __name__ == "__main__":
    unittest.main()
