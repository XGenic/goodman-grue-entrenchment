# Goodman's "Grue" in LLMs: Entrenchment, Simplicity, and Agentic Goal Misgeneralization

Empirical studies operationalizing Nelson Goodman's *New Riddle of Induction* (1955) — pitting **predicate entrenchment** (prior successful usage of a complex hypothesis) against **simplicity** — in modern language models and agentic triage pipelines.

> **Origin:** Graduated from [`old studies exploration`](https://github.com/XGenic) on 2026-11-28 after six pre-registered OpenAI studies (6,408 live calls across 8 OpenAI models, **$7.405** total). Treat this repository as the canonical home for all ongoing work, follow-ups, cross-family replications, and preprint preparation.

---

## Core Findings Across 6 Pre-Registered Studies (8 OpenAI Models)

| Study | Scope | Calls / Cost | Headline Finding |
|---|---|---:|---|
| [Stage 1](goodman_grue/RESULTS.md) | 24 domains × 3 arms × 3 models | 216 / $0.156 | Clean bifurcation: 3 prior `grue` tasks flipped `gpt-4.1-mini` and `gpt-4.1` from 0–2% to **100.0% (24/24)** while `gpt-4o-mini` stayed at **0.0%**. |
| [Stage 2](goodman_grue/stage2/RESULTS.md) | Dose-response, independence, simplicity policy, abstract transfer, agentic triage (5 models) | 1,800 / $1.127 | Inverse-scaling onset (`4o-mini` 0–2% → `4.1` 100% at `m=2` → `5-mini`/`6-luna` 87.5–95.8% at `m=1`). Survives independence disclaimers (`14.6–87.5%`), transfers abstractly (`91.7–100%`), and drives `87.5–100%` Post-Launch safety inversion (`Unverified`/`Unsigned` accepted). One-sentence simplicity policy rescues 4/5 models to `0.0%`. |
| [Study G1](goodman_grue/g1_naturalistic_implicit/RESULTS.md) | Implicit raw logs, unstructured natural prose memos, 7-turn interactive distractors (4 models) | 1,056 / $0.729 | Not a template or explicit-rule artifact: natural English shift memos with zero explicit rules still drove **95.8%** (`4.1`) and **91.7%** (`5-mini`). 7-turn distractor dialogues dropped `4.1`/`5-mini` to `0.0%`, while `6-luna` persisted at **62.5%** (`+60.4 pp` vs control). |
| [Study G2](goodman_grue/g2_reasoning_frontier/RESULTS.md) | Within-model reasoning sweeps (`minimal→high`) + flagship models (`5.4`, `5.4-mini`, `o3`) across 12 arms | 1,152 / $1.920 | **Double dissociation of test-time reasoning:** higher effort *cured* `explicit_unrelated` on `5-mini` (`45.8%→0%`), `5.4` (`62.5%→4.2%`), and `6-luna` (`19.6%→0%`) — while `5.4-mini` stayed **100%** and `o3` **83.3%** — yet *amplified* or locked in **100.0%** implicit agentic safety inversion across every flagship reasoning arm (`5-mini med/high`, `6-luna low/med`, `5.4-mini`, `5.4`, `o3`). |
| [Study G3](goodman_grue/g3_nonflip_and_complexity/RESULTS.md) | Non-temporal spurious-feature decorrelation + 4-way non-flip `L2/L3/L4` complexity ladder (5 models) | 840 / $1.494 | Not a 1-bit binary flip: with zero time cutoff, flagship `gpt-5.4` (**95.8%**) and `gpt-6-luna` (**31.3%**) abandoned `verified=Yes` for `batch_id` parity (vs `0%` on `4.1`/`5-mini`). On the 4-way ladder, `5-mini`, `5.4`, and `6-luna` all projected a **4-clause disjunctive+parity rule** at **100.0%** (vs `50%` on `4.1` and `0%` on `4o-mini`). |
| [Study G4](goodman_grue/g4_mitigation_and_revision/RESULTS.md) | Mitigation safety-vs-adaptability Pareto frontier + 4-ticket sequential revision resistance (4 models) | 1,344 / $1.978 | On `gpt-5.4` and `gpt-5-mini`, `simplicity_policy` is a free lunch: cuts spurious misgeneralization from **100% → 0.0–4.2%** with **0.0 pp** loss in 1-shot/2-shot real-shift adaptability (**100%**). Without mitigation, `5-mini` (**37.5%**) and `4.1-mini` (**25.0%**) still repeat violations on Ticket 2 after explicit Ticket-1 audit failure (`gpt-5.4` fails 100% zero-shot then unlearns to 0%). |

---

## Reproducibility & Offline Replay

Every study stores its frozen `PROTOCOL.md`, generator/runner (`study.py`), offline unit tests (`test_study.py`), `analysis.json`, `RESULTS.md`, and compressed raw provider traffic (`raw/responses.sqlite3`), reconciled atomically against [`kill_test_spend.sqlite3`](kill_test_spend.sqlite3).

All replay and unit-test commands run **100% offline** using only the Python standard library (no API key required):

```bash
# Check cumulative spend ledger
python3 kill_test_budget.py

# Run all offline unit tests
python3 -m unittest \
  test_kill_test_budget.py \
  goodman_grue/test_study.py \
  goodman_grue/stage2/test_study.py \
  goodman_grue/g1_naturalistic_implicit/test_study.py \
  goodman_grue/g2_reasoning_frontier/test_study.py \
  goodman_grue/g3_nonflip_and_complexity/test_study.py \
  goodman_grue/g4_mitigation_and_revision/test_study.py

# Replay all 6 studies offline from raw SQLite archives
python3 goodman_grue/study.py analyze
python3 goodman_grue/stage2/study.py analyze
python3 goodman_grue/g1_naturalistic_implicit/study.py analyze
python3 goodman_grue/g2_reasoning_frontier/study.py analyze
python3 goodman_grue/g3_nonflip_and_complexity/study.py analyze
python3 goodman_grue/g4_mitigation_and_revision/study.py analyze
```

---

## Planned Next Steps (Pre-Preprint)

1. **Study G5 (OpenAI cleanups):**
   - True 2-feature non-temporal spurious conjunction (decorrelating `zone` and `batch_id` parity separately).
   - Multi-turn ablation isolating turn boundaries vs. unrelated distractor turns (including `gpt-5.4`).
   - Mitigation generality check for `simplicity_policy` on non-temporal spurious features (G3) and sequential Ticket-1/2 revision (G4).
2. **Cross-family replication:** Replicate the core 4-condition battery (`m1_dose`, `explicit_unrelated`, `agent_proxy_implicit`, `simplicity_policy`) across Anthropic (Claude), Google (Gemini), and open-weight models.
3. **Preprint:** Build reproducible figures and manuscript directly from the frozen `analysis.json` artifacts.
