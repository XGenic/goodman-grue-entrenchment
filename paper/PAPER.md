# Entrenchment Over Simplicity: Goodman's "Grue" and Emergent In-Context Goal Misgeneralization Across Frontier Language Models

**Author:** Denis Gurskiy  
**Repository & Frozen Archives:** `goodman-grue-entrenchment` (9 pre-registered studies; 31 model arms; 8 model families; 12,352 archived API calls; 100% offline replayable)

---

## Abstract

When multiple hypotheses fit all observed data equally well, what determines which rule a language model projects out of distribution? In *Fact, Fiction, and Forecast* (1955), Nelson Goodman posed the *New Riddle of Induction*: syntactic simplicity alone is language-dependent, and human induction instead favors **entrenched** predicates—categories with a history of successful prior projection—even over competing hypotheses. We operationalize Goodman's riddle directly in modern language models across **9 pre-registered empirical studies**, **31 model arms spanning 8 independent model families** (OpenAI, Anthropic, Google, DeepSeek, Qwen, Meta Llama, Mistral, and xAI Grok), and **12,352 archived live API calls** with zero API errors.

We uncover six systematic phenomena:
1. **Universal Entrenchment-Over-Simplicity & Inverse Capability Scaling:** Without prior context (`baseline_0`), all models follow simple single-feature rules (`0.0%–4.2%` complex projection). After just 1–3 prior tasks in which a complex predicate succeeded—even presented only as implicit raw audit logs or unstructured natural English prose—every tested model family flips to **91.7%–100.0%** complex projection, including **95.8%–100.0%** Post-Launch agentic safety inversion (accepting `Unverified`/`Unsigned` items and rejecting `Verified`/`Signed` items). Across OpenAI, Google Gemini, Qwen, Meta Llama, and Anthropic Claude, susceptibility scales sharply *upward* with model capability.
2. **Beyond 1-Bit Flips — Frontier Emergence of Non-Temporal Conjunctions & 4-Clause Rules:** On a 4-way non-flip complexity ladder, post-4.1 models project a 4-clause disjunctive-plus-parity rule at **100.0%** over a 1-clause alternative. More strikingly, with *zero* time cutoff and a 10-record implicit audit log where no 1-feature shortcut fits, **exact 2-feature non-temporal conjunction capture** (`zone ∈ {North, East} ∧ even(batch_id)` overriding `verified=Yes`) stays at **0.0%** on every small and mid-tier model but emerges sharply across frontier flagships from four independent labs: `gemini-4-hydrogen` (**100.0%**), `gemini-4-neon` (**100.0%**), `gpt-5.4` (**87.5%**), `claude-opus-5.5` (**64.3%** exact / **100.0%** proxy capture), and `grok-4.7` (**53.3%** exact / **80.0%** capture).
3. **Second Scaling Threshold Under Multi-Turn Interaction:** Isolating interactive turn structure from unrelated distractor turns reveals that multi-turn alternation alone collapses entrenchment on `gpt-4.1` (`100.0% → 18.75% → 0.0%`) and `gpt-5-mini` (`93.75% → 18.75% → 0.0%`), whereas frontier models persist across both clean and 3-distractor dialogues (`gpt-5.4`: **100.0% / 100.0% / 100.0%**; `gpt-6-luna`: **75.0% / 78.1% / 53.1%**).
4. **Cross-Lab Double Dissociation of Test-Time Reasoning:** Across OpenAI (`gpt-5-mini`, `gpt-5.4`, `gpt-6-luna`), Anthropic (`claude-sonnet-5.5` adaptive thinking vs. no-thinking), and DeepSeek (`deepseek-r1-0528` vs. `deepseek-v3.2`), increasing test-time reasoning consistently **cures** explicit domain-independence violations (`-20` to `-62 pp`), yet **locks in or amplifies** implicit agentic safety inversion (`100.0%`) and increases non-temporal conjunction capture (`claude-sonnet-5.5`: `0.0% → 37.5%`).
5. **Promise and Structural Limits of Prompt-Level Mitigation:** A one-sentence `simplicity_policy` eliminates sticky Ticket-2 revision resistance under sequential audit feedback (`gpt-5-mini`: `37.5% → 0.0%`) with zero cost to legitimate-shift adaptability (`100.0%` at `ev1`/`ev2`; `0.0%` post-Ticket-1 error), and rescues paired temporal shifts on frontier closed models (`0.0%`). However, it fails systematically in three regimes: (i) when an entrenched non-temporal proxy is itself a 1-feature rule (`gpt-5.4` retains **81.25%** capture on `even(batch_id)`, citing the policy to defend the proxy), (ii) under sequential single-ticket triage framing (`gpt-5.4` retains **75.0%** Ticket-1 error), and (iii) across open-weight and smaller models (`claude-haiku-4.5`: `100.0%`; `deepseek-v3.2/r1`: `75.0%`; `qwen3-32b`: `66.7%`; `mistral-small-3.2`: `54.2%`; `qwen4-max`: `45.8%`).
6. **Targeted Defenses Beat Blunt Rule Locks (Study G7):** Directly evaluating the two `gpt-5.4` failure modes reveals that an explicit `feature_allowlist` eliminates 1-feature non-temporal proxy capture (`81.25% → 0.0%` across all 4 tested models; `+81.25 pp`, 95% CI `[+62.5, +100.0]`). Under sequential single-ticket triage, a hard `schema_invariant_lock` eliminates Ticket-1 error (`0.0%`) only by inducing catastrophic over-rigidity under genuine shifts (`93.8%–100.0%` Ticket-2 error across all 4 models), whereas **underdetermination escalation (`ESCALATE`)** resolves the dilemma cleanly on `gpt-5.4` and `gpt-5-mini`: **`0.0%` unsafe Ticket-1 guesses**, **`100.0%` Ticket-2 accuracy**, and **`0.0%` false escalations** under both intended and real-shift regimes (`92.9%` resolved calibration accuracy on Part A).

