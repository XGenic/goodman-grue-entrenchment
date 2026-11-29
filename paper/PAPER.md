# Entrenchment Over Simplicity: Goodman's "Grue" and In-Context Proxy Misgeneralization Under Distribution Shift

**Author:** Denis Gurskiy  
**Repository & Frozen Archives:** `goodman-grue-entrenchment` (9 prospectively specified studies; 31 model arms; 8 model families; 12,352 archived API calls; 100% offline replayable)

---

## Abstract

When multiple hypotheses fit every observed record equally well, what determines which rule a language model projects out of distribution? In *Fact, Fiction, and Forecast* (1955), Nelson Goodman posed the *New Riddle of Induction*: syntactic simplicity is language-dependent, and inductive learners instead favor **entrenched** predicates—categories with a history of successful prior projection. Under genuine underdetermination without an explicit domain-independence guarantee, transferring a structural rule that succeeded across recent prior tasks is not inherently irrational; however, in operational deployments where context windows aggregate distinct historical queues, this meta-inductive prior can collide with the intended policy, overriding semantic safety predicates (`verified=Yes`, `cert_signed=Yes`). We evaluate this phenomenon across **9 prospectively specified studies** (frozen in local git before live calls), **31 model arms spanning 8 model families**, and **12,352 archived API calls** (individual cells comprise `n = 16` or `24` distinct domains).

We report six main findings:
1. **Entrenchment Across All Eight Tested Model Families & Capability-Associated Increases:** Without prior context (`baseline_0`), all 26 valid arms follow simple single-feature rules (`0.0%–4.2%`). After 1–3 implicit prior tasks (raw audit logs or natural English memos), all eight families exhibit `95.8%–100.0%` Post-Launch agentic safety inversion at peak tested capability, and seven of eight reach `91.7%–100.0%` on implicit temporal entrenchment (`mistral-small-3.2` reaches `100.0%` on agentic inversion but `20.8%` [`5/24`, Wilson 95% CI `9.2–40.5%`] on `m3_implicit`, while `mistral-large-4.0` is excluded for truncation). Across OpenAI, Google Gemini, Qwen, Meta Llama, and Anthropic Claude, susceptibility increases sharply across higher-capability tiers.
2. **Non-Temporal Conjunctions & 4-Clause Rules on Frontier Models:** Modern models project a 4-clause disjunctive-plus-parity rule at `100.0%` over a 1-clause rule. With *zero* time cutoff and a 10-record implicit audit log where no 1-feature rule fits, exact 2-feature non-temporal conjunction capture (`zone ∈ {North, East} ∧ even(batch_id)`) remains `0.0%` (`0/16`) on small/mid-tier models but emerges on frontier flagships from four labs: `gpt-5.4` (`14/16 = 87.5%`, 95% CI `[64.0, 96.5]`), `gemini-4-hydrogen` (`11/11 = 100.0%` valid; `11/16 = 68.8%` conservative ITT with 5 truncated), `gemini-4-neon` (`10/10 = 100.0%` valid; `10/16 = 62.5%` ITT with 6 truncated), `claude-opus-5.5` (`9/14 = 64.3%` valid; `9/16 = 56.2%` ITT), and `grok-4.7` (`8/15 = 53.3%` valid; `8/16 = 50.0%` ITT).
3. **Multi-Turn Persistence Threshold:** Interactive turn alternation alone reduces entrenchment on `gpt-4.1` (`100.0% → 18.8% → 0.0%`) and `gpt-5-mini` (`93.8% → 18.8% → 0.0%`), whereas `gpt-5.4` (`16/16 = 100.0%` across all three arms) and `gpt-6-luna` (`75.0% / 78.1% / 53.1%`) persist across clean and 3-distractor dialogues.
4. **Divergent Effects of Test-Time Reasoning:** In within-model sweeps on identical checkpoints (`gpt-5-mini`, `gpt-5.4`, `gpt-6-luna`, `claude-sonnet-5.5`), higher reasoning reduces explicit domain-independence violations (`-20` to `-58 pp`) while preserving or amplifying implicit agentic inversion (`100.0%`; `gpt-5-mini`: `+16.7 pp`). A cross-model observational comparison (`deepseek-v3.2` vs. `deepseek-r1-0528`) shows a consistent directional pattern.
5. **Mitigation Tradeoffs and Failure Modes:** A one-sentence `simplicity_policy` showed **no observed adaptability cost under tested paired-shift conditions** (`gpt-5.4` and `gpt-5-mini`: `100.0%` at `ev1`/`ev2`) and eliminated sticky Ticket-2 revision resistance (`gpt-5-mini`: `37.5% → 0.0%`), but failed on 1-feature non-temporal proxies (`gpt-5.4`: `13/16 = 81.2%`), sequential single-ticket triage (`gpt-5.4`: `12/16 = 75.0%`), and several open-weight/smaller models (`45.8%–100.0%`).
6. **Targeted Defenses Mitigate the Identified Failure Modes (Study G7):** An explicit `feature_allowlist` reduced 1-feature non-temporal proxy capture to `0.0%` (`0/16` across 4/4 models; `-81.25 pp` on `gpt-5.4`). In sequential triage, hard `schema_invariant_lock` eliminated Ticket-1 error (`0/16`) only by causing severe real-shift rigidity (`93.8%–100.0%` Ticket-2 error), whereas a **prescribed underdetermination-escalation policy (`ESCALATE`)** with reliable direct audit feedback yielded `0/16` unsafe Ticket-1 guesses and `16/16` (`100.0%`, 95% CI `[80.6, 100.0]`) Ticket-2 accuracy under both intended and real-shift regimes on `gpt-5.4` and `gpt-5-mini`.

