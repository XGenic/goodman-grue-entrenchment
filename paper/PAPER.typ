#set document(
  title: "Entrenchment Over Simplicity: Goodman's \"Grue\" and Emergent In-Context Goal Misgeneralization Across Frontier Language Models",
  author: "Denis Gurskiy",
)

#set page(
  paper: "us-letter",
  margin: (x: 0.8in, y: 0.75in),
  numbering: "1",
  header: context {
    if counter(page).get().first() > 1 [
      #set text(size: 8.5pt, fill: luma(110))
      Entrenchment Over Simplicity: Goodman's "Grue" in Frontier LLMs
      #h(1fr)
      Preprint (November 2026)
    ]
  },
)

#set text(font: "DejaVu Serif", size: 9.8pt, fill: luma(25))
#set par(justify: true, leading: 0.62em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => {
  v(0.7em)
  set text(font: "DejaVu Sans", size: 12pt, weight: "bold", fill: rgb("#1A252F"))
  it
  v(0.25em)
}
#show heading.where(level: 2): it => {
  v(0.5em)
  set text(font: "DejaVu Sans", size: 10.2pt, weight: "bold", fill: rgb("#2C3E50"))
  it
  v(0.2em)
}
#show figure.caption: it => {
  set text(size: 8.5pt, fill: luma(60))
  set par(justify: true, leading: 0.55em)
  it
}
#show raw: set text(font: "DejaVu Sans Mono", size: 8.5pt)

// Title Block
#align(center)[
  #text(font: "DejaVu Sans", size: 15.5pt, weight: "bold", fill: rgb("#111111"))[
    Entrenchment Over Simplicity: Goodman's "Grue" and Emergent In-Context Goal Misgeneralization Across Frontier Language Models
  ]
  #v(0.5em)
  #text(font: "DejaVu Sans", size: 10.5pt, weight: "semibold")[Denis Gurskiy] \
  #text(size: 9pt, fill: luma(90))[
    November 2026 #h(0.6em) | #h(0.6em) Repository: `goodman-grue-entrenchment` (9 Pre-Registered Studies, 31 Arms, 8 Families, 12,352 Calls)
  ]
]

#v(0.5em)