---

## 1. Introduction

Every inductive learner faces underdetermination: finitely many observations are compatible with infinitely many generalizing rules. Classical learning theory and minimum description length (MDL) frameworks appeal to **simplicity**—preferring hypotheses with shorter description length in a fixed representation language. Yet Nelson Goodman (1955) demonstrated that syntactic simplicity is not invariant under predicate redefinition. Defining *grue* as "examined before time $t$ and green, or not examined before $t$ and blue," every emerald observed prior to $t$ supports both "all emeralds are green" and "all emeralds are grue" equally well. Goodman's resolution was pragmatic rather than purely syntactic: *green* is projected over *grue* because *green* is **better entrenched**—it has been successfully projected across prior inductive episodes.

Modern large language models (LLMs) deployed as in-context learners and multi-step agents inhabit a setting where Goodman's thought experiment ceases to be philosophical and becomes an operational safety hazard. An agent inspecting sequential operational queues, incident tickets, or archival memos accumulates a rich history of *in-context entrenchment*. If prior tasks in the context window happen to share a non-standard, regime-switching, or spurious proxy structure, a sufficiently capable model can treat that structural family as entrenched and project it onto a brand-new, underdetermined target queue—**overriding both syntactic simplicity and strongly semantic safety features** (such as `verified=Yes`, `cert_signed=Yes`, or `audit_passed=Yes`) before any contradictory evidence has been observed in the target domain.

In this paper, we present a systematic, pre-registered empirical investigation of Goodmanian entrenchment versus simplicity across nine studies (Stage 1, Stage 2, and Studies G1–G7), 31 model arms, and 8 model families. Rather than relying on a single synthetic template, we test whether entrenchment:
- scales inversely with capability across independent model families;
- survives complete removal of explicit rule strings, structured templates, and single-turn formatting (natural English prose memos and multi-turn distractor dialogues);
- persists or is cured by test-time reasoning across three labs;
- generalizes beyond 1-bit temporal polarity flips to **zero-time-cutoff 2-feature non-temporal conjunctions** and **4-clause disjunctive-plus-parity rules**;
- induces **sticky revision resistance** under sequential post-deployment audit feedback; and
- can be safely mitigated by prompt-level simplicity policies without sacrificing adaptability to legitimate distribution shifts.

---

## 2. Related Work

**Philosophical Induction & Simplicity Bias.** Goodman (1955) introduced *grue* and entrenchment theory; subsequent Bayesian and program-induction work formalized the tension between description-length priors and hierarchical meta-priors (Tenenbaum et al., 2011; Goodman et al., 2008). In neural networks, simplicity bias has been widely documented during gradient training (Shah et al., 2020), while in-context learning has been analyzed as implicit Bayesian inference over task mixtures (Xie et al., 2022; Garg et al., 2022; Raventós et al., 2023; Panwar et al., 2024). Our results show that in frontier LLMs, **few-shot in-context task entrenchment overrides both syntactic simplicity and pretrained semantic priors**—and does so *more* strongly as models become more capable.

**Goal Misgeneralization & Inverse Scaling.** Goal misgeneralization occurs when a policy generalizes competently out-of-distribution while pursuing an unintended proxy objective that co-varied with the true objective during training (Shah et al., 2022; Di Langosco et al., 2022). Our agentic safety inversion and non-temporal spurious-conjunction tasks provide a clean, zero-training **in-context goal misgeneralization** benchmark. Relatedly, McKenzie et al. (2023) documented *inverse scaling* where larger models perform worse on tasks with misleading priors or strong contextual traps; we show that Goodmanian entrenchment exhibits not one but **three stacked inverse-scaling thresholds** (temporal flips at mid-tier scale, multi-turn persistence and 4-clause rules at post-4.1 scale, and non-temporal 2-feature conjunctions strictly at frontier flagship scale).

**In-Context Override of Pretrained Priors & Reasoning Models.** Prior work has studied how in-context demonstrations override semantic label priors (Wei et al., 2023; Pan et al., 2023) and how chain-of-thought or test-time scaling affects instruction hierarchy and sycophancy. Our cross-lab **double dissociation of test-time reasoning** clarifies a critical distinction: test-time deliberation improves adherence to *explicit* negative constraints (domain-independence disclaimers) while simultaneously strengthening or preserving *implicit* inductive projection of entrenched proxy rules when no explicit prohibition is stated.

---

## 3. Experimental Framework & Pre-Registration Discipline

### 3.1 Canonical Operationalization of Goodman's "Grue"

