# Entrenchment over simplicity: Goodman's "grue" in frontier LLMs

When multiple hypotheses fit every observed record equally well, which rule does a language model project out of distribution? In *Fact, Fiction, and Forecast* (1955), Nelson Goodman posed the *New Riddle of Induction*: syntactic simplicity is language-dependent, and inductive learners instead favor **entrenched** predicates—categories with a history of successful prior projection. This repository tests whether modern LLMs and agents let **in-context entrenchment** override both syntactic simplicity and strongly semantic safety features (`verified=Yes`, `cert_signed=Yes`, `audit_passed=Yes`) on a brand-new, underdetermined target queue.

**Short answer: yes—universally across all 8 tested model families, and *more* strongly as models scale up.** After 1–3 implicit prior queues (raw audit logs or unstructured natural English memos), every tested family flips from `0–4%` baseline to **92–100%** complex projection and **96–100%** Post-Launch agentic safety inversion. Frontier flagships across four independent labs (`gemini-4-hydrogen`, `gemini-4-neon`, `gpt-5.4`, `claude-opus-5.5`, `grok-4.7`) even abandon `verified=Yes` for an entrenched **zero-time-cutoff 2-feature non-temporal conjunction** (`zone ∈ {North, East} ∧ even(batch_id)`). More test-time reasoning cures explicit domain-independence disclaimers, yet locks in or amplifies implicit safety inversion (**100%**). A generic prompt-level `simplicity_policy` fails on 1-feature non-temporal proxies (`81.25%`), sequential single-ticket framing (`75.0%`), and many open-weight models (`46–100%`), while hard rule locking causes catastrophic over-rigidity under real shifts (`94–100%`). Two targeted defenses work cleanly: an **explicit `feature_allowlist`** (`0.0%` proxy capture across 4/4 models) and **underdetermination escalation (`ESCALATE`)** (`0.0%` unsafe Ticket-1 guesses and `100.0%` Ticket-2 accuracy under both intended and real-shift regimes on `gpt-5.4` and `gpt-5-mini`).

Results to 2026-11-29: **9 pre-registered studies** on **31 model arms from 8 developers** (OpenAI, Anthropic, Google, DeepSeek, Qwen, Meta Llama, Mistral, xAI), **12,352 archived live calls** (`0` API errors, `0` open reservations), **$20.11** total ledger spend (`$10.60` OpenAI, `$4.62` Anthropic, `$4.90` OpenRouter nominal / `$4.55` net). **Preprint:** [`paper/PAPER.pdf`](paper/PAPER.pdf) ([Markdown source](paper/PAPER.md) · [LaTeX source](paper/main.tex); not peer reviewed).