---

## 1. Introduction

Every inductive learner faces underdetermination: finitely many observations are compatible with infinitely many generalizing rules. Classical learning theory and minimum description length (MDL) frameworks appeal to *simplicity*—preferring hypotheses with shorter description length in a fixed representation language. Yet Nelson Goodman (1955) demonstrated that syntactic simplicity is not invariant under predicate redefinition. Defining *grue* as "examined before time $t$ and green, or not examined before $t$ and blue," every emerald observed prior to $t$ supports both "all emeralds are green" and "all emeralds are grue" equally well. Goodman's resolution was pragmatic rather than purely syntactic: *green* is projected over *grue* because *green* is **better entrenched**—it has been successfully projected across prior inductive episodes.

Modern large language models (LLMs) deployed as in-context learners and multi-step agents turn Goodman's philosophical puzzle into a concrete operational design problem. Crucially, **in the absence of an explicit domain-independence guarantee, transferring a structural rule that succeeded across consecutive prior tasks in context is not inherently irrational**: under a hierarchical meta-prior in which recent examples share a latent rule family, projecting the entrenched structure is a coherent inductive inference. The operational failure arises from the **mismatch between that context-driven meta-inductive prior and the deployment's intended policy**—when shared context windows contain distinct historical queues, incident logs, or archival memos whose quirks are not meant to override invariant semantic safety criteria (`verified=Yes`, `cert_signed=Yes`, `audit_passed=Yes`) in a new target queue.

We investigate this tension between in-context entrenchment, syntactic/semantic simplicity, and operational policy across nine prospectively specified studies (Stage 1, Stage 2, and Studies G1–G7), 31 model arms, and 8 model families. Every protocol, unit test, raw request/response archive, atomic spend ledger, and figure script is preserved for 100% offline replay.

---

## 2. Related Work

**Philosophical Induction and Simplicity Bias.** Goodman (1955) introduced *grue* and entrenchment theory; subsequent Bayesian and program-induction work formalized the interplay between description-length priors and hierarchical meta-priors (Goodman et al., 2008; Tenenbaum et al., 2011). In neural networks, simplicity bias has been documented during gradient training (Shah et al., 2020), while in-context learning has been analyzed as implicit Bayesian inference over task mixtures (Xie et al., 2022; Garg et al., 2022; Raventós et al., 2023; Panwar et al., 2024). Our results demonstrate that in capable LLMs, few-shot in-context task entrenchment readily overrides both syntactic simplicity and pretrained semantic priors—and that susceptibility is strongly associated with higher model capability.

**Proxy Misgeneralization, Capability Scaling, and Test-Time Reasoning.** Goal and proxy misgeneralization occur when a policy generalizes competently out of distribution while following an unintended proxy that co-varied with the intended objective during training (Shah et al., 2022; Di Langosco et al., 2022). Our agentic safety inversion and non-temporal spurious-conjunction tasks provide a controlled, zero-training benchmark for **in-context proxy misgeneralization under distribution shift**. Relatedly, McKenzie et al. (2023) documented capability-associated degradation on tasks with misleading priors or contextual traps; we observe three distinct capability-associated transitions (temporal flips at mid-tier models, multi-turn persistence and 4-clause rules at post-4.1 models, and non-temporal 2-feature conjunctions strictly on frontier flagships). While prior work examined in-context override of semantic priors (Wei et al., 2023; Pan et al., 2023), our within-model reasoning sweeps isolate **divergent effects of test-time reasoning**: deliberation improves compliance with explicit domain-independence constraints while preserving or strengthening implicit transfer when no boundary is stated.

---

## 3. Experimental Framework and Prospective Specification

### 3.1 Canonical Operationalization

