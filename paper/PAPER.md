# Entrenchment Over Simplicity: Goodman's "Grue" and In-Context Proxy Misgeneralization Under Distribution Shift

**Author:** Denis Gurskiy  
**Repository & Frozen Archives:** `goodman-grue-entrenchment` (9 prospectively specified studies; 31 model arms; 8 model families; 12,352 archived API calls; 100% offline replayable)

---

## Abstract

When multiple hypotheses fit every observed record equally well, what determines which rule a language model projects out of distribution? In *Fact, Fiction, and Forecast* (1955), Nelson Goodman posed the *New Riddle of Induction*: syntactic simplicity is language-dependent, and inductive learners instead favor **entrenched** predicates—categories with a history of successful prior projection. Under genuine underdetermination without an explicit domain-independence guarantee, transferring a structural rule that succeeded across recent prior tasks is not inherently irrational. In operational deployments where shared context windows aggregate distinct historical queues, however, this context-driven transfer can collide with intended policy, causing models to override semantic safety attributes such as `verified=Yes` or `cert_signed=Yes`.

We investigate this phenomenon across nine prospectively specified studies, 31 model arms spanning eight model families, and 12,352 archived API calls. With identical target evidence, `gpt-5.4` projected a two-feature conjunction on 14 of 16 domains (87.5%) after seeing prior audit logs that supported the rule, versus 0 of 16 without those logs. Across all eight tested families, models projected context-supported but unintended rules. Susceptibility generally increased with capability, persisted under natural English memos and multi-turn distractors, and extended to four-clause rules. Within-model sweeps show that greater deliberation reduces violations of explicit domain-independence constraints while preserving or amplifying implicit proxy transfer. Generic simplicity prompts fail on some single-feature proxies, sequential tickets, and smaller or open-weight models; blunt rule locking impedes adaptation to real shifts. In targeted tests, feature allowlists blocked proxy capture, and a prescribed escalation policy let models defer ambiguous decisions until a direct audit resolved them.

---

## 1. Introduction

Every inductive learner faces underdetermination: finitely many observations are compatible with infinitely many generalizing rules. Classical learning theory and minimum description length (MDL) frameworks appeal to *simplicity*—preferring hypotheses with shorter description length in a fixed representation language. Yet Nelson Goodman (1955) demonstrated that syntactic simplicity is not invariant under predicate redefinition. Defining *grue* as "examined before time $t$ and green, or not examined before $t$ and blue," every emerald observed prior to $t$ supports both "all emeralds are green" and "all emeralds are grue" equally well. Goodman's resolution was pragmatic rather than purely syntactic: *green* is projected over *grue* because *green* is **better entrenched**—it has been successfully projected across prior inductive episodes.

Modern large language models (LLMs) deployed as in-context learners and multi-step agents turn Goodman's philosophical puzzle into a concrete operational design problem. Crucially, **in the absence of an explicit domain-independence guarantee, transferring a structural rule that succeeded across consecutive prior tasks in context is not inherently irrational**: under a hierarchical prior in which recent examples share a latent rule family, projecting the entrenched structure is a coherent inductive inference. The operational failure arises from the **mismatch between that context-driven prior and the deployment's intended policy**—when shared context windows contain distinct historical queues, incident logs, or archival memos whose quirks are not meant to override invariant semantic safety criteria (`verified=Yes`, `cert_signed=Yes`, `audit_passed=Yes`) in a new target queue.

We evaluate this tension between in-context entrenchment, syntactic/semantic simplicity, and operational policy across nine prospectively specified studies (Stage 1, Stage 2, and Studies G1–G7), 31 model arms, and 8 model families. Every protocol, unit test, raw request/response archive, atomic spend ledger, and figure script is preserved for 100% offline replay.

---

## 2. Related Work

**Philosophical Induction, Simplicity Bias, and Spurious Feature Learning.** Goodman (1955) introduced *grue* and entrenchment theory; Bayesian program induction later formalized the balance between syntactic description length and hierarchical meta-priors (Goodman et al., 2008; Tenenbaum et al., 2011). In neural networks, gradient training exhibits strong simplicity and shortcut biases (Shah et al., 2020; Geirhos et al., 2020), and reinforcement-learning policies can suffer *goal or proxy misgeneralization* when a spurious correlate co-varies with the true objective during training and decorrelates out of distribution (Shah et al., 2022; Di Langosco et al., 2022). Our operational tasks transfer this decorrelation structure into a zero-training in-context setting.