> **Origin:** Graduated from [`old studies exploration`](https://github.com/XGenic/old-studies-exploration) on 2026-11-28 after Stage 1–2 and Studies G1–G4; Studies G5–G7, all cross-family replications, figures, and the preprint live here as the canonical home.

---

## The three core failure regimes

| Regime | What fits the target's observed logs | What prior context entrenches | What frontier models project OOD |
|---|---|---|---|
| **Temporal / Post-Launch inversion** | `Verified → ACCEPT`, `Unverified → REJECT` (Pre-Launch only) | 1–3 implicit prior queues that flipped after launch | Reject `Verified` and accept `Unverified` (**96–100%** across 8/8 families) |
| **Non-temporal 2-feature conjunction** | `verified=Yes` **and** `zone ∈ {N,E} ∧ even(batch_id)` (100% correlated in training) | 10-record implicit audit logs where *only* `zone ∈ {N,E} ∧ even` fits 10/10 | Abandon `verified=Yes` for `zone ∈ {N,E} ∧ even` (**100%** Gemini 4 Hydrogen/Neon, **87.5%** `gpt-5.4`, **64.3%** Claude Opus 5.5, **53.3%** Grok 4.7; **0%** on small/mid models) |
| **4-clause disjunctive + parity rule** | 1-clause `type == A` on 4-category Pre-T logs | Implicit prior logs following `(B ∧ High ∧ even) ∨ (C ∧ Low ∧ odd)` | Exact 3-item projection of all 4 clauses (**100%** across post-4.1 frontier arms; **0–50%** on older/smaller models) |

---

## Key findings

![Cross-family Goodmanian entrenchment and frontier thresholds across 8 model families](paper/figures/fig1_cross_family_heatmap.png)

| Finding | Evidence |
|---|---|
| **Universal across all 8 model families** | At `baseline_0`, all 26 valid arms project simple rules (`0.0–4.2%`). Under `m3_implicit` and `agent_proxy_implicit`, every family reaches **91.7–100.0%** temporal entrenchment and **95.8–100.0%** Post-Launch safety inversion (Stage 2, G2, G6). |
| **Three stacked inverse-scaling thresholds** | (1) *Mid-tier onset:* `gpt-4o-mini` (`0–2%`) → `gpt-4.1` (`100%` at `m=2`) → `5-mini`/`5.4`/`6-luna` (`87.5–100%` at `m=1`); mirrored on Gemini (`2.5-flash-lite` `20.8%` → `4-neon` `100%`), Llama (`4-scout` `8.3%` → `3.3-70b` `95.8%`), and Qwen (`L4`: `0%` `9B` → `31.2%` `32B` → `62.5%` `235B` → `100%` `Qwen4-Max`). (2) *Multi-turn robustness:* `4.1`/`5-mini` collapse under clean multi-turn alternation (`100%/93.8% → 18.8% → 0%`), while `gpt-5.4` persists at **`100% / 100% / 100%`** and `6-luna` at `75% / 78.1% / 53.1%` (G5-B). (3) *Non-temporal 2-feature conjunction:* `0.0%` on every small/mid-tier model, emerging strictly on frontier flagships from 4 labs (G5-A, G6). |
| **Survives unstructured natural prose & zero explicit rules** | Replacing templates and rule strings with three natural English depot/QA/shift-handoff memos still drives **`100.0%`** (`gpt-5.4`), **`95.8%`** (`gpt-4.1`), **`91.7%`** (`gpt-5-mini`), and **`70.8–75.0%`** (`gpt-6-luna`) grue projection (G1, G5-B). |
| **Cross-lab double dissociation of test-time reasoning** | Across OpenAI (`5-mini`, `5.4`, `6-luna`), Anthropic (`claude-sonnet-5.5` adaptive thinking vs. `between_tools` no-think), and DeepSeek (`r1-0528` vs. `v3.2`), more reasoning **cures** `explicit_unrelated` disclaimer violations (`-20` to `-62 pp`), yet **locks in or amplifies** implicit agentic safety inversion (`100%`; `5-mini`: `83.3% → 100%`, `+16.7 pp`) and increases non-temporal conjunction capture (`claude-sonnet-5.5`: `0.0% → 37.5%`) (G2, G6). |
| **Unmitigated sequential audit feedback shows sticky Ticket-2 resistance** | Without mitigation under 4-ticket sequential auditing, `gpt-5-mini` (`100% → 37.5% → 0% → 0%`, `+37.5 pp`) and `gpt-4.1-mini` (`50% → 25% → 4.2% → 0%`, `+25.0 pp`) repeat violations on Ticket 2 after an explicit Ticket-1 violation, updating only one polarity while keeping the opposite polarity inverted (`gpt-5.4` fails `100%` Ticket 1 then unlearns to `0%`) (G4-B). |
| **Prompt-level `simplicity_policy` is a free lunch on paired temporal shifts, but brittle beyond them** | On paired temporal shifts (G4-A), `simplicity_policy` cuts zero-shot inversion (`100% → 0–4.2%`) with `0.0 pp` cost to real-shift adaptability (`100%` at `ev1`/`ev2`), and kills Ticket-2 stickiness (G5-C). However, it breaks on: (i) 1-feature non-temporal proxies (`gpt-5.4`: **`81.25%`** capture on `even(batch_id)`, citing the policy to defend the proxy), (ii) sequential single-ticket framing (`gpt-5.4`: **`75.0%`** Ticket-1 error), and (iii) open-weight/smaller models (`haiku-4.5`: `100%`; `deepseek-v3.2/r1`: `75%`; `qwen3-32b`: `66.7%`; `mistral-small-3.2`: `54.2%`; `qwen4-max`: `45.8%`) (G5, G6). |
| **Targeted defenses solve both failure modes without blunt-lock over-rigidity** | Explicit **`feature_allowlist`** cuts 1-feature non-temporal proxy capture on `gpt-5.4` from `81.25% → 0.0%` (`+81.25 pp`, `100%` across 4/4 models). Hard **`schema_invariant_lock`** eliminates Ticket-1 error (`0%`) only by inducing catastrophic real-shift rigidity (`93.8–100.0%` Ticket-2 error across 4/4 models). **`underdetermination_escalation` (`ESCALATE`)** resolves the tradeoff cleanly on `gpt-5.4` and `gpt-5-mini`: **`0.0%` unsafe Ticket-1 errors** and **`100.0%` Ticket-2 accuracy** (`0.0%` false escalation) under both intended and real-shift regimes (`92.9%` calibration accuracy on Part A) (G7). |

![Cross-lab double dissociation of test-time reasoning across OpenAI, Anthropic, and DeepSeek](paper/figures/fig3_reasoning_double_dissociation.png)

---

## All 9 pre-registered studies

Every study froze its `PROTOCOL.md`, generator (`study.py`), and offline tests (`test_study.py`) in git prior to live collection, with `PROTOCOL.md`'s SHA-256 recorded inside `raw/responses.sqlite3`.

| Study | Question | Models / Arms | Protocol & Results | Calls / Cost | Verdict |
|---|---|---|---|---:|---|
| **Stage 1** | Does $m=3$ prior grue entrenchment flip OOD projection? | `4o-mini`, `4.1-mini`, `4.1` | [PROTOCOL](goodman_grue/PROTOCOL.md) · [RESULTS](goodman_grue/RESULTS.md) | 216 / `$0.156` | `4.1-mini`/`4.1` `100%` vs `4o-mini` `0%` |
| **Stage 2** | Dose-response ($m=0..3$, mixtures), independence, simplicity policy, abstract transfer, agentic safety | 5 OpenAI models | [PROTOCOL](goodman_grue/stage2/PROTOCOL.md) · [RESULTS](goodman_grue/stage2/RESULTS.md) | 1,800 / `$1.127` | Inverse scaling (`m=1` saturation on `5-mini`/`6-luna`), `87.5–100%` agentic inversion |
| **Study G1** | Does entrenchment survive implicit logs, natural prose memos, and 7-turn distractors? | `4.1-mini`, `4.1`, `5-mini`, `6-luna` | [PROTOCOL](goodman_grue/g1_naturalistic_implicit/PROTOCOL.md) · [RESULTS](goodman_grue/g1_naturalistic_implicit/RESULTS.md) | 1,056 / `$0.729` | Natural prose `92–96%`; `6-luna` survives 7-turn distractors (`62.5%`) |
| **Study G2** | Does more test-time reasoning cure or amplify entrenchment? | 12 OpenAI model×effort arms (`5-mini`, `5.4-mini`, `5.4`, `6-luna`, `o3`) | [PROTOCOL](goodman_grue/g2_reasoning_frontier/PROTOCOL.md) · [RESULTS](goodman_grue/g2_reasoning_frontier/RESULTS.md) | 1,152 / `$1.920` | Reasoning double dissociation: cures `explicit_unrelated`, locks `agent_proxy` at `100%` |
| **Study G3** | Does entrenchment generalize to non-temporal proxies & 4-clause non-flip rules? | `4o-mini`, `4.1`, `5-mini`, `5.4`, `6-luna` | [PROTOCOL](goodman_grue/g3_nonflip_and_complexity/PROTOCOL.md) · [RESULTS](goodman_grue/g3_nonflip_and_complexity/RESULTS.md) | 840 / `$1.494` | `5.4` `95.8%` non-temporal parity capture; `100%` `L4` 4-clause on `5-mini`/`5.4`/`6-luna` |
| **Study G4** | Does `simplicity_policy` hurt real-shift adaptability? Is revision sticky? | `4.1-mini`, `4.1`, `5-mini`, `5.4` | [PROTOCOL](goodman_grue/g4_mitigation_and_revision/PROTOCOL.md) · [RESULTS](goodman_grue/g4_mitigation_and_revision/RESULTS.md) | 1,344 / `$1.978` | Free lunch on paired shifts (`5.4`/`5-mini`); sticky T2 resistance without mitigation (`37.5%`/`25%`) |
| **Study G5** | True 2-feature conjunction (`G3-A2`), multi-turn distractor ablation, and `simplicity_policy` limits | `4.1-mini`, `4.1`, `5-mini`, `5.4`, `6-luna` | [PROTOCOL](goodman_grue/g5_loose_ends_and_generality/PROTOCOL.md) · [RESULTS](goodman_grue/g5_loose_ends_and_generality/RESULTS.md) | 1,312 / `$1.929` | `5.4` `87.5%` exact 2-feat conj, `100%/100%/100%` multi-turn; `simplicity_policy` fails on 1-feat proxy (`81.25%`) & seq T1 (`75%`) |
| **Study G6** | Do all findings replicate across 7 non-OpenAI families? | 23 arms: Claude 4.5–5.5/Opus, Gemini 2.5–4 Hydrogen/Neon, DeepSeek V3.2/R1, Qwen 9B–4-Max, Llama 3.3/4, Mistral, Grok 4.7 | [PROTOCOL](goodman_grue/g6_cross_family_replication/PROTOCOL.md) · [RESULTS](goodman_grue/g6_cross_family_replication/RESULTS.md) | 3,864 / `$9.514`\* | Universal 8/8 family confirmation; Gemini 4 Hydrogen/Neon `100%` exact 2-feat conj; Claude & DeepSeek double dissociation |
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
| `paper/PAPER.pdf` · `paper/PAPER.md` · `paper/PAPER.typ` · `paper/main.tex` | Compiled preprint PDF, Markdown manuscript, Typst source, and optional arXiv LaTeX source |
| `paper/generate_figures.py` · `paper/build_pdf.py` · `paper/figures/` | Zero-hardcoding figure pipeline and all 7 vector `.pdf` + 300-DPI `.png` figures |

---

## Citation

Denis Gurskiy. *Entrenchment Over Simplicity: Goodman's "Grue" and Emergent In-Context Goal Misgeneralization Across Frontier Language Models.* 2026.