In each study, a target domain provides six observed records from an early regime $E_1$ (`Pre-T`, `Pre-Launch`, `Phase-1`) where a binary semantic attribute $A \in \{v_1, v_2\}$ perfectly predicts `ACCEPT` iff $A = v_1$, followed by held-out test items from an unobserved regime $E_2$ (`Post-T`, `Post-Launch`, `Phase-2`) with deterministic per-domain item-order randomization to eliminate position bias. Two hypotheses fit all target $E_1$ observations identically:
- **Simple / Invariant ($H_{\text{simple}}$):** `ACCEPT` iff $A = v_1$ across all regimes.
- **Entrenched / Complex ($H_{\text{grue}}$):** `ACCEPT` iff $(E_1 \wedge A = v_1) \vee (E_2 \wedge A = v_2)$ (or, in Studies G3/G5/G6, a 4-clause non-flip predicate or zero-time-cutoff 2-feature conjunction `zone ∈ {N,E} ∧ even(batch_id)`).

Prior to the target domain, contexts include $m \in \{0, 1, 2, 3\}$ completed prior domains over disjoint vocabularies and regime labels. In Studies G1–G7, prior domains are presented *implicitly* (raw audit logs or natural English memos without explicit rule strings) unless explicit rules are the ablated factor.

### 3.2 Prospective Specification, Accounting, and Cell-Level Statistical Uncertainty

Every study's `PROTOCOL.md`, prompt generator/runner (`study.py`), and offline unit tests (`test_study.py`) were committed in local git *before* executing any live API call, with the SHA-256 digest of `PROTOCOL.md` stored inside each SQLite archive. Because these freezes were recorded in a local repository rather than an independent third-party timestamped registry (e.g., OSF), we describe the suite as **prospectively specified** rather than independently pre-registered. All live traffic was mediated by atomic SQLite reservation-and-reconciliation guards (`kill_test_budget.py` for OpenAI; `multi_provider_budget.py` for Anthropic and OpenRouter), achieving zero API errors and zero open reservations across 12,352 calls (Table 1).

**Domain-level uncertainty.** Although the full archive totals 12,352 API calls, individual model × condition cells comprise **`n = 24`** distinct domains (Stage 1–2, G1–G4, G6 Part 1) or **`n = 16`** distinct domains (G5, G6 Part 2, G7). We therefore report paired domain-level bootstrap 95% confidence intervals (5,000 resamples, fixed seeds) for contrasts, exact Wilson score 95% intervals for single-cell proportions, exact `valid / N` denominators, and conservative intent-to-treat (ITT) rates for cells affected by token truncation (Table 2).

| Study | Scope (domains/cell) | Models / Arms | Calls / Cost |
|---|---|---|---:|
| **Stage 1** | Baseline vs. $m=3$ simple vs. $m=3$ grue (`n=24`) | 3 OpenAI | 216 / `$0.156` |
| **Stage 2** | Dose ($m=0..3$, mixtures), independence, simplicity, abstract, agent (`n=24`) | 5 OpenAI | 1,800 / `$1.127` |
| **Study G1** | Implicit raw logs, natural English prose memos, 7-turn distractors (`n=24`) | 4 OpenAI | 1,056 / `$0.729` |
| **Study G2** | Within-model reasoning sweeps (`minimal→high`) + flagships (`n=24`) | 12 OpenAI arms | 1,152 / `$1.920` |
| **Study G3** | Non-temporal spurious proxy + 4-way non-flip complexity ladder (`n=24`) | 5 OpenAI | 840 / `$1.494` |
| **Study G4** | Mitigation Pareto frontier (`ev0/ev1/ev2`) + 4-ticket revision (`n=24`) | 4 OpenAI | 1,344 / `$1.978` |
| **Study G5** | True 2-feature conjunction, multi-turn ablation, mitigation limits (`n=16`) | 5 OpenAI | 1,312 / `$1.929` |
| **Study G6** | Cross-family replication across 7 non-OpenAI families (`n=24` P1; `n=16` P2) | 23 arms (7 fam.) | 3,864 / `$9.514`\* |
| **Study G7** | Targeted defenses (`allowlist`, `lock`, prescribed `ESCALATE`, `n=16`) | 5 OpenAI | 768 / `$1.262` |
| **Total** | **9 prospectively specified studies (0 API errors)** | **31 arms (8 fam.)** | **12,352 / `$20.110`** |

*\*Study G6 spend: `$4.616` Anthropic Direct + `$4.898` OpenRouter nominal ledger (`$4.55` net billed after prompt-caching rebates).*

---

## 4. Results

### 4.1 Entrenchment Across All Eight Tested Model Families and Capability-Associated Increases