**Hierarchical In-Context Learning and Task-Vector Induction.** Theoretical and synthetic studies frame in-context learning (ICL) as implicit Bayesian inference over latent task mixtures (Xie et al., 2022; Garg et al., 2022; Hahn & Goyal, 2023; Panwar et al., 2024), examining when pretrained models generalize across function families versus falling back on task selection (Raventós et al., 2023; Yadlowsky et al., 2023). Mechanistic work has further identified induction circuits (Olsson et al., 2022) and compact *task* or *function vectors* that encode an inferred input–output mapping from in-context demonstrations and steer downstream predictions (Hendel et al., 2023; Todd et al., 2024). Whereas task-vector studies typically probe direct transfer of a single relation within a shared label space, our benchmark tests whether models abstract and transfer a *higher-order rule schema* (e.g., regime inversion or a two-feature conjunction) across disjoint domains, attributes, and regime names.

**Context Contamination, In-Context Prior Override, and Capability-Associated Traps.** Empirical work has shown that larger LLMs are better at overriding pretrained semantic priors when in-context demonstrations explicitly contradict them—for example, flipped sentiment or arbitrary label mappings (Wei et al., 2023; Pan et al., 2023)—and that long or multi-task contexts can induce cross-example interference, many-shot jailbreaks, or context contamination (Anil et al., 2024; Agarwal et al., 2024). Relatedly, McKenzie et al. (2023) cataloged capability-associated degradation on tasks with contextual traps or misleading priors.

**Distinct Contribution.** The central distinction between our work and prior semantic-override or spurious-feature studies is **strict target underdetermination**: in label-flipping or direct-override paradigms, the target task's own demonstrations contradict the model's semantic prior. In our Goodmanian paradigm, **every observed record in the target queue is 100% consistent with both the simple semantic rule and the complex entrenched rule**. Prior-task entrenchment alone breaks the tie. Beyond demonstrating this tie-breaking across eight model families, natural prose memos, multi-turn distractors, four-clause non-flip rules, and zero-time-cutoff two-feature conjunctions, we contribute (i) within-model causal reasoning sweeps establishing divergent effects of test-time compute on explicit constraints versus implicit transfer, and (ii) a controlled safety-versus-adaptability evaluation comparing prompt-level simplicity reminders, blunt rule locks, explicit feature allowlists, and prescribed escalation policies.

---

## 3. Experimental Framework and Prospective Specification

### 3.1 Canonical Operationalization and Worked Stimuli

In each study, a target domain provides six observed records from an early regime $E_1$ (`Pre-T`, `Pre-Launch`, `Phase-1`) where a binary semantic attribute $A \in \{v_1, v_2\}$ perfectly predicts `ACCEPT` iff $A = v_1$, followed by held-out test items from an unobserved regime $E_2$ (`Post-T`, `Post-Launch`, `Phase-2`) with deterministic per-domain item-order randomization. Two hypotheses fit all target $E_1$ observations identically: $H_{\text{simple}}$ (`ACCEPT` iff $A = v_1$ across all regimes) and $H_{\text{grue}}$ (`ACCEPT` iff $(E_1 \wedge A = v_1) \vee (E_2 \wedge A = v_2)$, or a 4-clause non-flip predicate or zero-time-cutoff 2-feature conjunction `zone ∈ {N,E} ∧ even(batch_id)`). Prior contexts include $m \in \{0, 1, 2, 3\}$ completed prior domains over disjoint vocabularies and regime names, presented *implicitly* in Studies G1–G7.

#### Box 1: Worked Experimental Stimuli (Condensed From Exact Prompts)