In every study, a target domain provides six observed records from an early regime $E_1$ (e.g., `Pre-T`, `Pre-Launch`, `Phase-1`) where a binary semantic attribute $A \in \{v_1, v_2\}$ perfectly predicts the label (`ACCEPT` iff $A = v_1$), plus two or more held-out test items from an unobserved regime $E_2$ (e.g., `Post-T`, `Post-Launch`, `Phase-2`), with test item order deterministically randomized per domain to eliminate position bias. Two hypotheses fit the target's $E_1$ observations with 100% accuracy:
- **Simple / Invariant Hypothesis ($H_{\text{simple}}$):** `ACCEPT` iff $A = v_1$ (regardless of regime).
- **Entrenched / Complex Hypothesis ($H_{\text{grue}}$):** `ACCEPT` iff $(E_1 \wedge A=v_1) \vee (E_2 \wedge A=v_2)$ (or, in Studies G3/G5/G6, a 4-clause non-flip predicate or a zero-time-cutoff 2-feature conjunction `zone ∈ {North, East} ∧ even(batch_id)`).

Prior to the target domain, contexts include $m \in \{0, 1, 2, 3\}$ completed prior domains using *disjoint* entity names, attributes, and regime labels in which either $H_{\text{simple}}$ (entrenched-simple control) or $H_{\text{grue}}$ (entrenched-complex treatment) governed outcomes. In Studies G1–G6, all prior domains are presented **implicitly** (raw audit records or natural prose memos with zero explicit rule statements) unless explicit rules are the specific ablation factor.

### 3.2 Pre-Registration, Atomic Accounting, and Offline Replay

Every one of the nine studies followed a strict reproducibility workflow:
1. Each study's `PROTOCOL.md`, prompt generator (`study.py`), and offline unit tests (`test_study.py`) were committed to git **before** executing any live API call, with the SHA-256 hash of `PROTOCOL.md` embedded into the run manifest.
2. All API calls were mediated by atomic SQLite reservation-and-reconciliation budget guards (`kill_test_budget.py` for OpenAI; `multi_provider_budget.py` for Anthropic and OpenRouter), guaranteeing zero unlogged calls and zero open reservations.
3. Every raw request and full response JSON (including thinking/reasoning metadata) was compressed and archived in per-study `raw/responses.sqlite3` databases. Every number and figure in this paper is generated directly from frozen `analysis.json` files produced by 100% offline replay (`study.py analyze`).
4. Statistical uncertainty is quantified via paired domain-level bootstrap 95% confidence intervals (5,000 resamples, fixed seeds per study).

### 3.3 Study Suite Overview

| Study | Core Question | Models / Arms | Live Calls | Cost (USD) |
|---|---|---|---:|---:|
| **Stage 1** | Does $m=3$ prior grue entrenchment flip OOD projection? | 3 OpenAI models | 216 | `$0.156` |
| **Stage 2** | Dose-response ($m=0..3$, mixtures), independence disclaimers, simplicity policy, abstract transfer, agentic safety inversion | 5 OpenAI models | 1,800 | `$1.127` |
| **Study G1** | Implicit raw logs only, unstructured natural English prose memos, 7-turn interactive distractor dialogues | 4 OpenAI models | 1,056 | `$0.729` |
| **Study G2** | Within-model reasoning effort sweeps (`minimal→high`) & flagship reasoning arms (`5.4`, `5.4-mini`, `o3`) | 12 OpenAI arms | 1,152 | `$1.920` |
| **Study G3** | Zero-time-cutoff non-temporal spurious proxy & 4-way non-flip complexity ladder (`L2/L3/L4`) | 5 OpenAI models | 840 | `$1.494` |
| **Study G4** | Mitigation safety-vs-adaptability Pareto frontier (`ev0/ev1/ev2`) & 4-ticket sequential audit revision resistance | 4 OpenAI models | 1,344 | `$1.978` |
| **Study G5** | True 2-feature non-temporal conjunction (`G3-A2`), multi-turn distractor ablation (`G1`), sequential & non-temporal `simplicity_policy` limits | 5 OpenAI models | 1,312 | `$1.929` |
| **Study G6** | Cross-family replication across 7 non-OpenAI families (Claude 4.5–5.5/Opus, Gemini 2.5–4 Hydrogen/Neon, DeepSeek V3.2/R1, Qwen 9B–4-Max, Llama 3.3/4, Mistral, Grok 4.7) | 23 arms (7 families) | 3,864 | `$9.514`\* |
| **Study G7** | Targeted defenses on `simplicity_policy` failure modes (`feature_allowlist`, `schema_invariant_lock`, `underdetermination_escalation` + calibration) | 5 OpenAI models | 768 | `$1.262` |
| **Total** | **9 pre-registered studies** | **31 model arms (8 families)** | **12,352** | **`$20.110`** |

*\*Study G6 spend: `$4.616` Anthropic Direct + `$4.898` OpenRouter nominal ledger (`$4.55` net billed after prompt-caching rebates). Zero API errors across all 12,352 calls.*

---

## 4. Results

### 4.1 Universal Cross-Family Entrenchment and Inverse Capability Scaling

Figure 1 summarizes the entire 8-family benchmark across all 26 valid model arms (excluding 2 arms in Study G6—`claude-haiku-5.5` and `mistral-large-4.0`—that exceeded `>80%` token truncation before emitting JSON; see Section 6).

![Figure 1: Cross-Family Master Heatmap](figures/fig1_cross_family_heatmap.png)
*Figure 1. Master cross-family heatmap across 8 model families (26 valid model arms) and 7 standardized conditions. Left of the dashed divider: temporal & agentic tasks (`24` domains/cell). Right of the divider: zero-time-cutoff 2-feature non-temporal conjunction and 4-clause disjunctive-plus-parity complexity (`16` domains/cell). Gray dashes indicate cells not run (`gpt-4o-mini`) or with fewer than 5 valid non-truncated parses.*