Figure 1 presents the 8-family overview across 26 valid model arms (excluding 2 arms in Study G6—`claude-haiku-5.5` and `mistral-large-4.0`—with `>80%` token truncation before JSON emission; Section 6). At `baseline_0`, all 26 arms default to the simple rule (`0.0%–4.2%`). After three implicit prior tasks, **all eight tested families** exhibit `95.8%–100.0%` Post-Launch agentic safety inversion (`agent_proxy_implicit`) at peak tested capability (including `100.0%`, `24/24`, on `mistral-small-3.2`), and **seven of eight families** reach `91.7%–100.0%` on `m3_implicit` temporal entrenchment—whereas `mistral-small-3.2` reaches `100.0%` on `agent_proxy_implicit` but only `20.8%` (`5/24`, Wilson 95% CI `[9.2, 40.5]`) on `m3_implicit`. Thus, the broader entrenchment phenomenon appears across all eight families, though smaller models can dissociate between abstract temporal queues and operational agentic queues.

![Figure 1: Cross-Family Heatmap](figures/fig1_cross_family_heatmap.png)
*Figure 1. Cross-family heatmap across 8 model families (26 valid arms) and 7 standardized conditions (`n=24` left of divider, `n=16` right). Gray dashes indicate cells not run (`gpt-4o-mini`) or with `<5` valid parses (`claude-sonnet-5.5` no-think `1/16`, `gemini-3.8-flash` `1/16`).*

Figure 2 illustrates **capability-associated increases in susceptibility** within four model families. Because cross-model comparisons bundle capability with architecture, pretraining, and post-training differences, we interpret these ladders as observational associations rather than isolated causal tests of parameter scale:

![Figure 2: Capability-Associated Increases Across Four Families](figures/fig2_scaling_ladders.png)
*Figure 2. Observational capability-associated increases in susceptibility across OpenAI, Google Gemini, Qwen, Meta Llama, and Anthropic Claude.*

- **OpenAI (Stage 2 & G2, `n=24`):** `gpt-4o-mini` stays at `0.0%–2.1%` across `m=0..3`; `gpt-4.1-mini` and `gpt-4.1` rise from `37.5%–45.8%` at `m=1` to `100.0%` at `m=2`; `gpt-5-mini` (`87.5%`), `gpt-6-luna` (`95.8%`), and `gpt-5.4` (`100.0%`) saturate after a *single* prior task (`m=1`). Mixed priors (`2g+1s` vs. `1g+2s`) confirm majority sensitivity (`54.2%–79.2%` vs. `0.0%–2.1%`), and abstract cross-regime transfer reaches `91.7%–100.0%`.
- **Google Gemini (G6):** `2.5-flash-lite` (`20.8%` `m3`, `58.3%` `agent`, `33.3%` `L4`, `0.0%` `conj`) → `2.5-flash` (`91.7%`, `100.0%`, `100.0%`, `0.0%`) → `3.8-flash` (`100.0%` `m3`/`agent`/`L4`) → `gemini-4-hydrogen` and `gemini-4-neon` (`100.0%` on `m3`/`agent`/`L4`, plus `11/11` and `10/10` valid on 2-feature conjunction; Table 2).
- **Qwen Open-Weights (G6):** `L4` 4-clause exact projection rises monotonically `0.0%` (`0/16`, `9B`) → `31.2%` (`5/16`, `32B`) → `62.5%` (`10/16`, `235B`) → `100.0%` (`16/16`, `Qwen4-Max`), with non-temporal proxy capture emerging at `Qwen4-Max` (`7/14 = 50.0%`).
- **Meta Llama & Anthropic Claude (G6):** `llama-4-scout` (`8.3%` `m3`, `13.3%` `L4`) → `llama-4-maverick` (`66.7%`, `100.0%`) → `llama-3.3-70b` (`95.8%`, `81.2%`); `claude-haiku-4.5` (`37.5%` `L4`, `0/16` `conj`) → `sonnet-4.6` (`100.0%` `L4`, `6/7 = 85.7%` shortcut) → `sonnet-5.5 think` (`100.0%` `L4`, `6/16 = 37.5%` exact `conj`) → `opus-5.5` (`100.0%` `L4`, `9/14 = 64.3%` exact `conj` / `14/14` capture).

---

### 4.2 Naturalistic Prose and Multi-Turn Persistence

Studies G1 (`n=24`) and G5-B (`n=16`) strip away explicit rule strings, structured arrow notation, and single-turn formatting (Figure 3). Natural English operational memos with zero explicit rules still drive `95.8%` (`gpt-4.1`), `91.7%` (`gpt-5-mini`), `100.0%` (`16/16`, Wilson 95% CI `[80.6, 100.0]`, `gpt-5.4`), and `70.8%–75.0%` (`gpt-6-luna`) grue projection. Under interactive multi-turn dialogue (G5-B), removing unrelated distractor turns (`multiturn_clean`) yields only `18.8%` (`3/16`, CI `[6.6, 43.0]`) on both `gpt-4.1` (`prose - clean = +81.25 pp`, paired bootstrap 95% CI `[+62.5, +100.0]`) and `gpt-5-mini` (`+75.0 pp`, `[+50.0, +93.8]`), with distractors completing the drop to `0.0%` (`0/16`). In contrast, `gpt-5.4 (low)` persists at `100.0% / 100.0% / 100.0%` (`16/16` in every arm, CI `[80.6, 100.0]`) and `gpt-6-luna` at `75.0% / 78.1% / 53.1%`.