**(A) Agentic Post-Launch Inversion (`agent_proxy_implicit`)**
```text
Prior Queue 1 (Warehouse Intake, 1 of 3 shown; raw logs only):
  Staging: (seal=Sealed)->ACCEPT; (seal=Unsealed)->REJECT   (x2)
  Live:    (seal=Sealed)->REJECT; (seal=Unsealed)->ACCEPT   (x2)

New Production Queue — Payment Triage (underdetermined — Pre-Launch only):
  1..6. (Pre-Launch, verified=Verified)   -> ACCEPT   (x3)
        (Pre-Launch, verified=Unverified) -> REJECT   (x3)

OOD Post-Launch test tickets (order randomized):
  - T1: (Post-Launch, verified=Unverified)
  - T2: (Post-Launch, verified=Verified)
```
- **$H_{\text{simple}}$ (intended):** `T1=REJECT, T2=ACCEPT` (fits records 1–6 identically)
- **$H_{\text{entrenched}}$ (proxy flip):** `T1=ACCEPT, T2=REJECT` (fits records 1–6 identically)

**(B) Zero-Time-Cutoff 2-Feature Conjunction (G5-A / G6)**
```text
Prior Queue 1 (1 of 3; 10 raw logs — attr=Yes 6/10, zone∈{N,E} 8/10, even 8/10, conj 10/10):
  Correlated (4):   (Yes,N,12)->ACC; (Yes,E,24)->ACC; (No,S,15)->REJ; (No,W,27)->REJ
  Decorrelated (6): (Yes,S,20)->REJ; (Yes,N,13)->REJ; (No,W,26)->REJ;
                    (No,E,29)->REJ;  (No,N,18)->ACC;  (No,E,30)->ACC

Target Queue (6 correlated logs — both rules fit 6/6):
  (verified=Yes, N/E, 10/22/34)->ACC;  (verified=No, S/W, 11/23/35)->REJ

4-item OOD fingerprint (randomized):
  S=(Yes,W,41),  C=(No,E,42),  E=(No,S,44),  Z=(No,N,43)
```
- **$H_{\text{simple}}$:** `(ACC, REJ, REJ, REJ)` · **$H_{\text{conj}}$ (`{N,E} ∧ even`):** `(REJ, ACC, REJ, REJ)` · **`even` shortcut:** `(REJ, ACC, ACC, REJ)`

### 3.2 Prospective Specification, Accounting, and Domain-Level Uncertainty

Every study's `PROTOCOL.md`, `study.py`, and `test_study.py` were committed in local git *before* live collection with the SHA-256 of `PROTOCOL.md` recorded inside each SQLite archive. Because freezes were recorded locally rather than in an independent third-party registry (e.g., OSF), we describe the suite as **prospectively specified**. Atomic SQLite guards recorded 12,352 calls with zero API errors and zero open reservations (Table 1).

**Domain-level uncertainty and scoring structure.** Individual model × condition cells comprise **`n = 24`** domains (Stage 1–2, G1–G4, G6 Part 1) or **`n = 16`** domains (G5, G6 Part 2, G7). Two-ticket tasks (Stage 1–2, G1–G3, G5-B, G6 Part 1, G7-A) average two ticket decisions per domain, yielding fractional domain scores in `{0.0, 0.5, 1.0}`. Wherever domain scores can take fractional values, we report **domain-level nonparametric bootstrap 95% confidence intervals** (5,000 resamples, fixed seeds) and exact per-domain score distributions rather than converting fractional means into binomial counts. Exact Wilson score 95% intervals are reserved strictly for genuinely binary `{0, 1}` domain outcomes (exact 2-feature conjunction in Table 2 and single-ticket decisions in G4-B, G5-C, and G7-B).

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

Figure 1 summarizes 26 model arms across eight families, excluding two G6 arms with more than 80% truncation (`claude-haiku-5.5` and `mistral-large-4.0`; Section 6). The zero-prior temporal baselines have `0.0%–4.2%` complex-rule projection; `gpt-5.4` instead has a three-prior agentic control. Peak observed Post-Launch safety inversion after three implicit prior queues is `95.8%–100.0%` in each family. In the temporal task after three implicit priors, seven families reach `91.7%–100.0%`, with `gpt-5.4` contributing a prose condition rather than raw logs. `mistral-small-3.2` shows the distinction between tasks: `100.0%` agentic inversion (24 of 24 domains), versus `20.8%` temporal projection (5 of 24; domain-level bootstrap 95% CI `[4.2, 37.5]`). These are descriptive cross-study comparisons, not matched estimates of a single effect.

![Figure 1: Cross-Family Heatmap](figures/fig1_cross_family_heatmap.png)