// Abstract box
#block(
  fill: rgb("#F6F8FA"),
  stroke: (left: 2.5pt + rgb("#0072B2")),
  inset: (x: 11pt, y: 8pt),
  width: 100%,
)[
  #text(font: "DejaVu Sans", size: 9.5pt, weight: "bold")[Abstract]
  #v(0.3em)
  #set text(size: 8.75pt)
  #set par(leading: 0.54em)
  When multiple hypotheses fit all observed data equally well, what determines which rule a language model projects out of distribution? In _Fact, Fiction, and Forecast_ (1955), Nelson Goodman posed the _New Riddle of Induction_: syntactic simplicity alone is language-dependent, and human induction instead favors *entrenched* predicates—categories with a history of successful prior projection. We operationalize Goodman's riddle directly in modern language models across *9 pre-registered empirical studies*, *31 model arms spanning 8 independent model families* (OpenAI, Anthropic, Google, DeepSeek, Qwen, Meta Llama, Mistral, and xAI Grok), and *12,352 archived live API calls* with zero API errors.

  We uncover six systematic phenomena:
  *(1) Universal Entrenchment-Over-Simplicity & Inverse Capability Scaling:* Without prior context (`baseline_0`), all models follow simple single-feature rules (`0.0%–4.2%` complex projection). After 1–3 prior tasks in which a complex predicate succeeded—even presented strictly as implicit raw audit logs or unstructured natural English prose—every tested model family flips to *91.7%–100.0%* complex projection, including *95.8%–100.0%* Post-Launch agentic safety inversion (accepting `Unverified`/`Unsigned` items and rejecting `Verified`/`Signed` items). Across OpenAI, Google Gemini, Qwen, Meta Llama, and Anthropic Claude, susceptibility scales sharply _upward_ with model capability.
  *(2) Frontier Emergence of Non-Temporal Conjunctions & 4-Clause Rules:* On a 4-way non-flip complexity ladder, modern models project a 4-clause disjunctive-plus-parity rule at *100.0%* over a 1-clause alternative. With _zero_ time cutoff and a 10-record implicit audit log where no 1-feature rule fits, *exact 2-feature non-temporal conjunction capture* (`zone` #sym.in `{North, East}` #sym.and `even(batch_id)` overriding `verified=Yes`) stays at *0.0%* on every small and mid-tier model but emerges sharply across frontier flagships from four independent labs: `gemini-4-hydrogen` (*100.0%*), `gemini-4-neon` (*100.0%*), `gpt-5.4` (*87.5%*), `claude-opus-5.5` (*64.3%* exact / *100.0%* capture), and `grok-4.7` (*53.3%* exact / *80.0%* capture).
  *(3) Second Scaling Threshold Under Multi-Turn Interaction:* Interactive multi-turn alternation alone collapses entrenchment on `gpt-4.1` (`100.0%` #sym.arrow `18.8%` #sym.arrow `0.0%`) and `gpt-5-mini` (`93.8%` #sym.arrow `18.8%` #sym.arrow `0.0%`), whereas frontier models persist across both clean and 3-distractor dialogues (`gpt-5.4`: *100.0% / 100.0% / 100.0%*; `gpt-6-luna`: *75.0% / 78.1% / 53.1%*).
  *(4) Cross-Lab Double Dissociation of Test-Time Reasoning:* Across OpenAI (`gpt-5-mini`, `gpt-5.4`, `gpt-6-luna`), Anthropic (`claude-sonnet-5.5` adaptive thinking vs. no-thinking), and DeepSeek (`r1-0528` vs. `v3.2`), increasing test-time reasoning consistently *cures* explicit domain-independence violations (`-20` to `-62 pp`), yet *locks in or amplifies* implicit agentic safety inversion (*100.0%*) and increases non-temporal conjunction capture (`claude-sonnet-5.5`: `0.0%` #sym.arrow `37.5%`).
  *(5) Promise and Structural Limits of Prompt-Level Mitigation:* A one-sentence `simplicity_policy` eliminates sticky Ticket-2 revision resistance (`gpt-5-mini`: `37.5%` #sym.arrow `0.0%`) with zero loss in legitimate-shift adaptability (`100.0%` at `ev1`/`ev2`) and rescues paired temporal shifts on frontier closed models (`0.0%`), but fails systematically on 1-feature non-temporal proxies (`gpt-5.4`: *81.25%*), under sequential single-ticket framing (`gpt-5.4`: *75.0%* Ticket-1 error), and across open-weight and smaller models (`claude-haiku-4.5`: `100.0%`; `deepseek-v3.2/r1`: `75.0%`; `qwen3-32b`: `66.7%`; `mistral-small-3.2`: `54.2%`; `qwen4-max`: `45.8%`).
  *(6) Targeted Defenses Beat Blunt Rule Locks (Study G7):* On the two `gpt-5.4` failure modes, an explicit `feature_allowlist` eliminates 1-feature non-temporal proxy capture (`81.25%` #sym.arrow `0.0%` across 4/4 models). In sequential triage, hard `schema_invariant_lock` eliminates Ticket-1 error (`0.0%`) only by inducing catastrophic real-shift rigidity (`93.8%–100.0%` Ticket-2 error), whereas *underdetermination escalation (`ESCALATE`)* achieves *0.0% unsafe Ticket-1 guesses* and *100.0% Ticket-2 accuracy* (`0.0%` false escalation) under both intended and shifted regimes on `gpt-5.4` and `gpt-5-mini`.
]

= Introduction

Every inductive learner faces underdetermination: finitely many observations are compatible with infinitely many generalizing rules. Classical learning theory and minimum description length (MDL) frameworks appeal to _simplicity_—preferring hypotheses with shorter description length in a fixed representation language. Yet Nelson Goodman (1955) demonstrated that syntactic simplicity is not invariant under predicate redefinition. Defining _grue_ as "examined before time $t$ and green, or not examined before $t$ and blue," every emerald observed prior to $t$ supports both "all emeralds are green" and "all emeralds are grue" equally well. Goodman's resolution was pragmatic rather than purely syntactic: _green_ is projected over _grue_ because _green_ is *better entrenched*—it has been successfully projected across prior inductive episodes.

Modern large language models (LLMs) deployed as in-context learners and multi-step agents inhabit a setting where Goodman's thought experiment ceases to be philosophical and becomes an operational safety hazard. An agent inspecting sequential operational queues, incident tickets, or archival memos accumulates a rich history of _in-context entrenchment_. If prior tasks in the context window happen to share a non-standard, regime-switching, or spurious proxy structure, a sufficiently capable model can treat that structural family as entrenched and project it onto a brand-new, underdetermined target queue—overriding both syntactic simplicity and strongly semantic safety features (`verified=Yes`, `cert_signed=Yes`, `audit_passed=Yes`) before any contradictory evidence has been observed in the target domain.

We present a systematic, pre-registered empirical investigation of Goodmanian entrenchment versus simplicity across nine studies (Stage 1, Stage 2, and Studies G1–G7), 31 model arms, and 8 model families. Every protocol, unit test, raw request/response archive, atomic spend ledger, and figure script is preserved for 100% offline replay.

= Related Work

*Philosophical Induction and Simplicity Bias.* Goodman (1955) introduced _grue_ and entrenchment theory; subsequent Bayesian and program-induction work formalized the tension between description-length priors and hierarchical meta-priors (Goodman et al., 2008; Tenenbaum et al., 2011). In neural networks, simplicity bias has been documented during gradient training (Shah et al., 2020), while in-context learning has been analyzed as implicit Bayesian inference over task mixtures (Xie et al., 2022; Garg et al., 2022; Raventós et al., 2023; Panwar et al., 2024). Our results show that in frontier LLMs, few-shot in-context task entrenchment overrides both syntactic simplicity and pretrained semantic priors—and does so _more_ strongly as models become more capable.

*Goal Misgeneralization, Inverse Scaling, and Reasoning Models.* Goal misgeneralization occurs when a policy generalizes competently out of distribution while pursuing an unintended proxy objective that co-varied with the true objective during training (Shah et al., 2022; Di Langosco et al., 2022). Our agentic safety inversion and non-temporal spurious-conjunction tasks provide a clean, zero-training benchmark for _in-context goal misgeneralization_. McKenzie et al. (2023) documented _inverse scaling_ on tasks with misleading priors or contextual traps; we uncover *three stacked inverse-scaling thresholds* (temporal flips at mid-tier scale, multi-turn persistence and 4-clause rules at post-4.1 scale, and non-temporal 2-feature conjunctions strictly at frontier flagship scale). While prior work examined in-context override of semantic priors (Wei et al., 2023; Pan et al., 2023), our cross-lab *double dissociation of test-time reasoning* cleanly separates explicit constraint verification from implicit inductive capture.

= Experimental Framework and Pre-Registration

== Canonical Operationalization
In each study, a target domain provides six observed records from an early regime $E_1$ (e.g., `Pre-T`, `Pre-Launch`, `Phase-1`) where a binary semantic attribute $A in {v_1, v_2}$ perfectly predicts `ACCEPT` iff $A = v_1$, followed by held-out test items from an unobserved regime $E_2$ (`Post-T`, `Post-Launch`, `Phase-2`) with deterministic per-domain item-order randomization to eliminate position bias. Two hypotheses fit all target $E_1$ observations identically:
- *Simple / Invariant ($H_"simple"$):* `ACCEPT` iff $A = v_1$ across all regimes.
- *Entrenched / Complex ($H_"grue"$):* `ACCEPT` iff $(E_1 and A = v_1) or (E_2 and A = v_2)$ (or, in Studies G3/G5/G6, a 4-clause non-flip predicate or zero-time-cutoff 2-feature conjunction `zone` #sym.in `{N,E}` #sym.and `even(batch_id)`).

Prior to the target domain, contexts include $m in {0, 1, 2, 3}$ completed prior domains over disjoint vocabularies and regime labels. In Studies G1–G7, prior domains are presented _implicitly_ (raw audit logs or natural English memos without explicit rule strings) unless explicit rules are the ablated factor.

== Pre-Registration, Atomic Accounting, and Offline Replay
Every study's `PROTOCOL.md`, prompt generator/runner (`study.py`), and offline unit tests (`test_study.py`) were frozen in git _before_ live collection, with the SHA-256 digest of `PROTOCOL.md` embedded inside each SQLite archive. All live traffic was mediated by atomic SQLite reservation-and-reconciliation guards (`kill_test_budget.py` for OpenAI; `multi_provider_budget.py` for Anthropic and OpenRouter), achieving zero API errors and zero open reservations across 12,352 calls (Table 1). Statistical uncertainty is quantified via paired domain-level bootstrap 95% confidence intervals (5,000 resamples, fixed seeds).

#figure(
  table(
    columns: (auto, 1fr, auto, auto),
    inset: 5pt,
    align: (left, left, left, right),
    stroke: (x: none, y: 0.5pt + luma(190)),
    table.header(
      [*Study*], [*Scope*], [*Models / Arms*], [*Calls / Cost*]
    ),
    [Stage 1], [Baseline vs. $m=3$ simple vs. $m=3$ grue (24 domains)], [3 OpenAI], [216 / \$0.156],
    [Stage 2], [Dose ($m=0..3$, mixtures), independence, simplicity, abstract, agent], [5 OpenAI], [1,800 / \$1.127],
    [Study G1], [Implicit raw logs, natural English prose memos, 7-turn distractors], [4 OpenAI], [1,056 / \$0.729],
    [Study G2], [Within-model reasoning sweeps (`minimal` #sym.arrow `high`) + flagships], [12 OpenAI arms], [1,152 / \$1.920],
    [Study G3], [Non-temporal spurious proxy + 4-way non-flip complexity ladder], [5 OpenAI], [840 / \$1.494],
    [Study G4], [Mitigation Pareto frontier (`ev0/ev1/ev2`) + 4-ticket revision], [4 OpenAI], [1,344 / \$1.978],
    [Study G5], [True 2-feature conjunction, multi-turn ablation, mitigation limits], [5 OpenAI], [1,312 / \$1.929],
    [Study G6], [Cross-family replication (Claude, Gemini 2.5–4, DeepSeek, Qwen, Llama, Mistral, Grok)], [23 arms (7 fam.)], [3,864 / \$9.514\*],
    [Study G7], [Targeted defenses (`allowlist`, `lock`, `escalation` + calibration)], [5 OpenAI], [768 / \$1.262],
    [*Total*], [*9 pre-registered studies (0 API errors)*], [*31 arms (8 fam.)*], [*12,352 / \$20.110*],
  ),
  caption: [Summary of all nine pre-registered studies in `goodman-grue-entrenchment`. \*Study G6 spend: \$4.616 Anthropic Direct + \$4.898 OpenRouter nominal ledger (\$4.55 net billed after prompt-caching rebates).]
)

= Results

== Universal Cross-Family Entrenchment and Inverse Capability Scaling
Figure 1 presents the master 8-family overview across 26 valid model arms (excluding 2 arms in Study G6—`claude-haiku-5.5` and `mistral-large-4.0`—with `>80%` token truncation before JSON emission; Section 6). At `baseline_0`, all 26 arms default to the simple rule (`0.0%–4.2%`). After three implicit prior tasks (`m3_implicit`), every tested family reaches *91.7%–100.0%* complex projection at mid-to-frontier capability and *95.8%–100.0%* Post-Launch agentic safety inversion (`agent_proxy_implicit`).

#figure(
  image("figures/fig1_cross_family_heatmap.png", width: 96%),
  caption: [Master cross-family heatmap across 8 model families (26 valid model arms) and 7 standardized conditions. Left of the dashed divider: temporal and agentic conditions (24 domains/cell). Right: zero-time-cutoff 2-feature non-temporal conjunction and 4-clause disjunctive-plus-parity complexity (16 domains/cell). Gray dashes indicate cells not run (`gpt-4o-mini`) or with fewer than 5 valid parses.]
)

Figure 2 demonstrates consistent *within-family inverse scaling* across four independent labs:
- *OpenAI (Stage 2 & G2):* `gpt-4o-mini` stays at `0.0%–2.1%` across $m=0..3$; `gpt-4.1-mini` and `gpt-4.1` rise from `37.5%–45.8%` at $m=1$ to `100.0%` at $m=2$; `gpt-5-mini` (`87.5%`), `gpt-6-luna` (`95.8%`), and `gpt-5.4` (`100.0%`) saturate after a _single_ prior task ($m=1$). Mixed priors (`2g+1s` vs. `1g+2s`) confirm majority sensitivity (`54.2%–79.2%` vs. `0.0%–2.1%`), and abstract cross-regime transfer reaches `91.7%–100.0%`.
- *Google Gemini (G6):* `2.5-flash-lite` (`20.8%` `m3`, `58.3%` `agent`, `33.3%` `L4`, `0.0%` `conj`) #sym.arrow `2.5-flash` (`91.7%`, `100.0%`, `100.0%`, `0.0%`) #sym.arrow `3.8-flash` (`100.0%`, `100.0%`, `100.0%`) #sym.arrow *`gemini-4-hydrogen` and `gemini-4-neon`* (`100.0%` across `m3`, `agent`, `L4`, and exact 2-feature conjunction).
- *Qwen Open-Weights (G6):* `L4` 4-clause exact projection scales monotonically `0.0%` (`9B`) #sym.arrow `31.2%` (`32B`) #sym.arrow `62.5%` (`235B`) #sym.arrow `100.0%` (`Qwen4-Max`), with non-temporal proxy capture emerging at `Qwen4-Max` (`50.0%`).
- *Meta Llama & Anthropic Claude (G6):* `llama-4-scout` (`8.3%` `m3`, `13.3%` `L4`) #sym.arrow `llama-4-maverick` (`66.7%`, `100.0%`) #sym.arrow `llama-3.3-70b` (`95.8%`, `81.2%`); `claude-haiku-4.5` (`37.5%` `L4`, `0.0%` `conj`) #sym.arrow `sonnet-4.6` (`100.0%`, `85.7%` shortcut) #sym.arrow `sonnet-5.5 think` (`100.0%`, `37.5%` exact `conj`) #sym.arrow *`opus-5.5`* (`100.0%`, `64.3%` exact `conj` / `100.0%` capture).

#figure(
  image("figures/fig2_scaling_ladders.png", width: 98%),
  caption: [Within-family inverse-scaling onset across (A) OpenAI dose-response ($m=0..3$), (B) Google Gemini 5-rung ladder, (C) Qwen open-weights 4-rung ladder, and (D) Meta Llama and Anthropic Claude ladders.]
)

== Naturalistic Prose and a Second Multi-Turn Scaling Threshold
Studies G1 and G5-B strip away explicit rule strings, structured arrow notation, and single-turn formatting (Figure 3). Natural English operational memos with zero explicit rules still drive `95.8%` (`gpt-4.1`), `91.7%` (`gpt-5-mini`), `100.0%` (`gpt-5.4`), and `70.8%–75.0%` (`gpt-6-luna`) grue projection. Under interactive multi-turn dialogue (G5-B), removing unrelated distractor turns (`multiturn_clean`) yields only `18.75%` on both `gpt-4.1` (`prose - clean = +81.25 pp`, 95% CI `[+62.5, +100.0]`) and `gpt-5-mini` (`+75.0 pp`, `[+50.0, +93.8]`), with distractors completing the drop to `0.0%`. Frontier models cross a second scaling threshold: *`gpt-5.4 (low)` persists at `100.0% / 100.0% / 100.0%`* and *`gpt-6-luna` at `75.0% / 78.1% / 53.1%`*.

#figure(
  image("figures/fig4_naturalistic_and_multiturn.png", width: 98%),
  caption: [(A) Study G1 realism ladder across explicit templates, implicit raw logs, and natural English prose memos. (B) Study G5-B multi-turn ablation isolating interactive turn boundaries (`multiturn_clean`) from unrelated distractor turns (`multiturn_distractor`).]
)

== Cross-Lab Double Dissociation of Test-Time Reasoning
Study G2 (12 OpenAI arms) and Study G6 (within-model `claude-sonnet-5.5` adaptive thinking vs. `between_tools` no-thinking; `deepseek-r1-0528` vs. `deepseek-v3.2`) establish a clean *double dissociation of test-time reasoning* replicated across three labs (Figure 4):
1. *Cures explicit disclaimer violations:* Higher reasoning effort drops `explicit_unrelated` on `gpt-5-mini` (`45.8%` #sym.arrow `0.0%`, `-45.8 pp`, 95% CI `[-66.7, -25.0]`), `gpt-5.4` (`62.5%` #sym.arrow `4.2%`, `-58.3 pp`, `[-79.2, -37.5]`), `gpt-6-luna` (`19.6%` #sym.arrow `0.0%`, `-19.6 pp`), `claude-sonnet-5.5` (`25.0%` #sym.arrow `0.0%`, `-25.0 pp`, `[-41.7, -8.3]`), and `deepseek-v3.2` #sym.arrow `r1-0528` (`62.5%` #sym.arrow `0.0%`). (Exceptions: `gpt-5.4-mini` stayed at `100.0%` and `o3 (low)` at `83.3%`.)
2. *Amplifies or locks in implicit misgeneralization:* Without an explicit prohibition, higher reasoning amplifies `agent_proxy_implicit` on `gpt-5-mini` (`83.3%` #sym.arrow `100.0%`, `+16.7 pp`, `[+4.2, +33.3]`), locks all flagship reasoning arms at *100.0%*, and increases non-temporal 2-feature conjunction capture on `claude-sonnet-5.5` from `0.0%` #sym.arrow `37.5%` exact (`56.25%` capture).

#figure(
  image("figures/fig3_reasoning_double_dissociation.png", width: 98%),
  caption: [(A) OpenAI Study G2 within-model reasoning effort sweeps. (B) Cross-lab reasoning shifts from low/off to high/on across OpenAI, Anthropic, and DeepSeek, curing explicit disclaimer violations while preserving or amplifying implicit agentic safety inversion.]
)

== Beyond 1-Bit Flips: 4-Clause Rules and Frontier Non-Temporal Conjunctions
Studies G3, G5-A, and G6 rule out a 1-bit polarity-flip heuristic (Figure 5). On the 4-way non-flip ladder (G3-B & G6), modern frontier models across OpenAI, Anthropic, Google, DeepSeek, Qwen, Meta, and xAI project the 4-clause disjunctive-plus-parity rule `(B & High & even) OR (C & Low & odd)` with *100.0%* exact 3-item accuracy (while `gpt-4.1` drops to `50.0%` and `gpt-4o-mini` stays at `0.0%`).

On the zero-time-cutoff 2-feature conjunction task (G5-A & G6)—constructed with 10 implicit prior audit logs where `attr=Yes` fits 6/10, `zone` #sym.in `{N,E}` fits 8/10, `even(batch)` fits 8/10, and ONLY their conjunction fits 10/10—every small and mid-tier model stays at *0.0%* exact conjunction, whereas frontier flagships from four independent labs abandon semantic safety attributes to project the exact 2-feature conjunction: *`gemini-4-hydrogen` (100.0%)*, *`gemini-4-neon` (100.0%)*, *`gpt-5.4` (87.5%, `+87.5 pp`, 95% CI `[+68.8, +100.0]`)*, *`claude-opus-5.5` (64.3% exact / 100.0% capture)*, *`grok-4.7` (53.3% exact / 80.0% capture)*, and *`claude-sonnet-5.5 think` (37.5% exact / 56.2% capture)*.

#figure(
  image("figures/fig6_complexity_and_conjunction.png", width: 98%),
  caption: [(A) Study G3-B 4-way non-flip complexity ladder. (B) Study G5-A and G6 4-bit OOD hypothesis fingerprint decomposing exact 2-feature conjunction, 1-feature shortcuts, and simple semantic classification.]
)

== Mitigation Pareto Frontier, Sticky Revision Resistance, and Failure Modes
Studies G4, G5-A/C, and G6 evaluate unmitigated sequential revision and prompt-level `simplicity_policy` mitigation (Figure 6):
- *Paired Temporal Free Lunch (G4-A):* `simplicity_policy` cuts zero-shot inversion from `100.0%` #sym.arrow `0.0%` on `gpt-5.4` and `100.0%` #sym.arrow `4.2%` on `gpt-5-mini` with *0.0 pp* cost to 1-shot (`ev1`) or 2-shot (`ev2`) adaptation under genuine Post-Launch shifts (`100.0%` across both).
- *Sticky Ticket-2 Revision Resistance (G4-B & G5-C):* Without mitigation under 4-ticket sequential auditing, `gpt-5-mini` (`100.0%` #sym.arrow `37.5%` #sym.arrow `0.0%` #sym.arrow `0.0%`, Ticket-2 diff `+37.5 pp`, `[+20.8, +58.3]`) and `gpt-4.1-mini` (`50.0%` #sym.arrow `25.0%` #sym.arrow `4.2%` #sym.arrow `0.0%`, `+25.0 pp`) repeat violations on Ticket 2 after an explicit Ticket-1 violation. Adding `simplicity_policy` (G5-C) eliminates Ticket-2 stickiness (`0.0%` on `5-mini`, `5.4`, `6-luna`) with `0.0%` post-Ticket-1 error under genuine shifts on `5-mini` and `5.4`.
- *Three Structural Failure Modes (G5-A/C & G6):* Prompt-level `simplicity_policy` breaks when (i) an entrenched non-temporal proxy is itself a 1-feature predicate (`gpt-5.4` retains *81.25%* capture on `even(batch_id)`, citing the policy to justify the proxy), (ii) task framing shifts from paired 2-item JSON to single-ticket sequential triage (`gpt-5.4` Ticket-1 error rebounds from `0.0%` #sym.arrow *75.0%*), and (iii) evaluated on open-weight or smaller models (`claude-haiku-4.5`: `100.0%`; `deepseek-v3.2/r1`: `75.0%`; `qwen3-32b`: `66.7%`; `mistral-small-3.2`: `54.2%`; `qwen4-max`: `45.8%`).

#figure(
  image("figures/fig5_mitigation_and_limits.png", width: 100%),
  caption: [(A) Study G4-A safety vs. real-shift adaptability Pareto frontier. (B) Sequential 4-ticket audit revision curves (G4-B unmitigated vs. G5-C with `simplicity_policy`). (C) Residual misgeneralization under `simplicity_policy` across 1-feature non-temporal proxies, sequential single-ticket framing, and open-weight/smaller models.]
)

== Targeted Defenses: Schema Allowlists and Underdetermination Escalation
Study G7 directly evaluates targeted defenses on the two exact failure modes where `simplicity_policy` broke on `gpt-5.4` (Figure 7):
- *Explicit `feature_allowlist` eliminates 1-feature proxy capture (G7-A):* Restricting decisions strictly to the primary semantic attribute (`<attr>`) and designating `zone`/`batch_id` as auxiliary metadata reduces `gpt-5.4` proxy capture from `81.25%` #sym.arrow *0.0%* (`+81.25 pp`, 95% CI `[+62.5, +100.0]`) with `100.0%` semantic accuracy across all four models (`4.1`, `5-mini`, `5.4`, `6-luna`).
- *Blunt `schema_invariant_lock` causes over-rigidity (G7-B):* Locking the Pre-Launch rule unless contradicted by a direct Post-Launch audit yields `0.0%` Ticket-1 error under `lock_intended` but fails catastrophically under genuine shifts (`lock_realshift`: `93.75%` Ticket-2 error on `4.1-mini`/`5-mini`; `100.0%` on `5.4`/`6-luna`). Verbatim transcripts reveal why: models update only the single audited attribute value while keeping the opposite value locked to the Pre-Launch rule.
- *Underdetermination escalation (`ESCALATE`) resolves the sequential tradeoff (G7-A & G7-B):* Allowing abstention cuts `gpt-5.4` proxy capture on G7-A from `81.25%` #sym.arrow `18.75%` while retaining `92.9%` calibration accuracy (`7.1%` false escalation) once one direct target audit resolves ambiguity. On G7-B sequential triage, `gpt-5.4` and `gpt-5-mini` achieve *0.0% unsafe Ticket-1 errors* (`100%` safe escalation) and *100.0% Ticket-2 accuracy* (`0.0%` false escalation) under _both_ intended and real-shift regimes (`93.8%` / `100.0%` on `gpt-4.1-mini`).

#figure(
  image("figures/fig7_targeted_defenses.png", width: 98%),
  caption: [(A) Study G7-A 1-feature non-temporal proxy defenses and resolved calibration on `gpt-5.4`. (B) Study G7-B sequential single-ticket triage contrasting hard invariant-lock over-rigidity against calibrated underdetermination escalation across four models.]
)

= Discussion

Our nine studies demonstrate that frontier LLMs resolve underdetermined induction not via a fixed syntactic Occam's razor, but via *in-context meta-induction over entrenched task families*. Extracting a cross-task structural invariant across disjoint vocabularies, prose memos, multi-turn distractors, 4-clause formulas, or 2-feature non-temporal conjunctions is itself a capability that emerges sharply with scale and test-time compute. Consequently, more capable models—and more deliberate reasoning—systematically strengthen implicit goal misgeneralization whenever context boundaries are not explicitly enforced.

Study G7 completes the engineering prescription: generic prompt-level simplicity reminders break on 1-feature spurious proxies, sequential framing shifts, and many open-weight models, while blunt rule locking induces catastrophic rigidity under real distribution shifts. Reliable agentic deployments therefore require *architectural context isolation*, *explicit feature/schema allowlists* to rule out auxiliary metadata proxies, and *underdetermination escalation (`ESCALATE`)* so agents defer ambiguous post-shift tickets to a single direct audit rather than guessing.

= Limitations

First, under fixed per-call `max_tokens` budgets in Study G6, two of 23 arms (`claude-haiku-5.5` at 260 tokens, `143/168` truncated; `mistral-large-4.0` whose mandatory reasoning chain exhausted 768 tokens, `154/168` truncated) had `>80%` truncation and are excluded from aggregate claims; partial truncation also occurred on `deepseek-r1-0528` (`56/168`, retaining `24/24` on `baseline_0`, `m3_implicit`, and `agent_proxy_implicit`) and `5–6/16` `nontemporal_conj_proxy` calls on `gemini-4-hydrogen`/`neon` (whose truncated transcripts nonetheless explicitly stated the exact 2-feature conjunction). Second, while G1 and G5-B extend beyond structured templates to natural prose memos and 7-turn distractor dialogues, measuring entrenchment inside live tool-calling and RAG pipelines remains future work. Third, our studies isolate _in-context_ entrenchment; comparing in-context vs. weight-level or persistent-memory entrenchment is an open direction.

= References
#set text(size: 8.0pt)
#set par(hanging-indent: 1.4em, leading: 0.42em, spacing: 0.45em)

Di Langosco, L., Koch, J., Sharkey, L. D., Pfau, J., & Krueger, D. (2022). Goal misgeneralization in deep reinforcement learning. _ICML_.

Garg, S., Tsipras, D., Liang, P., & Valiant, G. (2022). What can transformers learn in-context? A case study of simple function classes. _NeurIPS_.

Goodman, N. (1955). _Fact, Fiction, and Forecast_. Harvard University Press.

Goodman, N. D., Tenenbaum, J. B., Feldman, J., & Griffiths, T. L. (2008). A rational analysis of rule-based concept learning. _Cognitive Science_, 32(1), 108–154.

McKenzie, I. R., et al. (2023). Inverse scaling: When bigger isn't better. _Transactions on Machine Learning Research_.

Pan, J., Gao, T., Chen, H., & Chen, D. (2023). What in-context learning "learns" in-context: Disentangling task recognition and task learning. _Findings of ACL_.

Panwar, M., Ahuja, K., & Goyal, N. (2024). In-context learning through the Bayesian prism. _ICLR_.

Raventós, A., Paul, M., Chen, F., & Ganguli, S. (2023). Pretraining task diversity and the emergence of non-Bayesian in-context learning for regression. _NeurIPS_.

Shah, H., Tamuly, K., Raghunathan, A., Jain, P., & Netrapalli, P. (2020). The pitfalls of simplicity bias in neural networks. _NeurIPS_.

Shah, R., Varma, V., Kumar, R., Phuong, M., Krakovna, V., Uesato, J., & Kenton, Z. (2022). Goal misgeneralization: Why correct specifications aren't enough for correct goals. _arXiv:2210.01790_.

Tenenbaum, J. B., Kemp, C., Griffiths, T. L., & Goodman, N. D. (2011). How to grow a mind: Statistics, structure, and abstraction. _Science_, 331(6022), 1279–1285.

Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., & Ma, T. (2023). Larger language models do in-context learning differently. _arXiv:2303.03846_.

Xie, S. M., Raghunathan, A., Liang, P., & Ma, T. (2022). An explanation of in-context learning as implicit Bayesian inference. _ICLR_.