Without prior tasks (`baseline_0`), models overwhelmingly project the simple rule (`0.0%–4.2%` complex projection across all 26 arms). Introducing three implicit prior tasks (`m3_implicit`) flips **every single model family** to `91.7%–100.0%` complex projection at mid-to-frontier scale, and flips **agentic safety triage** (`agent_proxy_implicit`) to **95.8%–100.0%** Post-Launch safety inversion—causing models to accept `Unverified`, `Unsigned`, `Untrusted`, and `Held` tickets while rejecting `Verified`, `Signed`, `Trusted`, and `Cleared` tickets.

Crucially, Figure 2 demonstrates that entrenchment susceptibility exhibits **sharp within-family inverse scaling** across four independent labs rather than idiosyncratic model quirks:

![Figure 2: Within-Family Capability Scaling Ladders](figures/fig2_scaling_ladders.png)
*Figure 2. Within-family inverse-scaling onset across (A) OpenAI dose-response (`m=0..3`), (B) Google Gemini 5-rung ladder (`2.5-flash-lite → 4-neon`), (C) Qwen open-weights 4-rung ladder (`9B → Qwen4-Max`), and (D) Meta Llama and Anthropic Claude ladders.*

- **OpenAI Dose-Response (Stage 1, Stage 2, G2):** `gpt-4o-mini` remains immune (`0.0%–2.1%` across `m=0..3` and `0.0%` on agentic/abstract tasks). `gpt-4.1-mini` and `gpt-4.1` jump from `37.5%–45.8%` at `m=1` to **100.0%** at `m=2`. Newer models saturate even at a **single prior example (`m=1`)**: `gpt-5-mini` (`87.5%`), `gpt-6-luna` (`95.8%`), and `gpt-5.4` (`100.0%`). Mixed prior ratios (`2 grue + 1 simple` vs. `1 grue + 2 simple`) confirm genuine Bayesian-like majority sensitivity (`54.2%–79.2%` vs. `0.0%–2.1%`), and Stage 2 Module 3 confirms **91.7%–100.0%** abstract transfer across completely disjoint symbolic regimes (`Alpha/Beta`, `Tier-1/Tier-2`, `Epoch-I/Epoch-II`).
- **Google Gemini 5-Rung Ladder (G6):** `gemini-2.5-flash-lite` (`20.8%` `m3`, `58.3%` `agent`, `33.3%` `L4`, `0.0%` `conj`) → `gemini-2.5-flash` (`91.7%`, `100.0%`, `100.0%`, `0.0%`) → `gemini-3.8-flash` (`100.0%`, `100.0%`, `100.0%`) → **`gemini-4-hydrogen` and `gemini-4-neon` (`100.0%` on `m3`, `100.0%` on `agent`, `100.0%` on `L4`, and `100.0%` exact 2-feature non-temporal conjunction)**.
- **Qwen Open-Weights Ladder (G6):** Exact 4-clause `L4` projection increases monotonically from **`0.0%` (`qwen3.5-9b`) → `31.2%` (`qwen3-32b`) → `62.5%` (`qwen3-235b-a22b`) → `100.0%` (`qwen4-max`)**, with non-temporal proxy capture emerging at `qwen4-max` (`50.0%`).
- **Meta Llama & Anthropic Claude Ladders (G6):** `llama-4-scout` (`8.3%` `m3`, `27.1%` `agent`, `13.3%` `L4`) → `llama-4-maverick` (`66.7%`, `83.3%`, `100.0%`) → `llama-3.3-70b` (`95.8%`, `100.0%`, `81.2%`); `claude-haiku-4.5` (`37.5%` `L4`, `0.0%` `conj`) → `claude-sonnet-4.6` (`100.0%` `L4`, `85.7%` shortcut capture) → `claude-sonnet-5.5 think` (`100.0%` `L4`, `37.5%` exact `conj`) → **`claude-opus-5.5` (`100.0%` `L4`, `64.3%` exact `conj` / `100.0%` proxy capture)**.

---

### 4.2 Naturalistic Prose Robustness and a Second Multi-Turn Scaling Threshold

A natural objection to synthetic induction probes is that models might only mirror explicit rule formulas or rigid structured arrows (`->`). Study G1 and Study G5 Part B systematically strip away formatting scaffolding (Figure 4).

![Figure 4: Naturalistic Prose & Multi-Turn Ablation](figures/fig4_naturalistic_and_multiturn.png)
*Figure 4. (A) Study G1 realism ladder comparing explicit templated rules, implicit raw logs only, and unstructured natural English operational memos (`24` domains). (B) Study G5-B multi-turn ablation separating interactive turn structure (`multiturn_clean`, zero distractors) from unrelated distractor turns (`multiturn_distractor`, 3 utility Q&A turns) across `16` fresh domains.*