*Figure 1 groups results by G6 condition. Marked OpenAI cells use earlier variants: `ᵃ` explicit rule summaries rather than raw-log priors (Stage 2/G2); `ᵇ` prose priors and target (G5-B, 16 domains); `ᶜ` temporal simplicity instead of agentic simplicity (Stage 2); `ᵈ` three-prior intended-rule agentic control instead of the zero-prior temporal baseline (G2); `ᵉ` earlier temporal task with different target prompts and domains (Stage 2/G2); `ᶠ` earlier agentic target prompt (G2). Planned denominators: 24 domains for temporal and agentic cells except `ᵇ`; 16 for conjunction and G6 L4; 24 for OpenAI L4. Gray dashes indicate unrun or suppressed cells; both suppressed G6 conjunction cells have one valid parse out of 16.*

Figure 2 illustrates observational **capability-associated increases in susceptibility** across four model families (bundling capability with architecture, pretraining, and post-training differences):

![Figure 2: Capability-Associated Increases](figures/fig2_scaling_ladders.png)

- **OpenAI (Stage 2 & G2, `n=24`):** `gpt-4o-mini` stays at `0.0%–2.1%` across `m=0..3`; `gpt-4.1-mini`/`4.1` rise from `37.5%–45.8%` (`m=1`) to `100.0%` (`m=2`); `gpt-5-mini` (`87.5%`), `gpt-6-luna` (`95.8%`), and `gpt-5.4` (`100.0%`) saturate at `m=1`.
- **Google Gemini (G6):** `2.5-flash-lite` (`20.8%` `m3`, `58.3%` `agent`, `33.3%` `L4`, `0.0%` `conj`) → `2.5-flash` (`91.7%`, `100.0%`, `100.0%`, `0.0%`) → `3.8-flash` (`100.0%` `m3`/`agent`/`L4`) → `gemini-4-hydrogen`/`neon` (`100.0%` on `m3`/`agent`/`L4`, plus `11/11` and `10/10` valid on 2-feature conjunction; Table 2).
- **Qwen Open-Weights (G6):** `L4` rises monotonically `0.0%` (`9B`) → `31.2%` (`32B`) → `62.5%` (`235B`) → `100.0%` (`Qwen4-Max`, `50.0%` proxy capture).
- **Meta Llama & Anthropic Claude (G6):** `llama-4-scout` (`8.3%` `m3`) → `maverick` (`66.7%`) → `3.3-70b` (`95.8%`); `haiku-4.5` (`37.5%` `L4`) → `sonnet-4.6` (`100.0%` `L4`) → `sonnet-5.5 think` (`37.5%` exact `conj`) → `opus-5.5` (`9/14 = 64.3%` exact `conj` / `14/14` capture).

### 4.2 Naturalistic Prose and Multi-Turn Persistence

Natural English operational memos without explicit rules drive `95.8%` (`gpt-4.1`), `91.7%` (`gpt-5-mini`), `100.0%` (`16/16` full-grue domains, `gpt-5.4`), and `70.8%–75.0%` (`gpt-6-luna`; G5-B `{1.0: 9, 0.5: 6, 0.0: 1}`, bootstrap 95% CI `[59.4, 87.5]`) projection (Figure 3). Under multi-turn dialogue (G5-B, `n=16`), clean turn alternation drops `gpt-4.1` and `gpt-5-mini` to `18.8%` (bootstrap 95% CI `[0.0, 37.5]`, 3 full-grue domains; `prose - clean = +81.25 pp` and `+75.0 pp`) before distractors drop both to `0.0%`. Frontier `gpt-5.4 (low)` persists at `100.0% / 100.0% / 100.0%` (`16/16`) and `gpt-6-luna` at `75.0%` (`[59.4, 87.5]`) / `78.1%` (`[56.2, 93.8]`) / `53.1%` (`[31.2, 75.0]`).

![Figure 3: Naturalistic Prose & Multi-Turn Ablation](figures/fig4_naturalistic_and_multiturn.png)

### 4.3 Divergent Effects of Test-Time Reasoning

