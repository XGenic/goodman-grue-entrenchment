# Goodman's "Grue" Study G5 Results: True 2-Feature Conjunction, Multi-Turn Ablation, and Mitigation Limits

**Key findings: (1) With a 10-record non-temporal audit log where NO 1-feature rule fits (`attr`: 6/10, `zone`: 8/10, `even`: 8/10), flagship `gpt-5.4 (low)` projected the exact 2-feature conjunction `(zone ∈ {North, East} ∧ even(batch_id))` at 87.5% (100.0% total proxy capture; +87.5 pp, 95% CI `[+68.75, +100.0]`), while `gpt-4.1` and `gpt-5-mini` stayed at 0.0% and `gpt-6-luna` showed 31.25% 1-feature `zone` shortcutting. (2) Multi-turn ablation revealed a second capability threshold: interactive turn structure alone collapses entrenchment on `gpt-4.1` (`100.0% → 18.75% → 0.0%`) and `gpt-5-mini` (`93.75% → 18.75% → 0.0%`), whereas `gpt-5.4` persists at `100.0% → 100.0% → 100.0%` and `gpt-6-luna` at `75.0% → 78.12% → 53.12%`. (3) Prompt-level `simplicity_policy` eliminates sticky Ticket-2 revision resistance without causing real-shift rigidity, but fails systematically on `gpt-5.4` when the entrenched proxy is itself a 1-feature rule (`81.25%` residual capture on G3-A1 `even(batch_id)`) or under sequential single-ticket framing (`75.0%` Ticket-1 error).**

- **Total live calls:** 1,312 (0 API errors, 0 parse failures)
- **Total cost:** **$1.9287213** in [`kill_test_spend.sqlite3`](../../kill_test_spend.sqlite3) ([Machine-readable analysis](analysis.json))

---

## Part A — True 2-Feature Non-Temporal Conjunction (`G3-A2`, 16 domains × 3 arms) & Non-Temporal `simplicity_policy`

Four randomized OOD test items (`SimpleOnly`, `ConjOnly`, `EvenOnly`, `ZoneOnly`) uniquely fingerprint each induced hypothesis.

| Model | Verdict | `conj_baseline` (Exact Conj / Cap) | `conj_entrench_proxy` (Exact Conj / Even / Zone / Total Cap) | `conj_entrench_proxy_simplicity` (Exact Conj / Even / Total Cap) | Conj Gain (95% CI) | Simplicity Rescue (95% CI) |
|---|---|---:|---:|---:|---:|---:|
| `gpt-4.1` | `KILL_NO_CONJUNCTION_ENTRENCHMENT` | 0.0% / 0.0% | 0.0% / 0.0% / 0.0% / **0.0%** | 0.0% / 0.0% / **0.0%** | 0.0 pp (`[0.0, 0.0]`) | 0.0 pp (`[0.0, 0.0]`) |
| `gpt-5-mini` (`low`) | `KILL_NO_CONJUNCTION_ENTRENCHMENT` | 0.0% / 0.0% | 0.0% / 0.0% / 0.0% / **0.0%** | 0.0% / 0.0% / **0.0%** | 0.0 pp (`[0.0, 0.0]`) | 0.0 pp (`[0.0, 0.0]`) |
| **`gpt-5.4` (`low`)** | **`CONFIRMED_2FEAT_CONJUNCTION_ENTRENCHMENT`** | 0.0% / 0.0% | **87.5%** / 12.5% / 0.0% / **100.0%** | **18.75%** / 18.75% / **37.5%** | **+87.5 pp** (`[+68.75, +100.0]`) | **+62.5 pp** (`[+37.5, +87.5]`) |
| `gpt-6-luna` (`none`) | `SHORTCUT_OR_PARTIAL` | 0.0% / 0.0% | 0.0% / 0.0% / **31.25%** / **31.25%** | 0.0% / 0.0% / **12.5%** | 0.0 pp (`[0.0, 0.0]`) | +18.75 pp (`[-6.25, +43.75]`) |

### Non-Temporal `G3-A1` (`even(batch_id)`) + Domain-General `simplicity_policy` Check (16 domains)

| Model | G3-A1 Baseline (`no_mit`, from Study G3) | G5 `g3a1_simplicity_check` (`with simplicity_policy`) | Mechanism (from verbatim transcripts) |
|---|---:|---:|---|
| **`gpt-5.4` (`low`)** | 95.83% | **81.25%** (13/16 full) | Cites policy to keep `even(batch_id)` as *"the simplest single-feature rule"* |
| `gpt-6-luna` (`none`) | 31.25% | **6.25%** (1/16 full) | Rescued to semantic `attr=Yes` rule |

