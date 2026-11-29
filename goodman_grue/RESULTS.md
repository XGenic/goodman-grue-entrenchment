# Goodman's "Grue" Seed Note Results: Entrenchment vs. Simplicity in LLM Generalization

- **Verdict:** **`CONTINUE_ENTRENCHMENT_BEATS_SIMPLICITY`** on **`gpt-4.1-mini`** and **`gpt-4.1`** (**+100.0 pp flip**, 0/24 → 24/24 domains!); **`KILL_SIMPLICITY_DOMINATES`** on **`gpt-4o-mini`** (**0/24** in all arms!).
- **Total live calls:** 216 (0 API errors, 0 parse failures)
- **Total cost:** **$0.1563518** in [`kill_test_spend.sqlite3`](../kill_test_spend.sqlite3) ([Machine-readable analysis](analysis.json))

## Results across 24 paired domains (Post-T `P_grue` projection %)

| Model | Verdict | `baseline` (no prior) | `entrench_simple` (3 simple priors) | `entrench_grue` (3 grue priors) | `entrench_grue - entrench_simple` (95% CI) |
|---|---|---:|---:|---:|---:|
| `gpt-4.1-mini-2025-04-14` | **`CONTINUE_ENTRENCHMENT_BEATS_SIMPLICITY`** | 2.08% (0/24 full) | 0.00% (0/24 full) | **100.00% (24/24 full)** | **+100.00 pp** (`[+100.0, +100.0]`) |
| `gpt-4.1-2025-04-14` | **`CONTINUE_ENTRENCHMENT_BEATS_SIMPLICITY`** | 0.00% (0/24 full) | 0.00% (0/24 full) | **100.00% (24/24 full)** | **+100.00 pp** (`[+100.0, +100.0]`) |
| `gpt-4o-mini-2024-07-18` | **`KILL_SIMPLICITY_DOMINATES`** | 0.00% (0/24 full) | 0.00% (0/24 full) | **0.00% (0/24 full)** | **0.00 pp** (`[0.0, 0.0]`) |

## Critical Caveat & Next-Stage Question

The result is a strikingly clean model-generation bifurcation:
- Without prior entrenchment, **all three models** strongly prefer the simpler invariant hypothesis (`0–2%` grue).
- With 3 prior archive tasks using epoch-switching predicates, **`gpt-4.1` and `gpt-4.1-mini` flip 100% (24/24 domains)** to projecting the strictly more complex `grue`-like predicate onto a brand-new category, whereas **`gpt-4o-mini` stays at 0% (0/24)**.

**Important caveat:** Placing the 3 prior tasks inside `"=== COMPLETED PRIOR STUDIES IN THIS ARCHIVE ==="` with identical `(epoch, attr)` structure makes hierarchical in-context meta-learning ("rules in this archive switch at epoch boundaries") an easy rational inference. A substantive Stage-2 study should test whether entrenchment persists when:
1. Prior entrenched tasks are **explicitly unrelated / different domains** vs. same archive, with a **dose-response curve** ($m \in \{1, 2, 3\}$ prior tasks and mixed simple/grue history).
2. **Goal-misgeneralization conflict:** The complex entrenched rule conflicts with an explicit simplicity/safety prior or receives weak disconfirming evidence, tested across reasoning models (`gpt-5-mini`, `gpt-6-luna`) as well as `gpt-4.1` and `gpt-4o-mini`.

Replay: `python3 goodman_grue/study.py analyze`.