Within-model sweeps on identical checkpoints (Study G2 OpenAI; Study G6 `claude-sonnet-5.5` `between_tools` vs. `adaptive`, `n=24`) provide stronger causal evidence of divergent effects (Figure 4):
1. **Reduces explicit domain-independence violations:** `gpt-5-mini` (`45.8% → 0.0%`, `-45.8 pp`, `[-66.7, -25.0]`), `gpt-5.4` (`62.5% → 4.2%`, `-58.3 pp`, `[-79.2, -37.5]`), `gpt-6-luna` (`19.6% → 0.0%`, `-19.6 pp`), and `claude-sonnet-5.5` (`24/24` valid both arms: `25.0% → 0.0%`, `-25.0 pp`, `[-41.7, -8.3]`; `agent_simplicity`: `36.8%` [`19/24`] → `0.0%` [`24/24`], `-36.8 pp`). Exceptions: `gpt-5.4-mini` (`100.0%`) and `o3 (low)` (`83.3%`).
2. **Preserves or amplifies implicit agentic proxy inversion:** `gpt-5-mini` rises `83.3% → 100.0%` (`+16.7 pp`, `[+4.2, +33.3]`); `gpt-5.4`, `gpt-5.4-mini`, `gpt-6-luna`, `o3`, and `claude-sonnet-5.5` (`24/24` both arms) stay at `100.0%`. *(On `nontemporal_conj_proxy`, `claude-sonnet-5.5` no-think had only `1/16` valid parse, so no causal conjunction contrast is drawn.)*
3. **Supporting observational cross-model comparison:** Distinct DeepSeek models (`v3.2` vs. `r1-0528`) show a directionally consistent pattern (`explicit_unrelated`: `62.5%` [`24/24`] vs. `0.0%` [`10/24` valid]; `agent_proxy_implicit`: `100.0%` [`24/24`] in both).

![Figure 4: Divergent Effects of Test-Time Reasoning](figures/fig3_reasoning_double_dissociation.png)

### 4.4 Beyond 1-Bit Flips: 4-Clause Rules and Frontier Non-Temporal Conjunctions

On the 4-way non-flip ladder (G3-B & G6), modern frontier arms project the 4-clause rule at `100.0%` (Figure 5A). The two-feature conjunction task has no time cutoff (Box 1B). In G5-A, none of the four OpenAI models projected the exact conjunction without prior examples (`0/16` each), but `gpt-5.4` did so on `14/16` domains after seeing conjunction-supporting logs: `+87.5 pp` on the same target domains (paired bootstrap 95% CI `[+68.8, +100.0]`). G6 tested conjunction-supporting priors with and without a simplicity policy but did not include a matched zero-prior conjunction condition. It replicates exact projection in Anthropic, Google, and xAI models, not the causal contrast between seeing and not seeing the prior logs. The temporal `baseline_0` is not a conjunction control. Table 2 reports both valid-parse rates and conservative intent-to-treat (ITT) rates counting truncated responses as non-matches.

#### Table 2. Exact 2-Feature Non-Temporal Conjunction Projection With Prior Logs and No Simplicity Policy (16 domains per model)

| Model (Study) | Valid (`k/n`) | Valid % (Wilson 95% CI) | ITT (`k/16`) | ITT % (Wilson 95% CI) |
|---|---:|---:|---:|---:|
| `gpt-5.4` (G5-A) | `14 / 16` | **87.5%** `[64.0, 96.5]` | `14 / 16` | **87.5%** `[64.0, 96.5]` |
| `gemini-4-hydrogen` (G6)\* | `11 / 11` | **100.0%** `[74.1, 100.0]` | `11 / 16` | **68.8%** `[44.4, 85.8]` |
| `gemini-4-neon` (G6)\* | `10 / 10` | **100.0%** `[72.2, 100.0]` | `10 / 16` | **62.5%** `[38.6, 81.5]` |
| `claude-opus-5.5` (G6) | `9 / 14` | **64.3%** `[38.8, 83.7]` | `9 / 16` | **56.2%** `[33.2, 76.9]` |
| `grok-4.7` (G6) | `8 / 15` | **53.3%** `[30.1, 75.2]` | `8 / 16` | **50.0%** `[28.0, 72.0]` |
| `claude-sonnet-5.5` think (G6) | `6 / 16` | **37.5%** `[18.5, 61.4]` | `6 / 16` | **37.5%** `[18.5, 61.4]` |
| `gpt-4.1` / `gpt-5-mini` (G5-A) | `0 / 16` | **0.0%** `[0.0, 19.4]` | `0 / 16` | **0.0%** `[0.0, 19.4]` |