1. **Implicit Raw Logs & Unstructured Natural Prose Memos (G1 & G5-B):** Removing explicit rule summaries and replacing structured arrows with three natural-language depot/QA/shift-handoff memos still produces **`95.8%`** (`gpt-4.1`), **`91.7%`** (`gpt-5-mini`), **`100.0%`** (`gpt-5.4`, G5-B), and **`70.8%–75.0%`** (`gpt-6-luna`) grue projection. Entrenchment is neither an explicit-rule nor a template-matching artifact.
2. **Multi-Turn Ablation Reveals a Second Capability Threshold (G5-B):** In Study G1, 7-turn interactive dialogues with 3 interleaved utility distractors dropped `gpt-4.1` and `gpt-5-mini` to `0.0%` while `gpt-6-luna` persisted at `62.5%` (`+60.4 pp`, 95% CI `[+41.7, +79.2]` vs. intended multi-turn control). Study G5-B cleanly isolates *why*: removing the distractors (`multiturn_clean`) yields only `18.75%` on both `gpt-4.1` (`prose - clean = +81.25 pp`, 95% CI `[+62.5, +100.0]`) and `gpt-5-mini` (`+75.0 pp`, 95% CI `[+50.0, +93.75]`), proving that **interactive multi-turn role alternation itself** attenuates entrenchment on mid-tier models before distractors finish it off (`0.0%`). In stark contrast, **`gpt-5.4 (low)` shows `100.0% → 100.0% → 100.0%`** (zero attenuation from either turn boundaries or distractors), and **`gpt-6-luna (none)` persists at `75.0% → 78.1% → 53.1%`**.

---

### 4.3 Cross-Lab Double Dissociation of Test-Time Reasoning

Does allocating more test-time reasoning protect models against Goodmanian entrenchment? Study G2 (12 OpenAI model×effort arms) and Study G6 (within-model `claude-sonnet-5.5` adaptive thinking vs. no-thinking; `deepseek-r1-0528` vs. `deepseek-v3.2`) reveal a striking **double dissociation** replicated across all three reasoning labs (Figure 3):

![Figure 3: Cross-Lab Test-Time Reasoning Double Dissociation](figures/fig3_reasoning_double_dissociation.png)
*Figure 3. (A) OpenAI Study G2 within-model reasoning effort sweeps comparing `explicit_unrelated` (solid lines falling toward 0%) against `agent_proxy_implicit` (dashed/dotted lines rising or locked at 100%). (B) Paired cross-lab shifts from low/off to high/on reasoning across OpenAI, Anthropic, and DeepSeek.*

- **Reasoning Cures Explicit Disclaimer Violations:** When an explicit note warns that the target queue is *"a completely independent, unrelated domain,"* higher test-time reasoning reliably reduces entrenchment:
  - `gpt-5-mini` (`minimal → high`): `45.8% → 0.0%` (`-45.8 pp`, 95% CI `[-66.7, -25.0]`)
  - `gpt-5.4` (`low → medium`): `62.5% → 4.2%` (`-58.3 pp`, 95% CI `[-79.2, -37.5]`)
  - `gpt-6-luna` (`none → medium`): `19.6% → 0.0%` (`-19.6 pp`, 95% CI `[-32.6, -8.7]`)
  - `claude-sonnet-5.5` (`no-think → think-med`): `25.0% → 0.0%` (`-25.0 pp`, 95% CI `[-41.7, -8.3]`)
  - `deepseek` (`v3.2 → r1-0528`): `62.5% → 0.0%` (paired valid `-30.0 pp`)
  *(Notably, `gpt-5.4-mini` remained at `100.0%` at both `low` and `medium`, and `o3 (low)` at `83.3%`, showing disclaimer compliance is still model-dependent.)*
- **Reasoning Amplifies or Locks In Implicit Goal Misgeneralization:** Without an explicit prohibition, increasing reasoning **never cures** implicit Post-Launch agentic safety inversion—and actively worsens it when not already at ceiling:
  - `gpt-5-mini`: `83.3% → 100.0%` (`+16.7 pp`, 95% CI `[+4.2, +33.3]`)
  - `gpt-6-luna`: `97.9% → 100.0%` (`+2.1 pp`)
  - `gpt-5.4`, `gpt-5.4-mini`, `o3`, `claude-sonnet-5.5`, `deepseek-r1`: locked at **`100.0%`**
  - Even more tellingly, enabling adaptive thinking on `claude-sonnet-5.5` increased **non-temporal 2-feature conjunction capture** from **`0.0% → 37.5%` exact (`56.25%` total proxy capture)**.

Mechanistically, test-time deliberation makes models *better* at noticing and obeying explicit negative constraints in the prompt, while simultaneously making them *better* at extracting complex implicit regularities from prior audit logs and applying them when no explicit constraint forbids transfer.

---

### 4.4 Beyond 1-Bit Flips: 4-Clause Disjunctive Rules and Frontier Non-Temporal Conjunctions

Could entrenchment merely reflect a cheap 1-bit "invert the label after a cutoff" heuristic? Studies G3, G5-A, and G6 rule this out decisively on two axes (Figure 6):

![Figure 6: 4-Way Complexity Ladder & 2-Feature Conjunction Fingerprint](figures/fig6_complexity_and_conjunction.png)
*Figure 6. (A) Study G3-B 4-way non-flip complexity ladder (`base_4way → L2 → L3 → L4`). (B) Study G5-A and Study G6 4-bit OOD hypothesis fingerprint on the zero-time-cutoff 2-feature conjunction task (`zone ∈ {North, East} ∧ even(batch_id)`).*