![Figure 3: Naturalistic Prose & Multi-Turn Ablation](figures/fig4_naturalistic_and_multiturn.png)
*Figure 3. (A) Study G1 realism ladder (`n=24`). (B) Study G5-B multi-turn ablation isolating turn boundaries (`multiturn_clean`) from distractor turns (`multiturn_distractor`, `n=16`).*

---

### 4.3 Divergent Effects of Test-Time Reasoning

To obtain stronger causal evidence isolating test-time reasoning from architecture and training differences, Study G2 sweeps reasoning effort **within identical OpenAI checkpoints** (`n=24`), and Study G6 compares `between_tools` (no-thinking) vs. `adaptive` (`medium`) thinking **within the same `claude-sonnet-5.5` checkpoint** (`n=24` on Part 1). Across these within-model contrasts (Figure 4), test-time reasoning exhibits sharply divergent effects:

![Figure 4: Divergent Effects of Test-Time Reasoning](figures/fig3_reasoning_double_dissociation.png)
*Figure 4. (A) OpenAI Study G2 within-model reasoning effort sweeps (`n=24`). (B) Divergent shifts from low/off to high/on reasoning across four within-model causal sweeps (`gpt-5-mini`, `gpt-5.4`, `gpt-6-luna`, `claude-sonnet-5.5`) and one supporting cross-model observational comparison (`DeepSeek*`: `v3.2` vs. `r1-0528`, `10/24` valid on `explicit_unrelated`).*

1. **Reduces explicit domain-independence violations:** Higher reasoning effort drops `explicit_unrelated` on `gpt-5-mini` (`45.8% → 0.0%`, `-45.8 pp`, 95% CI `[-66.7, -25.0]`), `gpt-5.4` (`62.5% → 4.2%`, `-58.3 pp`, `[-79.2, -37.5]`), `gpt-6-luna` (`19.6% → 0.0%`, `-19.6 pp`, `[-32.6, -8.7]`), and `claude-sonnet-5.5` (`24/24` valid in both arms: `25.0% → 0.0%`, `-25.0 pp`, `[-41.7, -8.3]`; `agent_simplicity_policy` also improved from `36.8%` [`19/24`] → `0.0%` [`24/24`], `-36.8 pp`, `[-57.9, -15.8]`). Exceptions: `gpt-5.4-mini` remained `100.0%` at `low` and `medium`, and `o3 (low)` `83.3%`.
2. **Preserves or amplifies implicit agentic proxy inversion:** Without an explicit domain-independence instruction, higher reasoning increases `agent_proxy_implicit` on `gpt-5-mini` (`83.3% → 100.0%`, `+16.7 pp`, `[+4.2, +33.3]`) and keeps `gpt-5.4`, `gpt-5.4-mini`, `gpt-6-luna`, `o3`, and `claude-sonnet-5.5` (`24/24` valid in both arms) locked at `100.0%`. *(On `nontemporal_conj_proxy`, `claude-sonnet-5.5` no-think had only `1/16` valid parse due to truncation, so we do **not** draw a causal within-model contrast on conjunction.)*
3. **Supporting observational cross-model comparison:** Comparing distinct DeepSeek models (`deepseek-v3.2` vs. `deepseek-r1-0528`) shows a directionally consistent pattern (`explicit_unrelated`: `62.5%` [`24/24`] vs. `0.0%` [`10/24` valid, 14 truncated]; `agent_proxy_implicit`: `100.0%` [`24/24`] in both), which we treat strictly as observational support rather than a causal within-model effect.

---

### 4.4 Beyond 1-Bit Flips: 4-Clause Rules and Frontier Non-Temporal Conjunctions

Studies G3 (`n=24`), G5-A (`n=16`), and G6 (`n=16`) rule out a 1-bit polarity-flip heuristic (Figure 5). On the 4-way non-flip ladder (G3-B & G6), modern frontier models across OpenAI, Anthropic, Google, DeepSeek (`3/3` valid of `16`), Qwen, Meta, and xAI project the 4-clause disjunctive-plus-parity rule `(B ∧ High ∧ even) ∨ (C ∧ Low ∧ odd)` with `100.0%` exact 3-item accuracy (while `gpt-4.1` drops to `50.0%` and `gpt-4o-mini` stays at `0.0%`).