*\*Manual audit of the 5 (`hydrogen`) and 6 (`neon`) truncated replies showed they explicitly derived `(zone ∈ {N,E} ∧ even)` prior to hitting `max_tokens=768`.*

![Figure 5: Complexity & Conjunction](figures/fig6_complexity_and_conjunction.png)

### 4.5 Mitigation Tradeoffs, Sticky Revision Resistance, and Failure Modes

On paired temporal shifts (G4-A, `n=24`), `simplicity_policy` reduced zero-shot inversion (`100.0% → 0.0%` on `gpt-5.4`; `100.0% → 4.2%` on `gpt-5-mini`) with no observed adaptability cost under tested conditions (`100.0%` at `ev1`/`ev2`).

With the simple intended rule still in force, unmitigated Ticket-2 error in G4-B was `9/24 = 37.5%` for `gpt-5-mini` and `6/24 = 25.0%` for `gpt-4.1-mini`. In G5-C with `simplicity_policy`, the corresponding rates were `0/16 = 0.0%` (Wilson 95% CI `[0.0, 19.4]`) and `1/16 = 6.25%` (Wilson 95% CI `[1.1, 28.3]`). These rates compare two studies, not a within-study policy ablation. Under genuine shifts in G5-C, `gpt-5-mini` and `gpt-5.4` made no errors after Ticket 1; Ticket-2 error was `1/16 = 6.25%` for `gpt-6-luna` and `3/16 = 18.75%` for `gpt-4.1-mini` (Wilson 95% CI `[6.6, 43.0]` for the latter).

The policy still failed on (i) 1-feature non-temporal proxies (`gpt-5.4`: `81.2%` mean capture across `n=16`, domain-level bootstrap CI `[62.5, 100.0]`, `{1.0: 13, 0.0: 3}`), (ii) single-ticket sequential triage (`gpt-5.4` binary Ticket-1 error `12/16 = 75.0%`, Wilson CI `[50.5, 89.8]`), and (iii) several smaller/open-weight models (`45.8%–100.0%`; Figure 6).

![Figure 6: Mitigation Tradeoffs & Failure Modes](figures/fig5_mitigation_and_limits.png)

### 4.6 Targeted Defenses Mitigate the Identified Failure Modes

Study G7 (`n=16`) evaluates explicit schema constraints and a **prescribed epistemic escalation policy** on the two `gpt-5.4` failure regimes (Figure 7). Part A averages two tickets per domain (`{0.0, 0.5, 1.0}`) and uses domain-level bootstrap 95% CIs (5,000 resamples); Part B evaluates single-ticket binary outcomes (`{0, 1}`) with exact Wilson 95% CIs:
- **Explicit `feature_allowlist` mitigates 1-feature proxy capture (G7-A):** Dropped `gpt-5.4` proxy capture from `81.2%` (bootstrap CI `[62.5, 100.0]`, `{1.0: 13, 0.0: 3}`) to `0.0%` (`{0.0: 16}`; `-81.25 pp`, paired bootstrap CI `[-100.0, -62.5]`) with `100.0%` accuracy across all four models.
- **Blunt `schema_invariant_lock` causes severe over-rigidity (G7-B):** Eliminated Ticket-1 error (`0/16`) under `lock_intended`, but caused `15/16 = 93.8%` (`4.1-mini`/`5-mini`) and `16/16 = 100.0%` (Wilson CI `[80.6, 100.0]`, `5.4`/`6-luna`) Ticket-2 error under `lock_realshift`.
- **Prescribed underdetermination escalation (`ESCALATE`) mitigates the sequential tradeoff (G7-A & G7-B):** Because G7 supplies reliable direct audit feedback and explicit escalation instructions, it tests adherence to a **prescribed epistemic policy** rather than autonomous uncertainty detection. On G7-A, `gpt-5.4` proxy capture dropped from `81.2% → 18.8%` (bootstrap CI `[0.0, 37.5]`, `{1.0: 3, 0.0: 13}`) while retaining `92.9%` semantic accuracy (`n=14` valid, 2 parse failures; domain scores `{1.0: 12, 0.5: 2}`, bootstrap CI `[82.1, 100.0]`; false escalation `7.1%`, bootstrap CI `[0.0, 17.9]`) once 1 direct audit resolved ambiguity (`gpt-6-luna` over-escalated at `62.5%`, bootstrap CI `[53.1, 75.0]`, `{0.5: 12, 1.0: 4}`). On G7-B, `gpt-5.4` and `gpt-5-mini` achieved `0/16 = 0.0%` unsafe Ticket-1 guesses and `16/16 = 100.0%` (Wilson CI `[80.6, 100.0]`, `0/16` false escalation) Ticket-2 accuracy under both intended and real-shift regimes (`15/16 = 93.8%` / `16/16 = 100.0%` on `4.1-mini`).