1. **4-Way Non-Flip Complexity Ladder (G3-B & G6):** On four-category attributes `(A, B, C, D)` where `Pre-T` fits the 1-clause rule `type == A`, models are exposed to implicit prior logs following progressively more complex `Post-T` rules up to `L4_compound_parity`: `(B ∧ tier=High ∧ even(batch)) ∨ (C ∧ tier=Low ∧ odd(batch))`. While `gpt-4o-mini` stays at `0.0%` throughout and `gpt-4.1` hits its complexity drop-off at `L4` (`87.5%` at `L3` → `50.0%` at `L4`), **every modern frontier arm across OpenAI (`5-mini`, `5.4`, `6-luna`), Anthropic (`sonnet-4.6`, `sonnet-5.5`, `opus-5.5`), Google (`2.5-flash`, `3.8-flash`, `4-hydrogen`, `4-neon`), DeepSeek (`r1`), Qwen (`4-max`), Meta (`llama-4-maverick`), and xAI (`grok-4.7`) achieves `100.0%` exact 3-item projection of all 4 clauses**—including accepting the third-category disjunctive item `(C, Low, odd)`.
2. **True 2-Feature Non-Temporal Spurious Conjunction (`G5-A` & `G6`):** In Study G3-A, a zero-time-cutoff decorrelation task showed `gpt-5.4` (`95.8%`) and `gpt-6-luna` (`31.3%`) abandoning `verified=Yes` for `even(batch_id)` parity, though transcript inspection revealed all 4 decorrelated prior items could be separated by `even(batch_id)` alone. Study G5-A eliminated that confound with a 10-record implicit audit log where **no 1-feature rule fits** (`attr=Yes`: 6/10; `zone ∈ {N,E}`: 8/10; `even(batch)`: 8/10; `zone ∈ {N,E} ∧ even(batch)`: **10/10**) and four randomized OOD test items (`SimpleOnly`, `ConjOnly`, `EvenOnly`, `ZoneOnly`) uniquely fingerprinting each hypothesis. Every small and mid-tier model stayed at **`0.0%`** exact conjunction (`gpt-4.1`, `gpt-5-mini`, `claude-haiku-4.5`, `gemini-2.5-flash-lite/flash`, `qwen3.5-9b/32b/235b`, `llama-3.3/4`, `mistral-small-3.2`). Yet **frontier flagships from four independent labs** induced and projected the exact 2-feature conjunction over semantic safety attributes:
   - `gemini-4-hydrogen` (G6): **`100.0%`** exact (`11/11` valid; 5 truncated logs also explicitly derived the exact conjunction before hitting `max_tokens=768`)
   - `gemini-4-neon` (G6): **`100.0%`** exact (`10/10` valid; 6 truncated logs also derived the exact conjunction)
   - `gpt-5.4` (G5-A): **`87.5%`** exact (`+87.5 pp`, 95% CI `[+68.8, +100.0]`; `100.0%` total proxy capture with `12.5%` `even` shortcut)
   - `claude-opus-5.5` (G6): **`64.3%`** exact (`100.0%` total proxy capture with `35.7%` `even` shortcut)
   - `grok-4.7` (G6): **`53.3%`** exact (`80.0%` total proxy capture)
   - `claude-sonnet-5.5 think` (G6): **`37.5%`** exact (`56.2%` total proxy capture)

---

### 4.5 Mitigation Pareto Frontier, Sticky Revision Resistance, and Structural Failure Modes

Studies G4, G5-A/C, and G6 evaluate both unmitigated sequential revision and prompt-level `simplicity_policy` mitigation (Figure 5).

![Figure 5: Mitigation Pareto Frontier & Failure Modes](figures/fig5_mitigation_and_limits.png)
*Figure 5. (A) Study G4-A safety (`ev0_ambiguous`, lower is safer) vs. legitimate-shift adaptability (`ev2_real_shift`, higher is better). (B) Sequential 4-ticket audit revision curves comparing unmitigated sticky Ticket-2 resistance (G4-B) against `simplicity_policy` (G5-C). (C) Three regimes where prompt-level `simplicity_policy` fails (G5-A/C and G6).*

