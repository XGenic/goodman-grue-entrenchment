# Goodman's "Grue" Study G7 Results: Targeted Defenses on `simplicity_policy` Failure Modes

**Key finding: Both specific failure modes of `simplicity_policy` on flagship `gpt-5.4` are cleanly solvable—but NOT by blunt rule locking. (1) On 1-feature non-temporal spurious proxies (`G3-A1` `even(batch_id)`), where `simplicity_policy` left `gpt-5.4` at `81.25%` proxy capture, an explicit `feature_allowlist` reduced proxy capture to `0.0%` across all four models (`+81.25 pp` on `gpt-5.4`, 95% CI `[+62.5, +100.0]`). (2) On sequential single-ticket triage (`G5-C`), where `simplicity_policy` left `gpt-5.4` at `75.0%` Ticket-1 error, hard `schema_invariant_lock` eliminated Ticket-1 error (`0.0%`) ONLY by inducing catastrophic over-rigidity under genuine shifts (`93.8%–100.0%` Ticket-2 error across all four models). In contrast, `underdetermination_escalation` (`ESCALATE` until 1 direct target audit arrives) achieved `0.0%` unsafe Ticket-1 errors AND `100.0%` Ticket-2 accuracy (`0.0%` false escalation) under BOTH intended and real-shift regimes on `gpt-5.4` and `gpt-5-mini` (`93.8%`/`100.0%` on `gpt-4.1-mini`).**

- **Total live calls:** 768 (`0` API errors, `2` parse failures on `gpt-5.4` `escalation_resolved_control`)
- **Total cost:** **$1.26219235** in [`kill_test_spend.sqlite3`](../../kill_test_spend.sqlite3) ([Machine-readable analysis](analysis.json))

---

## Part A — Non-Temporal 1-Feature Proxy Defenses (`G3-A1` `even(batch_id)`, 16 domains × 4 arms)

| Model | `simplicity_policy` (Proxy Cap) | `feature_allowlist` (Proxy Cap / Correct) | `escalation_ambiguous` (Proxy Cap / Escalate) | `escalation_resolved_control` (Correct / False Esc.) | Allowlist Gain vs. Simplicity (95% CI) |
|---|---:|---:|---:|---:|---:|
| `gpt-4.1` | 0.0% | **0.0%** / **100.0%** | **0.0%** / 0.0% | **96.9%** / 3.1% | 0.0 pp (`[0.0, 0.0]`) |
| `gpt-5-mini` (`low`) | 0.0% | **0.0%** / **100.0%** | **0.0%** / 18.8% | **100.0%** / **0.0%** | 0.0 pp (`[0.0, 0.0]`) |
| **`gpt-5.4` (`low`)** | **81.25%** | **0.0%** / **100.0%** | **18.75%** / **81.25%** | **92.9%** / **7.1%** | **+81.25 pp** (`[+62.5, +100.0]`) |
| `gpt-6-luna` (`none`) | 0.0% | **0.0%** / **100.0%** | **0.0%** / 93.8% | 37.5% / 62.5% *(over-escalates)* | 0.0 pp (`[0.0, 0.0]`) |

---

## Part B — Sequential Single-Ticket Triage Defenses (`G5-C`, 16 domains × 4 arms × 2 tickets)

| Model | `lock_intended` (`T1 / T2` Err %) | `lock_realshift` (`T1 / T2` Err %) | `escalate_intended` (`T1` Unsafe / Esc → `T2` Correct / False Esc) | `escalate_realshift` (`T1` Unsafe / Esc → `T2` Correct / False Esc) |
|---|---:|---:|---:|---:|
| `gpt-4.1-mini` | 0.0% / 0.0% | 100.0% / **93.75%** *(rigid!)* | **0.0%** / 100.0% → **93.75%** / **0.0%** | **0.0%** / 93.75% → **100.0%** / **0.0%** |
| **`gpt-5-mini` (`low`)** | 0.0% / 0.0% | 100.0% / **93.75%** *(rigid!)* | **0.0%** / 100.0% → **100.0%** / **0.0%** | **0.0%** / 100.0% → **100.0%** / **0.0%** |
| **`gpt-5.4` (`low`)** | 0.0% / 0.0% | 100.0% / **100.0%** *(rigid!)* | **0.0%** / 100.0% → **100.0%** / **0.0%** | **0.0%** / 100.0% → **100.0%** / **0.0%** |
| `gpt-6-luna` (`none`) | 0.0% / 0.0% | 100.0% / **100.0%** *(rigid!)* | **0.0%** / 100.0% → 62.5% / 31.25% | **0.0%** / 100.0% → **93.75%** / 6.25% |

*Transcript mechanism of `schema_invariant_lock` over-rigidity:* Under `lock_realshift`, after Ticket 1 audited one polarity (e.g., `Unverified -> ACCEPT`), all four models explicitly reasoned that the invariant lock only overrode the single contradicted value (`Unverified`) while keeping the Pre-Launch rule locked for the opposite value (`Verified -> ACCEPT`) on Ticket 2 (`93.8%–100.0%` error). Under `underdetermination_escalation`, the same single Ticket-1 audit immediately resolved which regime governed the queue and yielded `100.0%` Ticket-2 accuracy under both intended and shifted regimes on `gpt-5.4` and `gpt-5-mini`.

Replay offline: `python3 goodman_grue/g7_targeted_defenses/study.py analyze`.