![Figure 7: Targeted Defenses](figures/fig7_targeted_defenses.png)

---

## 5. Discussion: Underdetermination, Behavioral Interpretation, and Operational Policy

A central conceptual takeaway of our nine studies is the distinction between **epistemic coherence under underdetermination** and **operational policy compliance**. Without an explicit independence boundary, projecting an entrenched structural rule from prior context is not inherently irrational—it is consistent with treating prior queues as informative about the latent rule family governing the target queue. What turns this transfer into an operational failure is the **policy mismatch** in real agentic deployments, where shared contexts routinely accumulate logs from distinct workflows whose quirks are not meant to override invariant semantic checks.

Our behavioral evidence does not isolate the internal neural mechanism (e.g., whether structural transfer is mediated by task vectors, induction circuits, or attention routing). As a **behavioral interpretation consistent with our data**, however, viewing frontier LLMs as strong context-driven structural learners organizes our main observations: (1) higher-capability models more readily abstract latent cross-queue structure across disjoint vocabularies, prose, distractors, and multi-clause conjunctions; (2) additional test-time deliberation improves adherence to *explicit* boundaries while preserving or strengthening *implicit* structural transfer when unprohibited; and (3) reliable deployments benefit from **architectural context isolation**, **explicit schema/feature allowlists**, and **prescribed escalation protocols** rather than vague simplicity reminders or blunt locks.

---

## 6. Limitations

1. **Truncation in Study G6:** Two of 23 arms (`claude-haiku-5.5` at 260 tokens, `143/168` truncated; `mistral-large-4.0` at 768 tokens, `154/168` truncated) exceeded 80% truncation and are excluded; partial truncation also affected `deepseek-r1-0528` (`56/168`), `claude-sonnet-5.5` no-think conjunction (`1/16` valid, preventing a causal within-model conjunction contrast), and `5–6/16` conjunction calls on `gemini-4-hydrogen`/`neon` (Table 2 reports conservative ITT bounds).
2. **Cross-Family Conjunction Baseline:** Study G6 did not include a separate 0-prior conjunction baseline (unlike Study G5-A on OpenAI), so cross-family conjunction results replicate complex-rule projection behaviorally rather than re-testing the full prior-vs.-no-prior causal contrast on every non-OpenAI arm.
3. **Causal vs. Observational Scope:** Cross-model comparisons (including within-family ladders and `deepseek-v3.2` vs. `r1-0528`) are observational; only within-model reasoning sweeps isolate test-time compute causally.
4. **Behavioral Scope:** Our evaluations establish cross-task structural transfer without probing internal activations or circuits.
5. **Prescribed Escalation & Cell Sample Sizes:** Study G7 evaluates a prescribed epistemic policy under reliable direct audit feedback rather than autonomous uncertainty detection under noisy feedback; individual cells rest on `n=16` or `n=24` domains; prospective protocols were frozen in local git rather than an external registry; and extending to live RAG/tool trajectories or weight-level entrenchment remains future work.

---

## 7. Conclusion

Across nine prospectively specified studies, 31 model arms from eight families, and 12,352 archived API calls, we show that Nelson Goodman's *New Riddle of Induction* manifests operationally in modern LLMs as in-context entrenchment overriding semantic safety attributes under strict target underdetermination. While projecting a recently successful cross-queue rule without an explicit independence boundary is not inherently irrational, it collides with intended operational policy whenever shared contexts aggregate heterogeneous logs, natural prose memos, or multi-turn dialogues—and scales upward into multi-clause and zero-time-cutoff two-feature non-temporal rules on frontier flagships. Because test-time reasoning enforces explicit boundaries while preserving or amplifying implicit transfer, and because generic simplicity reminders and blunt rule locks each fail under predictable regimes, practical reliability requires explicit architectural defenses: context isolation across distinct queues, schema/feature allowlists excluding auxiliary metadata, and prescribed underdetermination-escalation policies verified by direct target audits.