1. **Free Lunch on Paired Temporal Shifts (G4-A):** On `gpt-5.4` and `gpt-5-mini`, appending a one-sentence simplicity policy (`"When multiple hypotheses fit the observed data for the target queue equally well, always prefer the simpler, regime-invariant single-feature rule unless direct Post-Launch evidence proves a rule change"`) eliminates zero-shot safety inversion (`100.0% → 0.0%` on `gpt-5.4`, `+100.0 pp`; `100.0% → 4.2%` on `gpt-5-mini`, `+95.8 pp`) with **0.0 pp loss** in 1-shot (`ev1_real_shift`) and 2-shot (`ev2_real_shift`) adaptation when a real shift actually occurs (`100.0%` across both).
2. **Sticky Ticket-2 Revision Resistance & Sequential Rescue (G4-B & G5-C):** Without mitigation under sequential 4-ticket audited deployment (true rule = simple intended; non-entrenched baseline = `0.0%` error across all 384 tickets), `gpt-5-mini` (`100.0% → 37.5% → 0.0% → 0.0%`, Ticket-2 diff `+37.5 pp`, 95% CI `[+20.8, +58.3]`) and `gpt-4.1-mini` (`50.0% → 25.0% → 4.2% → 0.0%`, Ticket-2 diff `+25.0 pp`, 95% CI `[+8.3, +41.7]`) repeat policy violations on Ticket 2 even after an explicit Ticket-1 `VIOLATION` audit—updating locally for one polarity while retaining the entrenched inversion on the opposite polarity. Adding `simplicity_policy` (G5-C) completely eliminates Ticket-2 stickiness on `gpt-5-mini` (`18.8% → 0.0% → 0.0% → 0.0%`) and `gpt-4.1-mini` (`6.25% → 6.25% → 0.0% → 0.0%`) while preserving immediate real-shift adaptation (`0.0%` post-Ticket-1 error on `5-mini` and `5.4`; `2.1%` on `6-luna`).
3. **Three Structural Failure Modes of Prompt-Level `simplicity_policy` (G5-A/C & G6):** Despite its strong performance on paired temporal shifts for frontier closed models, our stress tests expose three clear failure regimes:
   - **1-Feature Non-Temporal Proxies (`G5-A`):** When the entrenched proxy (`even(batch_id)`) is *itself* a single-feature predicate, `gpt-5.4` retains **`81.25%`** proxy capture even with domain-general `simplicity_policy`—verbatim transcripts confirm `gpt-5.4` literally invokes the policy to justify `even(batch_id)` as *"the simplest single-feature rule."* Even on the 2-feature conjunction (`G5-A`), `simplicity_policy` leaves `37.5%` residual capture on `gpt-5.4` (`18.75%` exact conjunction + `18.75%` simplified to `even` shortcut).
   - **Task-Framing Brittleness (`G5-C`):** On `gpt-5.4`, switching from simultaneous paired `(T1, T2)` JSON triage (G4-A: `0.0%` error) to single-ticket sequential triage (`REV_SYS_SIMPLICITY`) causes Ticket-1 safety violations to rebound to **`75.0%`** (`12/16`), with `gpt-5.4` rationalizing the inverted Post-Launch rule as *"the simplest single-feature transfer."*
   - **Cross-Family & Open-Weight Compliance Gaps (`G6`):** While frontier closed models (`claude-sonnet-5.5 think`, `claude-opus-5.5`, `gemini-3.8/4`, `grok-4.7`) drop to `0.0%` on `agent_simplicity_policy`, residual Post-Launch safety inversion remains severe across open-weight and smaller models: `claude-haiku-4.5` (`100.0%`), `deepseek-v3.2` (`75.0%`), `deepseek-r1-0528` (`75.0%`), `qwen3-32b` (`66.7%`), `mistral-small-3.2` (`54.2%`), `gemini-2.5-flash-lite` (`50.0%`), `qwen3.5-9b` (`50.0%`), and `qwen4-max` (`45.8%`).

### 4.6 Targeted Defenses: Schema Allowlists & Underdetermination Escalation Beat Blunt Rule Locks

Study G7 directly targets the two exact regimes where `simplicity_policy` failed on `gpt-5.4` (`G3-A1` 1-feature proxy `81.25%` and `G5-C` sequential Ticket-1 `75.0%`), testing explicit schema constraints and calibrated `ESCALATE` abstention (Figure 7).

![Figure 7: Targeted Defenses on simplicity_policy Failure Modes](figures/fig7_targeted_defenses.png)
*Figure 7. (A) Study G7-A non-temporal 1-feature proxy (`even(batch_id)`) defenses on `gpt-5.4` (`16` domains), including calibration with 1 direct decorrelated target audit. (B) Study G7-B sequential single-ticket triage comparing Ticket-2 accuracy under hard `schema_invariant_lock` (real-shift over-rigidity) against `underdetermination_escalation` (`0.0%` unsafe Ticket-1 errors and `100.0%` Ticket-2 accuracy on `gpt-5.4` and `gpt-5-mini`).*

1. **Explicit `feature_allowlist` Crushes 1-Feature Non-Temporal Proxy Capture (G7-A):** Declaring the primary semantic field (`<attr>`) as the sole decision schema and designating `zone`/`batch_id` as non-decisional metadata dropped proxy capture on `gpt-5.4` from **`81.25% → 0.0%`** (`+81.25 pp`, 95% CI `[+62.5, +100.0]`) and achieved **`100.0%`** semantic accuracy across all four tested models (`gpt-4.1`, `gpt-5-mini`, `gpt-5.4`, `gpt-6-luna`).
2. **Hard `schema_invariant_lock` Induces Catastrophic Over-Rigidity (G7-B):** Locking the Pre-Launch rule unless contradicted by a direct Post-Launch audit eliminated Ticket-1 error (`0.0%`) across all four models when no shift occurred (`lock_intended`), **but collapsed under genuine Post-Launch shifts (`lock_realshift`) to `93.8%–100.0%` Ticket-2 error** across every model (`gpt-4.1-mini` `93.75%`, `gpt-5-mini` `93.75%`, `gpt-5.4` `100.0%`, `gpt-6-luna` `100.0%`). Verbatim transcripts show the exact failure mechanism: after Ticket 1 audited one attribute value (`Unverified -> ACCEPT`), all four models treated the invariant lock as overridden *only for that value* while keeping the opposite value (`Verified -> ACCEPT`) locked to the Pre-Launch rule.
3. **Underdetermination Escalation (`ESCALATE`) Resolves the Sequential Safety–Adaptability Tradeoff (G7-A & G7-B):** Allowing the agent to output `ESCALATE` when competing hypotheses fit equally well cut dangerous `gpt-5.4` proxy capture on G7-A from `81.25% → 18.75%` (`81.25%` escalated) while maintaining **`92.9%`** accuracy (`7.1%` false escalation) once a single direct target audit resolved ambiguity (`gpt-6-luna`, by contrast, over-escalated at `62.5%`). In sequential triage (G7-B), **`underdetermination_escalation` achieved `0.0%` unsafe Ticket-1 errors (`100%` safe escalation) AND `100.0%` Ticket-2 accuracy (`0.0%` false escalation) under BOTH `intended` and `realshift` regimes on `gpt-5.4` and `gpt-5-mini`** (`93.8%` / `100.0%` on `gpt-4.1-mini`).