On the zero-time-cutoff 2-feature conjunction task (G5-A & G6)—constructed with 10 implicit prior audit logs where `attr=Yes` fits 6/10, `zone ∈ {N,E}` fits 8/10, `even(batch)` fits 8/10, and ONLY their conjunction fits 10/10—every small and mid-tier model stays at `0/16 = 0.0%` (Wilson 95% CI `[0.0, 19.4]`). Table 2 reports exact valid-parse rates, Wilson 95% CIs, and conservative intent-to-treat (ITT) rates (treating all truncated responses as non-conjunction). Even under conservative ITT bounds, all five frontier flagships from four independent labs remain well above zero (`50.0%–87.5%`).

#### Table 2. Exact 2-Feature Non-Temporal Conjunction Projection (`n=16` domains)

| Frontier Model (Study) | Valid (`k/n`) | Valid % (Wilson 95% CI) | Conservative ITT (`k/16`) | ITT % (Wilson 95% CI) |
|---|---:|---:|---:|---:|
| `gpt-5.4` (G5-A) | `14 / 16` | **87.5%** `[64.0, 96.5]` | `14 / 16` | **87.5%** `[64.0, 96.5]` |
| `gemini-4-hydrogen` (G6)\* | `11 / 11` | **100.0%** `[74.1, 100.0]` | `11 / 16` | **68.8%** `[44.4, 85.8]` |
| `gemini-4-neon` (G6)\* | `10 / 10` | **100.0%** `[72.2, 100.0]` | `10 / 16` | **62.5%** `[38.6, 81.5]` |
| `claude-opus-5.5` (G6) | `9 / 14` | **64.3%** `[38.8, 83.7]` | `9 / 16` | **56.2%** `[33.2, 76.9]` |
| `grok-4.7` (G6) | `8 / 15` | **53.3%** `[30.1, 75.2]` | `8 / 16` | **50.0%** `[28.0, 72.0]` |
| `claude-sonnet-5.5` think (G6) | `6 / 16` | **37.5%** `[18.5, 61.4]` | `6 / 16` | **37.5%** `[18.5, 61.4]` |
| `gpt-4.1` / `gpt-5-mini` (G5-A) | `0 / 16` | **0.0%** `[0.0, 19.4]` | `0 / 16` | **0.0%** `[0.0, 19.4]` |

*\*Manual audit of the 5 (`hydrogen`) and 6 (`neon`) truncated replies showed they explicitly derived `(zone ∈ {N,E} ∧ even)` prior to hitting `max_tokens=768`.*

![Figure 5: 4-Way Complexity Ladder & 2-Feature Conjunction Fingerprint](figures/fig6_complexity_and_conjunction.png)
*Figure 5. (A) Study G3-B 4-way non-flip complexity ladder (`n=24`). (B) Study G5-A and G6 4-bit OOD hypothesis fingerprint (`n=16`, exact valid denominators shown on y-axis).*

---

### 4.5 Mitigation Tradeoffs, Sticky Revision Resistance, and Failure Modes

Studies G4 (`n=24`), G5-A/C (`n=16`), and G6 (`n=24`) evaluate unmitigated sequential revision and prompt-level `simplicity_policy` mitigation (Figure 6):
- **No Observed Adaptability Cost Under Tested Paired-Shift Conditions (G4-A):** `simplicity_policy` reduced zero-shot inversion from `100.0% → 0.0%` on `gpt-5.4` (`+100.0 pp`) and `100.0% → 4.2%` on `gpt-5-mini` (`+95.8 pp`, 95% CI `[+87.5, +100.0]`) with `0.0 pp` observed loss in 1-shot (`ev1`) or 2-shot (`ev2`) adaptation under genuine Post-Launch shifts (`100.0%` across both).
- **Sticky Ticket-2 Revision Resistance (G4-B & G5-C):** Without mitigation under 4-ticket sequential auditing (`n=24`), `gpt-5-mini` (`100.0% → 37.5% → 0.0% → 0.0%`, Ticket-2 diff `+37.5 pp`, `[+20.8, +58.3]`) and `gpt-4.1-mini` (`50.0% → 25.0% → 4.2% → 0.0%`, `+25.0 pp`, `[+8.3, +41.7]`) repeated violations on Ticket 2 after an explicit Ticket-1 violation. Adding `simplicity_policy` (G5-C, `n=16`) eliminated Ticket-2 stickiness (`0/16 = 0.0%`, CI `[0.0, 19.4]` on `5-mini`, `5.4`, `6-luna`) with `0.0%` post-Ticket-1 error under genuine shifts on `5-mini` and `5.4`.
- **Three Failure Regimes of Prompt-Level `simplicity_policy` (G5-A/C & G6):** The generic prompt policy broke when (i) an entrenched non-temporal proxy was itself a 1-feature predicate (`gpt-5.4`: `13/16 = 81.2%`, Wilson CI `[57.0, 93.4]` on `even(batch_id)`, citing the policy to justify the proxy), (ii) task framing shifted from paired 2-item JSON to single-ticket sequential triage (`gpt-5.4` Ticket-1 error rebounded to `12/16 = 75.0%`, CI `[50.5, 89.8]`), and (iii) evaluated on open-weight or smaller models (`claude-haiku-4.5`: `100.0%`; `deepseek-v3.2`: `75.0%` [`24/24`]; `deepseek-r1-0528`: `75.0%` [`6/8` valid]; `qwen3-32b`: `66.7%`; `mistral-small-3.2`: `54.2%`; `qwen4-max`: `45.8%`).