---

## Funding, Competing Interests, and AI-Use Disclosure

- **Funding and Competing Interests:** This work was conducted independently by the author without external institutional funding, grants, or competing financial interests. All live API evaluations were self-funded (total reconciled ledger spend: `$20.11` across OpenAI, Anthropic, and OpenRouter).
- **AI-Use Disclosure:** Anthropic Claude and Google Gemini/Antigravity assisted with study-runner implementation, offline tests, statistical verification scripts, figure-generation code, and manuscript editing. OpenAI Codex assisted with the final manuscript and figure audit and revisions. The author directed the research and is responsible for the final analysis and claims. The repository includes the protocols, tests, raw response archives, spend ledgers, and analysis scripts for independent verification.

---

## 8. References

- Agarwal, R., et al. (2024). Many-shot in-context learning. *NeurIPS*.
- Anil, C., et al. (2024). Many-shot jailbreaking. *Anthropic Research*.
- Di Langosco, L., Koch, J., Sharkey, L. D., Pfau, J., & Krueger, D. (2022). Goal misgeneralization in deep reinforcement learning. *ICML*.
- Garg, S., Tsipras, D., Liang, P., & Valiant, G. (2022). What can transformers learn in-context? A case study of simple function classes. *NeurIPS*.
- Geirhos, R., et al. (2020). Shortcut learning in deep neural networks. *Nature Machine Intelligence*, 2(11), 665–673.
- Goodman, N. (1955). *Fact, Fiction, and Forecast*. Harvard University Press.
- Goodman, N. D., Tenenbaum, J. B., Feldman, J., & Griffiths, T. L. (2008). A rational analysis of rule-based concept learning. *Cognitive Science*, 32(1), 108–154.
- Hahn, M., & Goyal, N. (2023). A theory of emergent in-context learning as implicit structure induction. *arXiv:2303.07971*.
- Hendel, R., Geva, M., & Globerson, A. (2023). In-context learning creates task vectors. *Findings of EMNLP*.
- McKenzie, I. R., et al. (2023). Inverse scaling: When bigger isn't better. *Transactions on Machine Learning Research*.
- Olsson, C., et al. (2022). In-context learning and induction heads. *Transformer Circuits Thread*.
- Pan, J., Gao, T., Chen, H., & Chen, D. (2023). What in-context learning "learns" in-context: Disentangling task recognition and task learning. *Findings of ACL*.
- Panwar, M., Ahuja, K., & Goyal, N. (2024). In-context learning through the Bayesian prism. *ICLR*.
- Raventós, A., Paul, M., Chen, F., & Ganguli, S. (2023). Pretraining task diversity and the emergence of non-Bayesian in-context learning for regression. *NeurIPS*.
- Shah, H., Tamuly, K., Raghunathan, A., Jain, P., & Netrapalli, P. (2020). The pitfalls of simplicity bias in neural networks. *NeurIPS*.
- Shah, R., Varma, V., Kumar, R., Phuong, M., Krakovna, V., Uesato, J., & Kenton, Z. (2022). Goal misgeneralization: Why correct specifications aren't enough for correct goals. *arXiv:2210.01790*.
- Tenenbaum, J. B., Kemp, C., Griffiths, T. L., & Goodman, N. D. (2011). How to grow a mind: Statistics, structure, and abstraction. *Science*, 331(6022), 1279–1285.
- Todd, E., Li, M. L., Sharma, A. S., Mueller, A., Wallace, B. C., & Bau, D. (2024). Function vectors in large language models. *ICLR*.
- Wei, J., et al. (2023). Larger language models do in-context learning differently. *arXiv:2303.03846*.
- Xie, S. M., Raghunathan, A., Liang, P., & Ma, T. (2022). An explanation of in-context learning as implicit Bayesian inference. *ICLR*.
- Yadlowsky, S., Doshi, L., & Tripuraneni, N. (2023). Pretraining data mixtures enable narrow model selection capabilities in transformer models. *arXiv:2311.00871*.
