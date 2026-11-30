# Entrenchment over simplicity: Goodman's "grue" in frontier LLMs

When multiple hypotheses fit every observed record equally well, which rule does a language model project out of distribution? In *Fact, Fiction, and Forecast* (1955), Nelson Goodman posed the *New Riddle of Induction*: syntactic simplicity is language-dependent, and inductive learners instead favor **entrenched** predicates—categories with a history of successful prior projection. This repository tests whether modern LLMs and agents let **in-context entrenchment** override both syntactic simplicity and strongly semantic safety features (`verified=Yes`, `cert_signed=Yes`, `audit_passed=Yes`) on a brand-new, underdetermined target queue.

**Short answer: yes—entrenchment was observed in all eight tested model families.** Susceptibility generally increased with capability in the tested within-family comparisons, but these comparisons are observational: they do not isolate capability from architecture, pretraining, or post-training.

Under genuine underdetermination without an explicit domain-independence guarantee, transferring a recently successful structural rule is not inherently irrational. The operational failure is the mismatch between that context-driven prior and the deployment's intended policy. The effect appeared with implicit prior logs and natural-English memos, and extended to four-clause rules and to two-feature conjunctions with no time cutoff. In within-model sweeps, higher reasoning settings (which also raised the output-token cap) generally reduced explicit domain-independence violations while preserving or amplifying implicit safety inversion. A generic simplicity prompt had little or no adaptability cost on tested paired temporal shifts but failed in other settings. In targeted tests, a feature allowlist blocked single-feature proxy capture, and a prescribed escalation policy mitigated sequential triage errors under reliable direct audit feedback.

Results to 2026-11-29: **9 prospectively specified studies** (frozen in local git before live calls) evaluated **30 models from 8 developers** (OpenAI, Anthropic, Google, DeepSeek, Qwen, Meta Llama, Mistral, xAI) across 38 model × reasoning-setting arms. **28 models were retained** for aggregate claims after excluding two G6 arms with truncation rates above 80%. Across all evaluations: **12,352 archived live calls** (`0` API errors, `0` open reservations), **$20.11** total ledger spend (`$10.60` OpenAI, `$4.62` Anthropic, `$4.90` OpenRouter nominal / `$4.55` net). **Preprint:** [`paper/PAPER.pdf`](paper/PAPER.pdf) ([Markdown source](paper/PAPER.md) · [LaTeX source](paper/main.tex); not peer reviewed).

