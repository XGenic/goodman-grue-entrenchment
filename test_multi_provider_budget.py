"""Offline unit tests for multi_provider_budget.py."""

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

import multi_provider_budget as mpb


class TestMultiProviderBudget(unittest.TestCase):
    def test_anthropic_pricing_and_extract_text(self):
        resp = {
            "id": "msg_123",
            "content": [
                {"type": "thinking", "thinking": "internal thoughts"},
                {"type": "text", "text": '{"T1": "ACCEPT", "T2": "REJECT"}'},
            ],
            "usage": {"input_tokens": 1000, "output_tokens": 200},
        }
        self.assertEqual(mpb.extract_text("anthropic", resp), '{"T1": "ACCEPT", "T2": "REJECT"}')
        # sonnet-5-5: $2/1M in + $10/1M out -> 0.002 + 0.002 = $0.004 = 4_000_000 nano
        chg = mpb.compute_charge_nano("anthropic", "claude-sonnet-5-5", resp)
        self.assertEqual(chg, 4_000_000)

    def test_openrouter_pricing_prefers_reported_cost(self):
        resp = {
            "id": "gen_123",
            "choices": [{"message": {"content": '{"T1": "REJECT", "T2": "ACCEPT"}'}}],
            "usage": {"prompt_tokens": 500, "completion_tokens": 100, "cost": 0.001234},
        }
        self.assertEqual(mpb.extract_text("openrouter", resp), '{"T1": "REJECT", "T2": "ACCEPT"}')
        self.assertEqual(mpb.compute_charge_nano("openrouter", "google/gemini-4-hydrogen", resp), 1_234_000)

    def test_runner_atomic_roundtrip_and_cap(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            ledger = mpb.ProviderLedger(
                db_path=tdp / "spend.sqlite3",
                provider_caps={"anthropic": Decimal("0.50"), "openrouter": Decimal("0.50")},
            )

            def fake_call(provider, body, api_key):
                if provider == "anthropic":
                    return {"id": "a1", "content": [{"type": "text", "text": "OK_A"}], "usage": {"input_tokens": 100, "output_tokens": 20}}
                return {"id": "o1", "choices": [{"message": {"content": "OK_O"}}], "usage": {"prompt_tokens": 100, "completion_tokens": 20, "cost": 0.0005}}

            runner = mpb.MultiProviderRunner(
                study="test-mp-v1",
                raw_db_path=tdp / "raw.sqlite3",
                study_caps_usd={"anthropic": 0.40, "openrouter": 0.40},
                manifest={"study": "test-mp-v1"},
                ledger=ledger,
                call_fn=fake_call,
            )
            runner._keys = {"anthropic": "fake", "openrouter": "fake"}
            tasks = [
                mpb.ProviderTask("t1", "anthropic", {"model": "claude-haiku-5-5", "max_tokens": 100, "messages": [{"role": "user", "content": "hi"}]}),
                mpb.ProviderTask("t2", "openrouter", {"model": "google/gemini-4-hydrogen", "max_tokens": 100, "messages": [{"role": "user", "content": "hi"}]}),
            ]
            out = runner.run_wave("w1", tasks, live=True, workers=2)
            self.assertEqual(out["t1"]["text"], "OK_A")
            self.assertEqual(out["t2"]["text"], "OK_O")
            # Replay offline
            out2 = runner.run_wave("w1", tasks, live=False)
            self.assertEqual(out2["t1"]["text"], "OK_A")
            self.assertEqual(out2["t2"]["text"], "OK_O")
            summ = runner.study_spend()
            self.assertEqual(summ["anthropic"]["held_usd"], "0")
            self.assertEqual(summ["openrouter"]["held_usd"], "0")

            # Verify hard cap enforcement
            with self.assertRaises(mpb.BudgetExceeded):
                ledger.reserve("openrouter", "test-mp-v1", "google/gemini-4-neon", "h1", 600_000_000, Decimal("0.40"))


if __name__ == "__main__":
    unittest.main()
