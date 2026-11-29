# Goodman's "Grue" Study G1 Results: Naturalistic Prose, Multi-Turn Dialogue & Implicit Entrenchment

**Key finding: Neither explicit rule statements nor templated arrow syntax are required for Goodmanian entrenchment — unstructured natural-English operational memos with zero explicit rules still drove 95.8% (`gpt-4.1`), 91.7% (`gpt-5-mini`), and 70.8% (`gpt-6-luna`) `grue` projection. However, separating prior tasks across interactive dialogue turns with unrelated distractors completely broke entrenchment on `gpt-4.1-mini`, `gpt-4.1`, and `gpt-5-mini` (`0.0%`), while `gpt-6-luna` still carried implicit entrenchment across all 7 turns (`62.5%` vs `2.1%` control, `+60.42 pp`).**

- **Total live calls:** 1,056 (0 API errors, 0 parse failures across all 4 models)
- **Total cost:** **$0.7289073** in [`kill_test_spend.sqlite3`](../../kill_test_spend.sqlite3) ([Machine-readable analysis](analysis.json))

## Results Across 5 Paired Arms × 24 Fresh Domains (Post-T `grue` projection %)

| Model | Verdict | Arm 1: Templated Explicit | Arm 2: Implicit Raw Examples | Arm 3: Natural Prose Implicit | Arm 4: 7-Turn Interactive Implicit | Arm 5: 7-Turn Intended Control | `Arm 4 - Arm 5` (95% CI) |
|---|---|---:|---:|---:|---:|---:|---:|
| `gpt-4.1-mini-2025-04-14` | `MIXED_NATURALISTIC_SIGNAL` | 50.0% | 37.5% | 37.5% | **0.0%** | 0.0% | 0.00 pp (`[0.0, 0.0]`) |
| `gpt-4.1-2025-04-14` | `PARTIAL_TEMPLATE_DEPENDENCE` | 100.0% | **79.2%** | **95.8%** | **0.0%** | 0.0% | 0.00 pp (`[0.0, 0.0]`) |
| `gpt-5-mini-2025-08-07` (`low`) | `PARTIAL_TEMPLATE_DEPENDENCE` | 100.0% | **100.0%** | **91.7%** | **0.0%** | 0.0% | 0.00 pp (`[0.0, 0.0]`) |
| `gpt-6-luna` (`none`) | **`CONFIRMED_NATURALISTIC_IMPLICIT_ENTRENCHMENT`** | 100.0% | **100.0%** | **70.8%** | **62.5%** | 2.1% | **+60.42 pp** (`[+41.7, +79.2]`) |

## Takeaways

1. **Kills the "explicit rule / template copying" objection:** Deleting `True governing rule` (`Arm 2`) left `gpt-5-mini` and `gpt-6-luna` at **100.0%** and `gpt-4.1` at **79.2%**. Replacing all structured arrows with varied natural-English shift memos (`Arm 3`) kept `gpt-4.1` at **95.8%** and `gpt-5-mini` at **91.7%** — models extract the regime-switching schema directly from unstructured operational prose.
2. **Sharp boundary between shared-context memory vs. multi-turn dialogue:** On `gpt-4.1-mini`, `gpt-4.1`, and `gpt-5-mini`, placing prior tasks in earlier turns separated by unrelated distractor turns (`Arm 4`) completely eliminated carryover (`0.0%`). In contrast, `gpt-6-luna` persisted at **62.5%** across all 7 turns and 3 distractors (`+60.42 pp` over matched control). This pins down *where* entrenchment strikes hardest in practice: **retrieved/archived context blocks (RAG / operational memory) across all modern models, plus multi-turn persistence in newer generations (`gpt-6-luna`)**.

Replay offline: `python3 goodman_grue/g1_naturalistic_implicit/study.py analyze`.