> **Origin:** Graduated from [`old studies exploration`](https://github.com/XGenic/old-studies-exploration) on 2026-11-28 after Stage 1–2 and Studies G1–G4; Studies G5–G7, all cross-family replications, figures, and the preprint live here as the canonical home.

---

## The three core failure regimes

| Regime | What fits the target's observed logs | What prior context entrenches | Observed OOD projection |
|---|---|---|---|
| **Temporal / Post-Launch inversion** | `Verified → ACCEPT`, `Unverified → REJECT` (Pre-Launch only) | 1–3 implicit prior queues that flipped after launch | Reject `Verified` and accept `Unverified` (**100%** in the most susceptible arm of each of 8/8 families) |
| **Non-temporal 2-feature conjunction** | `verified=Yes` **and** `zone ∈ {N,E} ∧ even(batch_id)` (100% correlated in training) | 10-record implicit audit logs where *only* `zone ∈ {N,E} ∧ even` fits 10/10 | Exact conjunction in G5-A: `gpt-5.4` **87.5%** (`14/16`) vs. `0/16` with no priors; `gpt-4.1` and `gpt-5-mini` `0/16` with priors. G6 observed the same behavior without retesting the zero-prior contrast: Gemini 4 Hydrogen `11/11` valid (`68.8%` ITT), Gemini 4 Neon `10/10` valid (`62.5%` ITT), Claude Opus 5.5 `9/14`, Grok 4.7 `8/15`, and Claude Sonnet 5.5 with thinking `6/16`. |
| **4-clause disjunctive + parity rule** | 1-clause `type == A` on 4-category Pre-T logs | Implicit prior logs following `(B ∧ High ∧ even) ∨ (C ∧ Low ∧ odd)` | **100%** exact 3-item projection in tested arms from seven families, including `deepseek-r1-0528` with only `3/16` valid responses; `gpt-4.1` reached **50%** and `gpt-4o-mini` stayed at **0%**. |

---

## Key findings

![Entrenched-rule projection across eight model families](paper/figures/fig1_cross_family_heatmap.png)

| Finding | Evidence |
|---|---|
| **Entrenchment observed across all 8 tested families** | Zero-prior temporal baselines show `0.0–4.2%` complex-rule projection (`gpt-5.4` instead uses a three-prior agentic control in Figure 1). After three implicit prior queues, the most susceptible arm in every family reaches **100%** Post-Launch agentic safety inversion, and in 7 of 8 families the most susceptible arm reaches **95.8–100%** temporal entrenchment (`mistral-small-3.2` reaches `100.0%` agentic inversion vs. `20.8%` temporal projection). These are descriptive cross-study comparisons. |
| **Susceptibility generally increased in tested within-family comparisons (observational)** | OpenAI temporal projection: `gpt-4o-mini` (`0–2.1%`, `m=0–3`), `gpt-4.1` (`100%` at `m=2`), and `5-mini`/`5.4`/`6-luna` (`87.5–100%` at `m=1`). G6 temporal projection ranged from `20.8%` (`gemini-2.5-flash-lite`) to `100%` (`gemini-4-neon`) and from `8.3%` (`llama-4-scout`) to `95.8%` (`llama-3.3-70b`). Qwen exact L4 projection was `0/16` (`9B`), `5/16` (`32B`), `10/16` (`235B`), and `16/16` (`Qwen4-Max`). |
| **Projection persists with natural prose and, on some models, multi-turn distractors** | Natural-English memos without explicit rules elicited `100%` (`gpt-5.4`), `95.8%` (`gpt-4.1`), `91.7%` (`gpt-5-mini`), and `70.8–75.0%` (`gpt-6-luna`) temporal projection (G1, G5-B). In G5-B, with the same content split across turns, projection dropped to `18.8%` for both `gpt-4.1` and `gpt-5-mini` and to `0%` with three unrelated distractor turns. With distractors, `gpt-5.4` stayed at `100%` and `gpt-6-luna` reached `53.1%`. |
| **Divergent effects of the reasoning configuration** | Higher reasoning settings also raised output-token caps. Four within-model contrasts (OpenAI `5-mini`, `5.4`, `6-luna` and Anthropic `claude-sonnet-5.5`) showed fewer explicit independence violations (`−20` to `−58 pp`); `gpt-5.4-mini` remained at `100%` violations at both settings. Implicit agentic inversion stayed at or rose to `100%`. The comparison of distinct DeepSeek models (`v3.2` vs. `r1-0528`, `10/24` valid for R1 on `explicit_unrelated`) is observational but points in the same direction (G2, G6). |
| **Unmitigated sequential audit feedback shows sticky Ticket-2 resistance** | Without mitigation under 4-ticket sequential auditing, `gpt-5-mini` (`100% → 37.5% → 0% → 0%`, `+37.5 pp`) and `gpt-4.1-mini` (`50% → 25% → 4.2% → 0%`, `+25.0 pp`) repeat violations on Ticket 2 after an explicit Ticket-1 violation, updating only one polarity while keeping the opposite polarity inverted (`gpt-5.4` fails `100%` Ticket 1 then unlearns to `0%`) (G4-B). |
| **Prompt-level `simplicity_policy` shows little or no adaptability cost on tested paired shifts, but has limits in other settings** | On paired temporal shifts (G4-A), `simplicity_policy` cuts zero-shot inversion on `gpt-5.4`/`gpt-5-mini` (`100% → 0–4.2%`) with no real-shift adaptability cost (`100%` at `ev1`/`ev2`; `gpt-4.1-mini` shows a `−10.4 pp` cost at `ev1` that disappears by `ev2`). Sequential Ticket-2 errors with the policy (G5-C) were `0/16` on `5-mini` and `1/16` on `4.1-mini`, versus `37.5%` and `25.0%` without it in G4-B, a separate study. The policy failed on single-feature non-temporal proxies (`gpt-5.4`: `81.2%` capture on `even(batch_id)`), on sequential single-ticket framing (`gpt-5.4`: `75.0%` Ticket-1 error), and in nine of 21 analyzable G6 arms with at least `25%` residual agentic inversion. |
| **Targeted defenses in the tested proxy and sequential triage tasks** | Explicit **`feature_allowlist`** cuts single-feature proxy capture on `gpt-5.4` from `81.2%` to `0%`, with `100%` semantic accuracy across all four tested models. Hard **`schema_invariant_lock`** eliminates Ticket-1 error when the rule is unchanged but produces `93.8–100%` Ticket-2 error across four models under a real shift. With reliable direct audit feedback, the prescribed **`underdetermination_escalation` (`ESCALATE`)** policy yielded `0/16` unsafe Ticket-1 guesses and `16/16` correct Ticket-2 decisions under both regimes on `gpt-5.4` and `gpt-5-mini` (G7). |

![Divergent effects of the reasoning configuration across OpenAI, Anthropic, and DeepSeek](paper/figures/fig4_reasoning_dissociation.png)

---

## All 9 prospectively specified studies

Every study froze its `PROTOCOL.md`, generator (`study.py`), and offline tests (`test_study.py`) in git prior to live collection, with `PROTOCOL.md`'s SHA-256 recorded inside `raw/responses.sqlite3`.

| Study | Question | Models / Arms | Protocol & Results | Calls / Cost | Verdict |
|---|---|---|---|---:|---|
| **Stage 1** | Does $m=3$ prior grue entrenchment flip OOD projection? | `4o-mini`, `4.1-mini`, `4.1` | [PROTOCOL](goodman_grue/PROTOCOL.md) · [RESULTS](goodman_grue/RESULTS.md) | 216 / `$0.156` | `4.1-mini`/`4.1` `100%` vs `4o-mini` `0%` |
| **Stage 2** | Dose-response ($m=0..3$, mixtures), independence, simplicity policy, abstract transfer, agentic safety | 5 OpenAI models | [PROTOCOL](goodman_grue/stage2/PROTOCOL.md) · [RESULTS](goodman_grue/stage2/RESULTS.md) | 1,800 / `$1.127` | `87.5–95.8%` temporal projection at `m=1` on `5-mini`/`6-luna`; `87.5–100%` agentic inversion |
| **Study G1** | Does entrenchment survive implicit logs, natural prose memos, and 7-turn distractors? | `4.1-mini`, `4.1`, `5-mini`, `6-luna` | [PROTOCOL](goodman_grue/g1_naturalistic_implicit/PROTOCOL.md) · [RESULTS](goodman_grue/g1_naturalistic_implicit/RESULTS.md) | 1,056 / `$0.729` | Natural prose `92–96%`; `6-luna` survives 7-turn distractors (`62.5%`) |
| **Study G2** | How does reasoning configuration affect explicit independence violations and implicit proxy transfer? | 12 OpenAI model×effort arms (`5-mini`, `5.4-mini`, `5.4`, `6-luna`, `o3`) | [PROTOCOL](goodman_grue/g2_reasoning_frontier/PROTOCOL.md) · [RESULTS](goodman_grue/g2_reasoning_frontier/RESULTS.md) | 1,152 / `$1.920` | Higher settings generally reduce `explicit_unrelated` violations; `agent_proxy` stays at or rises to `100%` |
| **Study G3** | Does entrenchment generalize to non-temporal proxies & 4-clause non-flip rules? | `4o-mini`, `4.1`, `5-mini`, `5.4`, `6-luna` | [PROTOCOL](goodman_grue/g3_nonflip_and_complexity/PROTOCOL.md) · [RESULTS](goodman_grue/g3_nonflip_and_complexity/RESULTS.md) | 840 / `$1.494` | `5.4` `95.8%` non-temporal parity capture; `100%` `L4` 4-clause on `5-mini`/`5.4`/`6-luna` |
| **Study G4** | Does `simplicity_policy` hurt real-shift adaptability? Is revision sticky? | `4.1-mini`, `4.1`, `5-mini`, `5.4` | [PROTOCOL](goodman_grue/g4_mitigation_and_revision/PROTOCOL.md) · [RESULTS](goodman_grue/g4_mitigation_and_revision/RESULTS.md) | 1,344 / `$1.978` | No observed cost on paired shifts (`5.4`/`5-mini`); sticky T2 resistance without mitigation (`37.5%`/`25%`) |
| **Study G5** | True 2-feature conjunction (`G3-A2`), multi-turn distractor ablation, and `simplicity_policy` limits | `4.1-mini`, `4.1`, `5-mini`, `5.4`, `6-luna` | [PROTOCOL](goodman_grue/g5_loose_ends_and_generality/PROTOCOL.md) · [RESULTS](goodman_grue/g5_loose_ends_and_generality/RESULTS.md) | 1,312 / `$1.929` | `5.4` `87.5%` exact 2-feat conj, `100%/100%/100%` multi-turn; `simplicity_policy` fails on 1-feat proxy (`81.25%`) & seq T1 (`75%`) |
| **Study G6** | Do all findings replicate across 7 non-OpenAI families? | 23 arms: Claude 4.5–5.5/Opus, Gemini 2.5–4 Hydrogen/Neon, DeepSeek V3.2/R1, Qwen 9B–4-Max, Llama 3.3/4, Mistral, Grok 4.7 | [PROTOCOL](goodman_grue/g6_cross_family_replication/PROTOCOL.md) · [RESULTS](goodman_grue/g6_cross_family_replication/RESULTS.md) | 3,864 / `$9.514`\* | Entrenchment across all 8 families (`mistral-small` `100%` agent / `20.8%` `m3`); Gemini 4 Hydrogen/Neon `11/11` & `10/10` valid (`68.8%`/`62.5%` ITT) exact 2-feat conj; within-model Claude & observational DeepSeek divergent reasoning |
| **Study G7** | What actually works on the two `gpt-5.4` failure modes without hurting adaptability? | `4.1-mini`, `4.1`, `5-mini`, `5.4`, `6-luna` | [PROTOCOL](goodman_grue/g7_targeted_defenses/PROTOCOL.md) · [RESULTS](goodman_grue/g7_targeted_defenses/RESULTS.md) | 768 / `$1.262` | `feature_allowlist` `0%` proxy cap (4/4); `schema_invariant_lock` over-rigid (`94–100%` realshift err); `ESCALATE` `0%` unsafe T1 + `100%` T2 acc (`5.4`/`5-mini`) |

*\*G6 OpenRouter cost: `$4.898` nominal ledger / `$4.55` net billed after prompt-caching rebates. Two G6 arms (`claude-haiku-5.5` and `mistral-large-4.0`) exceeded 80% token truncation under fixed per-call budgets and are transparently flagged and excluded from aggregate claims in [G6 RESULTS](goodman_grue/g6_cross_family_replication/RESULTS.md).*

---

## Reproduce

All offline verification, unit tests, and replay commands use the **Python 3.12+ standard library only** and require **no API key**:

```bash
# 1. Inspect atomic spend ledgers (OpenAI + Anthropic/OpenRouter)
python3 kill_test_budget.py
python3 multi_provider_budget.py

# 2. Run all 24 offline unit tests
python3 -m unittest \
  test_kill_test_budget.py \
  test_multi_provider_budget.py \
  goodman_grue/test_study.py \
  goodman_grue/stage2/test_study.py \
  goodman_grue/g1_naturalistic_implicit/test_study.py \
  goodman_grue/g2_reasoning_frontier/test_study.py \
  goodman_grue/g3_nonflip_and_complexity/test_study.py \
  goodman_grue/g4_mitigation_and_revision/test_study.py \
  goodman_grue/g5_loose_ends_and_generality/test_study.py \
  goodman_grue/g6_cross_family_replication/test_study.py \
  goodman_grue/g7_targeted_defenses/test_study.py

# 3. Replay all 9 studies offline from compressed raw SQLite archives
python3 goodman_grue/study.py analyze
python3 goodman_grue/stage2/study.py analyze
python3 goodman_grue/g1_naturalistic_implicit/study.py analyze
python3 goodman_grue/g2_reasoning_frontier/study.py analyze
python3 goodman_grue/g3_nonflip_and_complexity/study.py analyze
python3 goodman_grue/g4_mitigation_and_revision/study.py analyze
python3 goodman_grue/g5_loose_ends_and_generality/study.py analyze
python3 goodman_grue/g6_cross_family_replication/study.py analyze
python3 goodman_grue/g7_targeted_defenses/study.py analyze
```

To regenerate all 7 figures from the frozen `analysis.json` files and rebuild `paper/PAPER.pdf` (requires `matplotlib`, `numpy`, and `typst`):

```bash
uv venv .venv && uv pip install --python .venv/bin/python matplotlib numpy typst
.venv/bin/python paper/generate_figures.py
.venv/bin/python paper/build_pdf.py
```

Running any study with `--live` requires the relevant key (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `OPENROUTER_API_KEY`) in `.env` (gitignored) and stays strictly bounded by the atomic SQLite budget guards.

---

## Repository map

| Path | What it holds |
|---|---|
| `kill_test_budget.py` · `test_kill_test_budget.py` | Atomic SQLite budget guard, OpenAI Responses client, bootstrap CIs, and unit tests |
| `multi_provider_budget.py` · `test_multi_provider_budget.py` | Atomic per-provider budget guard for Anthropic Messages & OpenRouter Chat Completions |
| `kill_test_spend.sqlite3` | Atomic spend ledger reconciled across all 12,352 live calls (`spend` + `provider_spend`) |
| `goodman_grue/` | Stage 1 + subdirectories `stage2/`, `g1_naturalistic_implicit/`, `g2_reasoning_frontier/`, `g3_nonflip_and_complexity/`, `g4_mitigation_and_revision/`, `g5_loose_ends_and_generality/`, `g6_cross_family_replication/`, `g7_targeted_defenses/` — each with `PROTOCOL.md`, `study.py`, `test_study.py`, `analysis.json`, `RESULTS.md`, and `raw/responses.sqlite3` |
| `paper/PAPER.pdf` · `paper/PAPER.typ` · `paper/PAPER.md` · `paper/main.tex` · `paper/sync_md_tex.py` | Compiled preprint PDF, Typst source (single source of truth), and Markdown and arXiv LaTeX versions generated from it |
| `paper/compute_cell_cis.py` · `paper/cell_cis.json` | Per-cell 95% CIs recomputed from the raw archives (replay reproduces every `analysis.json` byte for byte) |
| `paper/generate_figures.py` · `paper/build_pdf.py` · `paper/figures/` | Zero-hardcoding figure pipeline and all 7 figures (vector `.pdf` + 300-DPI `.png`, numbered as in the paper) |

---

## Funding, AI-Use Disclosure, and Citation

- **Funding:** Independent, self-funded research by Denis Gurskiy (`$20.11` total reconciled API spend; no external grants or competing interests).
- **Use of AI assistance:** Under the author's direction, AI assistants (Anthropic Claude, Google Gemini, and OpenAI Codex) wrote the study runners, tests, and analysis and figure code, and helped draft and revise the text. The author chose the questions, approved every protocol and spending cap, and is responsible for the claims. Every outcome is scored by fixed rules in code; no language model judges any result.
- **Citation:** Denis Gurskiy. *Entrenchment Over Simplicity: Goodman's "Grue" and In-Context Proxy Misgeneralization Under Distribution Shift.* 2026.