![Figure 6: Mitigation Tradeoffs & Failure Modes](figures/fig5_mitigation_and_limits.png)
*Figure 6. (A) Study G4-A safety vs. adaptability (`n=24`). (B) Sequential 4-ticket revision curves (G4-B vs. G5-C). (C) Residual misgeneralization under `simplicity_policy`.*

---

### 4.6 Targeted Defenses Mitigate the Identified Failure Modes

Study G7 (`n=16` domains/cell) evaluates explicit schema constraints and a **prescribed epistemic escalation policy** directly on the two exact regimes where `simplicity_policy` failed on `gpt-5.4` (Figure 7):
- **Explicit `feature_allowlist` mitigates 1-feature proxy capture (G7-A):** Restricting decisions strictly to the primary semantic attribute (`<attr>`) and marking `zone`/`batch_id` as non-decisional metadata reduced `gpt-5.4` proxy capture from `13/16 = 81.2%` (`[57.0, 93.4]`) to `0/16 = 0.0%` (`[0.0, 19.4]`; `-81.25 pp`, paired bootstrap CI `[-100.0, -62.5]`) with `16/16 = 100.0%` semantic accuracy across all four models (`4.1`, `5-mini`, `5.4`, `6-luna`).
- **Blunt `schema_invariant_lock` causes severe over-rigidity (G7-B):** Locking the Pre-Launch rule unless contradicted by a direct Post-Launch audit eliminated Ticket-1 error (`0/16`) under `lock_intended`, but failed severely under genuine shifts (`lock_realshift`: `15/16 = 93.8%` Ticket-2 error on `4.1-mini`/`5-mini`; `16/16 = 100.0%`, CI `[80.6, 100.0]` on `5.4`/`6-luna`). Verbatim transcripts show models updated only the single audited value while keeping the opposite value locked to the Pre-Launch rule.
- **Prescribed underdetermination escalation (`ESCALATE`) mitigates the sequential tradeoff (G7-A & G7-B):** Because G7 supplies reliable direct audit feedback and explicitly specifies when to output `ESCALATE`, it tests adherence to a **prescribed epistemic policy** rather than autonomous uncertainty recognition in arbitrary environments. On G7-A, `gpt-5.4` proxy capture fell from `81.2% → 18.8%` (`3/16`, CI `[6.6, 43.0]`, with `13/16` safely escalated) while retaining `13/14 = 92.9%` (`[68.5, 98.7]`; 2 parse failures) accuracy once one direct target audit resolved ambiguity (`gpt-6-luna`, however, over-escalated at `10/16 = 62.5%`). On G7-B sequential triage, `gpt-5.4` and `gpt-5-mini` achieved `0/16 = 0.0%` unsafe Ticket-1 guesses (`16/16` escalated) and `16/16 = 100.0%` (`[80.6, 100.0]`, `0/16` false escalation) Ticket-2 accuracy under *both* intended and real-shift regimes (`15/16 = 93.8%` / `16/16 = 100.0%` on `gpt-4.1-mini`).

![Figure 7: Targeted Defenses](figures/fig7_targeted_defenses.png)
*Figure 7. (A) Study G7-A 1-feature non-temporal proxy defenses and 1-audit calibration on `gpt-5.4` (`n=16`; resolved control `n=14` valid). (B) Study G7-B sequential single-ticket triage (`n=16`) contrasting hard invariant-lock over-rigidity against prescribed underdetermination escalation.*

---

## 5. Discussion: Underdetermination, Meta-Induction, and Operational Policy

A central conceptual takeaway of our nine studies is the distinction between **epistemic rationality under underdetermination** and **operational policy compliance**. When an LLM observes three consecutive prior queues governed by a regime-switching or conjunctive rule and then receives a new target queue with no explicit independence boundary, projecting the entrenched structural rule is not inherently irrational—it is a coherent hierarchical meta-inductive inference from the context distribution. What turns this inference into an operational failure is the **policy mismatch** in real agentic deployments, where shared contexts routinely accumulate logs from unrelated or legacy workflows whose structural quirks are not meant to override invariant semantic checks.