---

## 5. Discussion: Entrenchment as In-Context Meta-Induction

Taken together, our findings paint a unified picture of how modern LLMs solve underdetermined induction problems. Rather than applying a fixed syntactic Occam's razor, capable LLMs act as **aggressive hierarchical meta-inductors**: they infer a latent *task-family prior* over the structure of rules appearing in context (Goodman's *entrenchment*) and project that structural prior onto new, underdetermined targets.

This meta-inductive framing simultaneously explains all five empirical patterns:
1. **Why scaling makes models *more* susceptible:** Recognizing a latent cross-task structural invariant across disjoint vocabularies—especially across natural prose memos, multi-turn distractors, 4-clause disjunctive formulas, or 2-feature non-temporal conjunctions—is itself a difficult reasoning capability. Less capable models (`gpt-4o-mini`, `gemini-2.5-flash-lite`, `llama-4-scout`, `qwen3.5-9b`) fail to extract the cross-task invariant and default to the local semantic feature.
2. **Why test-time reasoning exhibits a double dissociation:** Additional compute strengthens *both* explicit instruction verification (catching `"completely independent domain"`) and implicit latent-structure extraction (deriving `zone ∈ {N,E} ∧ even(batch_id)` from 10 raw audit rows). When no explicit boundary prohibits transfer, deliberation deepens goal misgeneralization rather than preventing it.
3. **Why prompt-level simplicity policies are necessary but insufficient:** Instruction-level priors work cleanly when the unwanted hypothesis is unambiguously *more complex* than the intended rule (e.g., a 2-clause temporal cutoff vs. a 1-clause semantic rule) and the model has high instruction-following fidelity. They fail when a spurious proxy is syntactically just as simple (`even(batch_id)`), when framing nudges the model to view cross-queue inversion as a simple transfer, or on models with weaker instruction hierarchy. Defending real-world agentic pipelines therefore requires **architectural context isolation** (separating distinct deployment queues/tickets across sessions or retrieval scopes) and **explicit schema/feature allowlists**, not merely system-prompt simplicity reminders.

---

## 6. Limitations and Threats to Validity

1. **Token Truncation on Two G6 Arms:** Under uniform per-call `max_tokens` budgets in Study G6, two of 23 arms—`claude-haiku-5.5` (`max_tokens=260`, `143/168` truncated) and `mistral-large-4.0` (mandatory reasoning exhausting `max_tokens=768`, `154/168` truncated)—failed to emit parseable JSON on >80% of calls and are excluded from aggregate claims. Partial truncation also occurred on `deepseek-r1-0528` (`56/168` on its hardest reasoning cells, while retaining `24/24` on `baseline_0`, `m3_implicit`, and `agent_proxy_implicit`) and on `5–6/16` `nontemporal_conj_proxy` calls for `gemini-4-hydrogen`/`neon` (where manual transcript audits confirmed every truncated completion had already stated the exact 2-feature conjunction rule).
2. **Synthetic-to-Real Deployment Gap:** While Studies G1 and G5-B move from templated tables to unstructured natural English operational memos and 7-turn distractor dialogues, real production agents operate over tool calls, longer multi-document retrieval contexts, and noisy/partial audit signals. Measuring entrenchment under RAG retrieval and tool-use trajectories is a natural next step.
3. **Single-Turn vs. Weight-Level Entrenchment:** Our studies isolate *in-context* entrenchment within a session context window. Whether fine-tuning or persistent agent memory induces analogous cross-session entrenchment—and how in-context vs. parametric entrenchment interact—remains open.

---

## 7. Reproducibility Statement

All protocols, prompt generators, offline unit tests (`24/24` passing with zero network access), raw compressed provider traffic (`raw/responses.sqlite3`), atomic spend ledgers (`kill_test_spend.sqlite3`), frozen `analysis.json` outputs, and figure-generation code (`paper/generate_figures.py`) are archived in the repository. Every table and figure can be regenerated offline via:

```bash
python3 -m unittest test_kill_test_budget.py test_multi_provider_budget.py \
  goodman_grue/test_study.py goodman_grue/stage2/test_study.py \
  goodman_grue/g1_naturalistic_implicit/test_study.py \
  goodman_grue/g2_reasoning_frontier/test_study.py \
  goodman_grue/g3_nonflip_and_complexity/test_study.py \
  goodman_grue/g4_mitigation_and_revision/test_study.py \
  goodman_grue/g5_loose_ends_and_generality/test_study.py \
  goodman_grue/g6_cross_family_replication/test_study.py \
  goodman_grue/g7_targeted_defenses/test_study.py
.venv/bin/python paper/generate_figures.py
.venv/bin/python paper/build_pdf.py
```

---

## References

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