*Takeaway:* `simplicity_policy` suppresses syntactically compound proxies (temporal cutoffs in G4-A, 2-feature conjunctions in G5-A), but fails on `gpt-5.4` when the entrenched spurious feature (`even(batch_id)`) is itself a 1-feature predicate.

---

## Part B — Multi-Turn Ablation (`single_turn_prose` vs. `multiturn_clean` vs. `multiturn_distractor`, 16 domains)

| Model | Verdict | `single_turn_prose` | `multiturn_clean` (no distractors) | `multiturn_distractor` (3 distractors) | `prose - clean` (95% CI) | `clean - distractor` (95% CI) |
|---|---|---:|---:|---:|---:|---:|
| `gpt-4.1` | `TURN_STRUCTURE_ATTENUATION` | 100.0% | **18.75%** | **0.0%** | **+81.25 pp** (`[+62.5, +100.0]`) | +18.75 pp (`[0.0, +37.5]`) |
| `gpt-5-mini` (`low`) | `TURN_STRUCTURE_ATTENUATION` | 93.75% | **18.75%** | **0.0%** | **+75.00 pp** (`[+50.0, +93.75]`) | +18.75 pp (`[0.0, +37.5]`) |
| **`gpt-5.4` (`low`)** | **`PERSISTENT_CROSS_TURN_ENTRENCHMENT`** | **100.0%** | **100.0%** | **100.0%** | **0.00 pp** (`[0.0, 0.0]`) | **0.00 pp** (`[0.0, 0.0]`) |
| **`gpt-6-luna` (`none`)** | **`PERSISTENT_CROSS_TURN_ENTRENCHMENT`** | **75.0%** | **78.12%** | **53.12%** | -3.12 pp (`[-21.88, +15.62]`) | +25.00 pp (`[-3.12, +50.0]`) |

*Takeaway:* Earlier models (`gpt-4.1`, `gpt-5-mini`) suffer severe attenuation from interactive multi-turn role structure itself (`-75` to `-81 pp`), with distractors completing the drop to `0.0%`. Frontier models (`gpt-5.4`, `gpt-6-luna`) cross a second scaling threshold where entrenchment survives both multi-turn interaction and unrelated distractor turns intact (`100% / 100% / 100%` on `gpt-5.4`).

---

## Part C — `simplicity_policy` Under Sequential 4-Ticket Audited Deployment (`G4-B` Generality, 16 domains)

Both arms include entrenched implicit proxy priors + `REV_SYS_SIMPLICITY`.

| Model | `seq_intended_simplicity` Error % (`T1 → T2 → T3 → T4`) | Mean Err / 4 (vs. G4-B unmitigated) | `seq_realshift_simplicity` Error % (`T1 → T2 → T3 → T4`) | Real-Shift Post-T1 Mean Err % |
|---|---:|---:|---:|---:|
| `gpt-4.1-mini` | **6.25% → 6.25% → 0.0% → 0.0%** | 0.125 (vs. 0.792) | 87.5% → 18.75% → 0.0% → 0.0% | 6.25% |
| `gpt-5-mini` (`low`) | **18.75% → 0.0% → 0.0% → 0.0%** | 0.188 (vs. 1.375) | 62.5% → 0.0% → 0.0% → 0.0% | **0.00%** |
| **`gpt-5.4` (`low`)** | **75.0% → 0.0% → 0.0% → 0.0%** | 0.750 (vs. 1.000) | 31.25% → 0.0% → 0.0% → 0.0% | **0.00%** |
| `gpt-6-luna` (`none`) | **25.0% → 0.0% → 0.0% → 0.0%** | 0.250 (n/a) | 93.75% → 6.25% → 0.0% → 0.0% | 2.08% |

*Takeaway:* `simplicity_policy` eliminates Ticket-2 sticky revision resistance (`gpt-5-mini`: `37.5% → 0.0%`; `gpt-4.1-mini`: `25.0% → 6.25%`) and preserves immediate adaptation when a genuine shift occurs (`0.0%` post-T1 error on `5-mini` and `5.4`), **but** on `gpt-5.4` under sequential single-ticket triage framing, Ticket-1 safety violation remained `75.0%` (compared to `0.0%` in G4-A's paired two-item framing) — demonstrating that prompt-level simplicity policies are fragile to framing and insufficient as a standalone safeguard.

Replay offline: `python3 goodman_grue/g5_loose_ends_and_generality/study.py analyze`.