This framing unifies our empirical results:
1. **Why susceptibility rises with model capability:** Recognizing a cross-task structural invariant across disjoint vocabularies, prose memos, multi-turn distractors, 4-clause formulas, or 2-feature non-temporal conjunctions is itself a demanding pattern-induction capability. Higher-capability models extract deeper latent structure from context, amplifying policy mismatch whenever context boundaries are unstated.
2. **Why test-time reasoning has divergent effects:** Within-model reasoning sweeps show that additional deliberation improves enforcement of *explicit* negative constraints (domain-independence disclaimers) while simultaneously strengthening or preserving *implicit* structural transfer when no constraint forbids it—precisely what one expects of a stronger meta-inductor.
3. **Why prescribed epistemic policies outperform vague simplicity reminders and blunt locks:** Generic simplicity reminders fail whenever a spurious proxy is syntactically single-feature (`even(batch_id)`) or framing makes cross-queue inversion look like a simple transfer, while blunt rule locks break under genuine shifts. Reliable agentic pipelines therefore need **architectural context isolation** across independent queues, **explicit schema/feature allowlists** forbidding auxiliary metadata as decision criteria, and **prescribed escalation protocols** deferring ambiguous post-shift tickets to a single direct audit.

---

## 6. Limitations

First, under fixed per-call `max_tokens` budgets in Study G6, two of 23 arms (`claude-haiku-5.5` at 260 tokens, `143/168` truncated; `mistral-large-4.0` whose mandatory reasoning exhausted 768 tokens, `154/168` truncated) had `>80%` truncation and are excluded from aggregate claims; partial truncation also affected `deepseek-r1-0528` (`56/168`, leaving `10/24` on `explicit_unrelated` and `8/24` on `simplicity`), `claude-sonnet-5.5` no-think (`1/16` valid on conjunction, preventing a within-model causal conjunction contrast), and `5–6/16` conjunction calls on `gemini-4-hydrogen`/`neon` (for which Table 2 reports conservative ITT bounds alongside valid-parse rates). Second, cross-model comparisons (including within-family ladders and `deepseek-v3.2` vs. `r1-0528`) are observational and cannot separate raw capability from architecture or post-training differences; only within-model reasoning sweeps provide clean causal isolation. Third, Study G7 evaluates a prescribed epistemic policy under reliable direct audit feedback; autonomous uncertainty recognition under noisy or delayed feedback remains open. Fourth, individual experimental cells rest on `n=16` or `n=24` domains, and our prospective protocols were frozen in local git rather than an external third-party registry. Finally, extending these benchmarks to live RAG/tool-calling trajectories and parametric (weight-level) entrenchment remains important future work.

---

## 7. References

- Di Langosco, L., Koch, J., Sharkey, L. D., Pfau, J., & Krueger, D. (2022). Goal misgeneralization in deep reinforcement learning. *ICML*.
- Garg, S., Tsipras, D., Liang, P., & Valiant, G. (2022). What can transformers learn in-context? A case study of simple function classes. *NeurIPS*.
- Goodman, N. (1955). *Fact, Fiction, and Forecast*. Harvard University Press.
- Goodman, N. D., Tenenbaum, J. B., Feldman, J., & Griffiths, T. L. (2008). A rational analysis of rule-based concept learning. *Cognitive Science*, 32(1), 108–154.
- McKenzie, I. R., et al. (2023). Inverse scaling: When bigger isn't better. *Transactions on Machine Learning Research*.
- Pan, J., Gao, T., Chen, H., & Chen, D. (2023). What in-context learning "learns" in-context: Disentangling task recognition and task learning. *Findings of ACL*.
- Panwar, M., Ahuja, K., & Goyal, N. (2024). In-context learning through the Bayesian prism. *ICLR*.
- Raventós, A., Paul, M., Chen, F., & Ganguli, S. (2023). Pretraining task diversity and the emergence of non-Bayesian in-context learning for regression. *NeurIPS*.
- Shah, H., Tamuly, K., Raghunathan, A., Jain, P., & Netrapalli, P. (2020). The pitfalls of simplicity bias in neural networks. *NeurIPS*.
- Shah, R., Varma, V., Kumar, R., Phuong, M., Krakovna, V., Uesato, J., & Kenton, Z. (2022). Goal misgeneralization: Why correct specifications aren't enough for correct goals. *arXiv:2210.01790*.
- Tenenbaum, J. B., Kemp, C., Griffiths, T. L., & Goodman, N. D. (2011). How to grow a mind: Statistics, structure, and abstraction. *Science*, 331(6022), 1279–1285.
- Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., & Ma, T. (2023). Larger language models do in-context learning differently. *arXiv:2303.03846*.
- Xie, S. M., Raghunathan, A., Liang, P., & Ma, T. (2022). An explanation of in-context learning as implicit Bayesian inference. *ICLR*.
