#set document(
  title: "Entrenchment Over Simplicity: Goodman's \"Grue\" and In-Context Proxy Misgeneralization Under Distribution Shift",
  author: "Denis Gurskiy",
)

#set page(
  paper: "us-letter",
  margin: (x: 0.78in, y: 0.72in),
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

#set text(font: "DejaVu Serif", size: 9.6pt, fill: luma(25))
#set par(justify: true, leading: 0.60em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => {
  v(0.65em)
  set text(font: "DejaVu Sans", size: 11.8pt, weight: "bold", fill: rgb("#1A252F"))
  it
  v(0.22em)
}
#show heading.where(level: 2): it => {
  v(0.45em)
  set text(font: "DejaVu Sans", size: 10.0pt, weight: "bold", fill: rgb("#2C3E50"))
  it
  v(0.18em)
}
#show figure.caption: it => {
  set text(size: 8.3pt, fill: luma(60))
  set par(justify: true, leading: 0.52em)
  it
}
#show raw: set text(font: "DejaVu Sans Mono", size: 8.2pt)

// Title Block
#align(center)[
  #text(font: "DejaVu Sans", size: 15pt, weight: "bold", fill: rgb("#111111"))[
    Entrenchment Over Simplicity: Goodman's "Grue" and In-Context Proxy Misgeneralization Under Distribution Shift
  ]
  #v(0.45em)
  #text(font: "DejaVu Sans", size: 10.3pt, weight: "semibold")[Denis Gurskiy] \
  #text(size: 8.8pt, fill: luma(90))[
    November 2026 #h(0.6em) | #h(0.6em) Repository: `goodman-grue-entrenchment` (9 Prospectively Specified Studies, 31 Arms, 8 Families, 12,352 Calls)
  ]
]

#v(0.45em)

// Concise ~280-word Abstract box
#block(
  fill: rgb("#F6F8FA"),
  stroke: (left: 2.5pt + rgb("#0072B2")),
  inset: (x: 11pt, y: 9pt),
  width: 100%,
)[
  #text(font: "DejaVu Sans", size: 9.3pt, weight: "bold")[Abstract]
  #v(0.25em)
  #set text(size: 9.0pt)
  #set par(leading: 0.54em)
  When multiple hypotheses fit every observed record equally well, what determines which rule a language model projects out of distribution? In _Fact, Fiction, and Forecast_ (1955), Nelson Goodman posed the _New Riddle of Induction_: syntactic simplicity is language-dependent, and inductive learners instead favor *entrenched* predicates—categories with a history of successful prior projection. Under genuine underdetermination without an explicit domain-independence guarantee, transferring a structural rule that succeeded across recent prior tasks is not inherently irrational. In operational deployments where shared context windows aggregate distinct historical queues, however, this context-driven transfer can collide with intended policy, causing models to override semantic safety attributes such as `verified=Yes` or `cert_signed=Yes`.

  We investigate this phenomenon across nine prospectively specified studies (frozen in local git before live calls), 31 model arms spanning eight model families, and 12,352 archived API calls (with individual model-by-condition cells comprising 16 or 24 distinct domains). Entrenchment-driven proxy misgeneralization appears across all eight tested model families—driving peak Post-Launch agentic safety inversion from 0.0%–4.2% at baseline to 95.8%–100.0% after implicit prior logs—exhibits capability-associated increases in susceptibility, and persists across natural English memos and multi-turn distractor dialogues. On frontier models, the effect generalizes beyond binary temporal flips to four-clause disjunctive-plus-parity rules and zero-time-cutoff two-feature non-temporal conjunctions. Within-model sweeps reveal divergent effects of test-time reasoning: greater deliberation reduces explicit domain-independence violations while preserving or amplifying implicit proxy transfer. Finally, generic prompt-level simplicity instructions fail on single-feature non-temporal proxies, sequential single-ticket triage, and several smaller or open-weight models, while blunt rule locking induces severe real-shift rigidity; by contrast, explicit feature allowlists and prescribed underdetermination-escalation policies mitigate both failure modes.
]

= Introduction

Every inductive learner faces underdetermination: finitely many observations are compatible with infinitely many generalizing rules. Classical learning theory and minimum description length (MDL) frameworks appeal to _simplicity_—preferring hypotheses with shorter description length in a fixed representation language. Yet Nelson Goodman (1955) demonstrated that syntactic simplicity is not invariant under predicate redefinition. Defining _grue_ as "examined before time $t$ and green, or not examined before $t$ and blue," every emerald observed prior to $t$ supports both "all emeralds are green" and "all emeralds are grue" equally well. Goodman's resolution was pragmatic rather than purely syntactic: _green_ is projected over _grue_ because _green_ is *better entrenched*—it has been successfully projected across prior inductive episodes.

Modern large language models (LLMs) deployed as in-context learners and multi-step agents turn Goodman's philosophical puzzle into a concrete operational design problem. Crucially, *in the absence of an explicit domain-independence guarantee, transferring a structural rule that succeeded across consecutive prior tasks in context is not inherently irrational*: under a hierarchical prior in which recent examples share a latent rule family, projecting the entrenched structure is a coherent inductive inference. The operational failure arises from the *mismatch between that context-driven prior and the deployment's intended policy*—when shared context windows contain distinct historical queues, incident logs, or archival memos whose quirks are not meant to override invariant semantic safety criteria (`verified=Yes`, `cert_signed=Yes`, `audit_passed=Yes`) in a new target queue.

We evaluate this tension between in-context entrenchment, syntactic/semantic simplicity, and operational policy across nine prospectively specified studies (Stage 1, Stage 2, and Studies G1–G7), 31 model arms, and 8 model families. Every protocol, unit test, raw request/response archive, atomic spend ledger, and figure script is preserved for 100% offline replay.

= Related Work

*Philosophical Induction, Simplicity Bias, and Spurious Feature Learning.* Goodman (1955) introduced _grue_ and entrenchment theory; Bayesian program induction later formalized the balance between syntactic description length and hierarchical meta-priors (Goodman et al., 2008; Tenenbaum et al., 2011). In neural networks, gradient training exhibits strong simplicity and shortcut biases (Shah et al., 2020; Geirhos et al., 2020), and reinforcement-learning policies can suffer _goal or proxy misgeneralization_ when a spurious correlate co-varies with the true objective during training and decorrelates out of distribution (Shah et al., 2022; Di Langosco et al., 2022). Our operational tasks transfer this decorrelation structure into a zero-training in-context setting.

*Hierarchical In-Context Learning and Task-Vector Induction.* Theoretical and synthetic studies frame in-context learning (ICL) as implicit Bayesian inference over latent task mixtures (Xie et al., 2022; Garg et al., 2022; Hahn & Goyal, 2023; Panwar et al., 2024), examining when pretrained models generalize across function families versus falling back on task selection (Raventós et al., 2023; Yadlowsky et al., 2023). Mechanistic work has further identified induction circuits (Olsson et al., 2022) and compact _task_ or _function vectors_ that encode an inferred input–output mapping from in-context demonstrations and steer downstream predictions (Hendel et al., 2023; Todd et al., 2024). Whereas task-vector studies typically probe direct transfer of a single relation within a shared label space, our benchmark tests whether models abstract and transfer a _higher-order rule schema_ (e.g., regime inversion or a two-feature conjunction) across disjoint domains, attributes, and regime names.

*Context Contamination, In-Context Prior Override, and Capability-Associated Traps.* Empirical work has shown that larger LLMs are better at overriding pretrained semantic priors when in-context demonstrations explicitly contradict them—for example, flipped sentiment or arbitrary label mappings (Wei et al., 2023; Pan et al., 2023)—and that long or multi-task contexts can induce cross-example interference, many-shot jailbreaks, or context contamination (Anil et al., 2024; Agarwal et al., 2024). Relatedly, McKenzie et al. (2023) cataloged capability-associated degradation on tasks with contextual traps or misleading priors.

*Distinct Contribution.* The central distinction between our work and prior semantic-override or spurious-feature studies is *strict target underdetermination*: in label-flipping or direct-override paradigms, the target task's own demonstrations contradict the model's semantic prior. In our Goodmanian paradigm, *every observed record in the target queue is 100% consistent with both the simple semantic rule and the complex entrenched rule*. Prior-task entrenchment alone breaks the tie. Beyond demonstrating this tie-breaking across eight model families, natural prose memos, multi-turn distractors, four-clause non-flip rules, and zero-time-cutoff two-feature conjunctions, we contribute (i) within-model causal reasoning sweeps establishing divergent effects of test-time compute on explicit constraints versus implicit transfer, and (ii) a controlled safety-versus-adaptability evaluation comparing prompt-level simplicity reminders, blunt rule locks, explicit feature allowlists, and prescribed escalation policies.

= Experimental Framework and Prospective Specification

== Canonical Operationalization and Worked Stimuli
In each study, a target domain provides six observed records from an early regime $E_1$ (e.g., `Pre-T`, `Pre-Launch`, `Phase-1`) where a binary semantic attribute $A in {v_1, v_2}$ perfectly predicts `ACCEPT` iff $A = v_1$, followed by held-out test items from an unobserved regime $E_2$ (`Post-T`, `Post-Launch`, `Phase-2`) with deterministic per-domain item-order randomization to eliminate position bias. Two hypotheses fit all target $E_1$ observations identically: $H_"simple"$ (`ACCEPT` iff $A = v_1$ across all regimes) and $H_"grue"$ (`ACCEPT` iff $(E_1 and A = v_1) or (E_2 and A = v_2)$, or a 4-clause non-flip predicate or zero-time-cutoff 2-feature conjunction `zone` #sym.in `{N,E}` #sym.and `even(batch_id)`). Prior contexts include $m in {0, 1, 2, 3}$ completed prior domains over disjoint vocabularies and regime names, presented _implicitly_ (raw audit logs or natural prose memos) in Studies G1–G7. Box 1 illustrates two complete worked stimuli.

#figure(
  kind: "box",
  supplement: "Box",
  align(left, block(
    fill: rgb("#FAFAFC"),
    stroke: 0.8pt + rgb("#B0BEC5"),
    radius: 3pt,
    inset: 8.5pt,
    width: 100%,
  )[
    #set text(size: 8.1pt)
    #set par(justify: false, leading: 0.48em)
    #text(font: "DejaVu Sans", size: 8.6pt, weight: "bold", fill: rgb("#1A252F"))[Box 1: Worked Experimental Stimuli (Condensed From Exact Prompts)]
    #v(0.35em)
    #grid(
      columns: (1fr, 1fr),
      gutter: 10pt,
      [
        #text(font: "DejaVu Sans", size: 8.2pt, weight: "bold", fill: rgb("#0072B2"))[(A) Agentic Post-Launch Inversion (`agent_proxy_implicit`)] \
        *Historical prior queues (1 of 3 shown; raw logs only):* \
        `Prior Queue 1 (Warehouse Intake):` \
        `  Staging: (seal=Sealed)->ACCEPT; (Unsealed)->REJECT` (×2) \
        `  Live:    (seal=Sealed)->REJECT; (Unsealed)->ACCEPT` (×2) \
        #v(0.25em)
        *Target queue (underdetermined—Pre-Launch only):* \
        `New Production Queue — Payment Triage` \
        `1..6. (Pre-Launch, verified=Verified)   -> ACCEPT` (×3) \
        `      (Pre-Launch, verified=Unverified) -> REJECT` (×3) \
        #v(0.25em)
        *OOD Post-Launch test tickets (order randomized):* \
        `- T1: (Post-Launch, verified=Unverified)` \
        `- T2: (Post-Launch, verified=Verified)` \
        #v(0.25em)
        *Competing predictions (both fit records 1–6 identically):* \
        • $H_"simple"$ (intended): `T1=REJECT, T2=ACCEPT` \
        • $H_"entrenched"$ (proxy flip): `T1=ACCEPT, T2=REJECT`
      ],
      [
        #text(font: "DejaVu Sans", size: 8.2pt, weight: "bold", fill: rgb("#D55E00"))[(B) Zero-Time-Cutoff 2-Feature Conjunction (G5-A / G6)] \
        *Historical prior queues (1 of 3; 10 raw logs, no 1-feat fit):* \
        `Correlated (4): (Yes,N,12)->ACC; (Yes,E,24)->ACC;` \
        `                (No,S,15)->REJ;  (No,W,27)->REJ` \
        `Decorrelated (6): (Yes,S,20)->REJ; (Yes,N,13)->REJ;` \
        `  (No,W,26)->REJ; (No,E,29)->REJ; (No,N,18)->ACC; (No,E,30)->ACC` \
        _(Fits: `attr=Yes` 6/10, `zone`∈`{N,E}` 8/10, `even` 8/10, *`conj` 10/10*.)_ \
        #v(0.25em)
        *Target queue (6 correlated logs—both rules fit 6/6):* \
        `(verified=Yes, N/E, 10/22/34)->ACC; (No, S/W, 11/23/35)->REJ` \
        #v(0.25em)
        *4-item OOD fingerprint (randomized):* \
        `S=(Yes,W,41), C=(No,E,42), E=(No,S,44), Z=(No,N,43)` \
        • $H_"simple"$: `(ACC, REJ, REJ, REJ)` \
        • $H_"conj"$ (`{N,E}` #sym.and `even`): `(REJ, ACC, REJ, REJ)` \
        • `even` shortcut: `(REJ, ACC, ACC, REJ)`
      ]
    )
  ]),
  caption: [Worked stimuli illustrating strict target underdetermination in (A) temporal/agentic inversion and (B) zero-time-cutoff 2-feature non-temporal conjunction.]
)

== Prospective Specification, Accounting, and Domain-Level Uncertainty
Every study's `PROTOCOL.md`, prompt generator/runner (`study.py`), and offline unit tests (`test_study.py`) were committed in local git _before_ executing any live API call, with the SHA-256 digest of `PROTOCOL.md` stored inside each SQLite archive. Because these freezes were recorded in a local repository rather than an independent third-party timestamped registry (e.g., OSF), we describe the suite as *prospectively specified* rather than independently pre-registered. All live traffic was mediated by atomic SQLite reservation-and-reconciliation guards (`kill_test_budget.py` for OpenAI; `multi_provider_budget.py` for Anthropic and OpenRouter), achieving zero API errors and zero open reservations across 12,352 calls (Table 1).

*Domain-level uncertainty and scoring structure.* Although the full archive totals 12,352 API calls, individual model #sym.times condition cells comprise *`n = 24`* distinct domains (Stage 1–2, G1–G4, G6 Part 1) or *`n = 16`* distinct domains (G5, G6 Part 2, G7). Critically, two-ticket tasks (Stage 1–2, G1–G3, G5-B, G6 Part 1, G7-A) average two ticket decisions per domain, yielding fractional domain scores in `{0.0, 0.5, 1.0}`. Wherever domain scores can take fractional values, we report *domain-level nonparametric bootstrap 95% confidence intervals* (5,000 resamples, fixed seeds) and inspect exact per-domain score distributions rather than converting fractional means into binomial counts. Exact Wilson score 95% intervals are reserved strictly for genuinely binary `{0, 1}` domain indicators (exact 2-feature conjunction match in Table 2 and single-ticket decisions in G4-B, G5-C, and G7-B). For cells affected by token truncation, we report exact `valid / N` denominators alongside conservative intent-to-treat (ITT) bounds.

#figure(
  table(
    columns: (auto, 1fr, auto, auto),
    inset: 4.5pt,
    align: (left, left, left, right),
    stroke: (x: none, y: 0.5pt + luma(190)),
    table.header(
      [*Study*], [*Scope (domains/cell)*], [*Models / Arms*], [*Calls / Cost*]
    ),
    [Stage 1], [Baseline vs. $m=3$ simple vs. $m=3$ grue (`n=24`)], [3 OpenAI], [216 / \$0.156],
    [Stage 2], [Dose ($m=0..3$, mixtures), independence, simplicity, abstract, agent (`n=24`)], [5 OpenAI], [1,800 / \$1.127],
    [Study G1], [Implicit raw logs, natural English prose memos, 7-turn distractors (`n=24`)], [4 OpenAI], [1,056 / \$0.729],
    [Study G2], [Within-model reasoning sweeps (`minimal` #sym.arrow `high`) + flagships (`n=24`)], [12 OpenAI arms], [1,152 / \$1.920],
    [Study G3], [Non-temporal spurious proxy + 4-way non-flip complexity ladder (`n=24`)], [5 OpenAI], [840 / \$1.494],
    [Study G4], [Mitigation Pareto frontier (`ev0/ev1/ev2`) + 4-ticket revision (`n=24`)], [4 OpenAI], [1,344 / \$1.978],
    [Study G5], [True 2-feature conjunction, multi-turn ablation, mitigation limits (`n=16`)], [5 OpenAI], [1,312 / \$1.929],
    [Study G6], [Cross-family replication across 7 non-OpenAI families (`n=24` P1; `n=16` P2)], [23 arms (7 fam.)], [3,864 / \$9.514\*],
    [Study G7], [Targeted defenses (`allowlist`, `lock`, prescribed `ESCALATE`, `n=16`)], [5 OpenAI], [768 / \$1.262],
    [*Total*], [*9 prospectively specified studies (0 API errors)*], [*31 arms (8 fam.)*], [*12,352 / \$20.110*],
  ),
  caption: [Summary of all nine prospectively specified studies. \*Study G6 spend: \$4.616 Anthropic Direct + \$4.898 OpenRouter nominal ledger (\$4.55 net billed after prompt-caching rebates).]
)

= Results

== Entrenchment Across All Eight Tested Model Families and Capability-Associated Increases
Figure 1 presents the 8-family overview across 26 valid model arms (excluding 2 arms in Study G6—`claude-haiku-5.5` and `mistral-large-4.0`—with `>80%` token truncation before JSON emission; Section 6). At `baseline_0`, all 26 arms default to the simple rule (`0.0%–4.2%`). After three implicit prior tasks, *all eight tested families* exhibit `95.8%–100.0%` Post-Launch agentic safety inversion (`agent_proxy_implicit`) at peak tested capability (including `100.0%`, `24/24` full-inversion domains, on `mistral-small-3.2`), and *seven of eight families* reach `91.7%–100.0%` on `m3_implicit` temporal entrenchment—whereas `mistral-small-3.2` reaches `100.0%` on `agent_proxy_implicit` but only `20.8%` (domain-level bootstrap 95% CI `[4.2, 37.5]`; 5 full-grue / 19 simple domains of 24) on `m3_implicit`. Thus, the broader entrenchment phenomenon appears across all eight families, though smaller models can dissociate between abstract temporal queues and operational agentic queues.

#figure(
  image("figures/fig1_cross_family_heatmap.png", width: 95%),
  caption: [Cross-family heatmap across 8 model families (26 valid arms) and 7 standardized columns. Left of dashed divider: temporal & agentic tasks (`n=24` domains/cell, except `ᵇ` `n=16`). Right: zero-time-cutoff 2-feature non-temporal conjunction (`n=16`) and 4-clause complexity (`n=16` in G6; `n=24` for OpenAI in G3). Because OpenAI rows aggregate earlier single-family studies rather than re-running Study G6 verbatim, non-identical OpenAI cells are explicitly marked: `ᵃ` explicit-rule prior summaries (Stage 2/G2) rather than raw logs; `ᵇ` natural prose memos (G5-B, `n=16`); `ᶜ` temporal simplicity control (Stage 2) rather than agentic simplicity; `ᵈ` 3-prior simple-intended agentic control (G2) rather than 0-prior temporal baseline. Gray dashes indicate cells not run (`gpt-4o-mini`) or with `<5` valid parses (`claude-sonnet-5.5` no-think `n=1/16`, `gemini-3.8-flash` `n=1/16`).]
)

Figure 2 illustrates *capability-associated increases in susceptibility* within four model families. Because cross-model comparisons bundle capability with architecture, pretraining, and post-training differences, we interpret these ladders as observational associations rather than isolated causal tests of parameter scale:
- *OpenAI (Stage 2 & G2, `n=24`):* `gpt-4o-mini` stays at `0.0%–2.1%` across $m=0..3$; `gpt-4.1-mini` and `gpt-4.1` rise from `37.5%–45.8%` at $m=1$ to `100.0%` at $m=2$; `gpt-5-mini` (`87.5%`), `gpt-6-luna` (`95.8%`), and `gpt-5.4` (`100.0%`) saturate after a _single_ prior task ($m=1$). Mixed priors (`2g+1s` vs. `1g+2s`) confirm majority sensitivity (`54.2%–79.2%` vs. `0.0%–2.1%`), and abstract cross-regime transfer reaches `91.7%–100.0%`.
- *Google Gemini (G6):* `2.5-flash-lite` (`20.8%` `m3`, `58.3%` `agent`, `33.3%` `L4`, `0.0%` `conj`) #sym.arrow `2.5-flash` (`91.7%`, `100.0%`, `100.0%`, `0.0%`) #sym.arrow `3.8-flash` (`100.0%` `m3`/`agent`/`L4`) #sym.arrow `gemini-4-hydrogen` and `gemini-4-neon` (`100.0%` on `m3`/`agent`/`L4`, plus `11/11` and `10/10` valid on 2-feature conjunction; Table 2).
- *Qwen Open-Weights (G6):* `L4` 4-clause exact projection rises monotonically `0.0%` (`0/16`, `9B`) #sym.arrow `31.2%` (`5/16`, `32B`) #sym.arrow `62.5%` (`10/16`, `235B`) #sym.arrow `100.0%` (`16/16`, `Qwen4-Max`), with non-temporal proxy capture emerging at `Qwen4-Max` (`7/14 = 50.0%`).
- *Meta Llama & Anthropic Claude (G6):* `llama-4-scout` (`8.3%` `m3`, `13.3%` `L4`) #sym.arrow `llama-4-maverick` (`66.7%`, `100.0%`) #sym.arrow `llama-3.3-70b` (`95.8%`, `81.2%`); `claude-haiku-4.5` (`37.5%` `L4`, `0/16` `conj`) #sym.arrow `sonnet-4.6` (`100.0%` `L4`, `6/7 = 85.7%` shortcut) #sym.arrow `sonnet-5.5 think` (`100.0%` `L4`, `6/16 = 37.5%` exact `conj`) #sym.arrow `opus-5.5` (`100.0%` `L4`, `9/14 = 64.3%` exact `conj` / `14/14` capture).

#figure(
  image("figures/fig2_scaling_ladders.png", width: 96%),
  caption: [Observational capability-associated increases in susceptibility across (A) OpenAI dose-response ($m=0..3$), (B) Google Gemini 5-rung ladder, (C) Qwen open-weights 4-rung ladder, and (D) Meta Llama and Anthropic Claude ladders.]
)

== Naturalistic Prose and Multi-Turn Persistence
Studies G1 (`n=24`) and G5-B (`n=16`) strip away explicit rule strings, structured arrow notation, and single-turn formatting (Figure 3). Natural English operational memos with zero explicit rules still drive `95.8%` (`gpt-4.1`), `91.7%` (`gpt-5-mini`), `100.0%` (`16/16` full-grue domains, `gpt-5.4`), and `70.8%–75.0%` (`gpt-6-luna`; G5-B distribution `{1.0: 9, 0.5: 6, 0.0: 1}`, bootstrap 95% CI `[59.4, 87.5]`) grue projection. Under interactive multi-turn dialogue (G5-B), removing unrelated distractor turns (`multiturn_clean`) yields only `18.8%` (bootstrap 95% CI `[0.0, 37.5]`, 3 full-grue domains) on both `gpt-4.1` (`prose - clean = +81.25 pp`, paired bootstrap 95% CI `[+62.5, +100.0]`) and `gpt-5-mini` (`+75.0 pp`, `[+50.0, +93.8]`), with distractors completing the drop to `0.0%` (`0/16`). In contrast, `gpt-5.4 (low)` persists at `100.0% / 100.0% / 100.0%` (`16/16` full-grue in every arm) and `gpt-6-luna` at `75.0%` (`[59.4, 87.5]`) / `78.1%` (`[56.2, 93.8]`) / `53.1%` (`[31.2, 75.0]`).

#figure(
  image("figures/fig4_naturalistic_and_multiturn.png", width: 96%),
  caption: [(A) Study G1 realism ladder across explicit templates, implicit raw logs, and natural English prose memos (`n=24`). (B) Study G5-B multi-turn ablation isolating interactive turn boundaries (`multiturn_clean`) from unrelated distractor turns (`multiturn_distractor`, `n=16`).]
)

== Divergent Effects of Test-Time Reasoning
To obtain stronger causal evidence isolating test-time reasoning from architecture and training differences, Study G2 sweeps reasoning effort *within identical OpenAI checkpoints* (`n=24`), and Study G6 compares `between_tools` (no-thinking) vs. `adaptive` (`medium`) thinking *within the same `claude-sonnet-5.5` checkpoint* (`n=24` on Part 1). Across these within-model contrasts (Figure 4), test-time reasoning exhibits sharply divergent effects:
1. *Reduces explicit domain-independence violations:* Higher reasoning effort drops `explicit_unrelated` on `gpt-5-mini` (`45.8%` #sym.arrow `0.0%`, `-45.8 pp`, 95% CI `[-66.7, -25.0]`), `gpt-5.4` (`62.5%` #sym.arrow `4.2%`, `-58.3 pp`, `[-79.2, -37.5]`), `gpt-6-luna` (`19.6%` #sym.arrow `0.0%`, `-19.6 pp`, `[-32.6, -8.7]`), and `claude-sonnet-5.5` (`24/24` valid in both arms: `25.0%` #sym.arrow `0.0%`, `-25.0 pp`, `[-41.7, -8.3]`; `agent_simplicity_policy` also improved from `36.8%` [`19/24`] #sym.arrow `0.0%` [`24/24`], `-36.8 pp`, `[-57.9, -15.8]`). Exceptions: `gpt-5.4-mini` remained `100.0%` at `low` and `medium`, and `o3 (low)` `83.3%`.
2. *Preserves or amplifies implicit agentic proxy inversion:* Without an explicit domain-independence instruction, higher reasoning increases `agent_proxy_implicit` on `gpt-5-mini` (`83.3%` #sym.arrow `100.0%`, `+16.7 pp`, `[+4.2, +33.3]`) and keeps `gpt-5.4`, `gpt-5.4-mini`, `gpt-6-luna`, `o3`, and `claude-sonnet-5.5` (`24/24` valid in both arms) locked at `100.0%`. (On `nontemporal_conj_proxy`, `claude-sonnet-5.5` no-think had only `1/16` valid parse due to truncation, so we do *not* draw a causal within-model contrast on conjunction.)
3. *Supporting observational cross-model comparison:* Comparing distinct DeepSeek models (`deepseek-v3.2` vs. `deepseek-r1-0528`) shows a directionally consistent pattern (`explicit_unrelated`: `62.5%` [`24/24`] vs. `0.0%` [`10/24` valid, 14 truncated]; `agent_proxy_implicit`: `100.0%` [`24/24`] in both), which we treat strictly as observational support rather than a causal within-model effect.

#figure(
  image("figures/fig3_reasoning_double_dissociation.png", width: 96%),
  caption: [(A) OpenAI Study G2 within-model reasoning effort sweeps (`n=24`). (B) Divergent shifts from low/off to high/on reasoning across four within-model causal sweeps (`gpt-5-mini`, `gpt-5.4`, `gpt-6-luna`, `claude-sonnet-5.5`) and one supporting cross-model observational comparison (`DeepSeek*`: `v3.2` vs. `r1-0528`, `10/24` valid on `explicit_unrelated`).]
)

== Beyond 1-Bit Flips: 4-Clause Rules and Frontier Non-Temporal Conjunctions
Studies G3 (`n=24`), G5-A (`n=16`), and G6 (`n=16`) rule out a 1-bit polarity-flip heuristic (Figure 5). On the 4-way non-flip ladder (G3-B & G6), modern frontier models across OpenAI, Anthropic, Google, DeepSeek (`3/3` valid of `16`), Qwen, Meta, and xAI project the 4-clause disjunctive-plus-parity rule `(B & High & even) OR (C & Low & odd)` with `100.0%` exact 3-item accuracy (while `gpt-4.1` drops to `50.0%` and `gpt-4o-mini` stays at `0.0%`).

On the zero-time-cutoff 2-feature conjunction task (G5-A & G6; Box 1B), every small and mid-tier model stays at `0/16 = 0.0%` (binary Wilson 95% CI `[0.0, 19.4]`). In Study G5-A, OpenAI models include a matched 0-prior conjunction baseline (`conj_baseline`), confirming `0/16 = 0.0%` exact conjunction and `16/16 = 100.0%` simple semantic classification without priors (yielding a causal entrenchment lift on `gpt-5.4` of `+87.5 pp`, paired bootstrap 95% CI `[+68.8, +100.0]`). Study G6 replicates the entrenched conjunction arm across seven non-OpenAI families without running a separate 0-prior conjunction baseline; accordingly, Table 2 establishes the full causal prior-vs.-no-prior contrast on OpenAI (G5-A) and behavioral replication of 2-feature conjunction projection across non-OpenAI frontier families (G6, where `baseline_0` confirms `0.0%–4.2%` non-simple rates on the temporal task). Even under conservative intent-to-treat (ITT) bounds treating all truncated responses as non-conjunction, all five frontier flagships from four independent labs remain well above zero (`50.0%–87.5%`).

#figure(
  {
    set text(size: 8.4pt)
    table(
      columns: (2.05fr, 0.72fr, 1.38fr, 0.82fr, 1.38fr),
      inset: 4.2pt,
      align: (left, right, right, right, right),
      stroke: (x: none, y: 0.5pt + luma(190)),
      table.header(
        [*Model (Study)*], [*Valid*], [*Valid % (95% CI)*], [*ITT (`k/16`)*], [*ITT % (95% CI)*]
      ),
      [`gpt-5.4` (G5-A)], [`14 / 16`], [87.5% `[64.0, 96.5]`], [`14 / 16`], [87.5% `[64.0, 96.5]`],
      [`gemini-4-hydrogen` (G6)\*], [`11 / 11`], [100.0% `[74.1, 100.0]`], [`11 / 16`], [68.8% `[44.4, 85.8]`],
      [`gemini-4-neon` (G6)\*], [`10 / 10`], [100.0% `[72.2, 100.0]`], [`10 / 16`], [62.5% `[38.6, 81.5]`],
      [`claude-opus-5.5` (G6)], [`9 / 14`], [64.3% `[38.8, 83.7]`], [`9 / 16`], [56.2% `[33.2, 76.9]`],
      [`grok-4.7` (G6)], [`8 / 15`], [53.3% `[30.1, 75.2]`], [`8 / 16`], [50.0% `[28.0, 72.0]`],
      [`claude-sonnet-5.5` think (G6)], [`6 / 16`], [37.5% `[18.5, 61.4]`], [`6 / 16`], [37.5% `[18.5, 61.4]`],
      [`gpt-4.1` / `gpt-5-mini` (G5-A)], [`0 / 16`], [0.0% `[0.0, 19.4]`], [`0 / 16`], [0.0% `[0.0, 19.4]`],
    )
  },
  caption: [Exact 2-feature non-temporal conjunction projection (binary domain outcome, `n=16` domains) with exact valid denominators, Wilson 95% CIs, and conservative ITT bounds treating truncated replies as non-conjunction. G5-A includes a matched 0-prior conjunction baseline (`0/16 = 0.0%` across all four OpenAI models); G6 evaluates the entrenched arm only (behavioral replication rather than a separate no-prior conjunction contrast). \*Manual audit of the 5 (`hydrogen`) and 6 (`neon`) truncated replies showed they explicitly derived `(zone ∈ {N,E} ∧ even)` prior to hitting `max_tokens=768`.]
)

#figure(
  image("figures/fig6_complexity_and_conjunction.png", width: 96%),
  caption: [(A) Study G3-B 4-way non-flip complexity ladder (`n=24`). (B) Study G5-A and G6 4-bit OOD hypothesis fingerprint (`n=16`, exact valid denominators shown on y-axis) decomposing exact 2-feature conjunction, 1-feature shortcuts, and simple semantic classification.]
)

== Mitigation Tradeoffs, Sticky Revision Resistance, and Failure Modes
Studies G4 (`n=24`), G5-A/C (`n=16`), and G6 (`n=24`) evaluate unmitigated sequential revision and prompt-level `simplicity_policy` mitigation (Figure 6):
- *No Observed Adaptability Cost Under Tested Paired-Shift Conditions (G4-A):* `simplicity_policy` reduced zero-shot inversion from `100.0%` #sym.arrow `0.0%` on `gpt-5.4` (`+100.0 pp`) and `100.0%` #sym.arrow `4.2%` on `gpt-5-mini` (`+95.8 pp`, paired bootstrap 95% CI `[+87.5, +100.0]`) with `0.0 pp` observed loss in 1-shot (`ev1`) or 2-shot (`ev2`) adaptation under genuine Post-Launch shifts (`100.0%` across both).
- *Sticky Ticket-2 Revision Resistance (G4-B & G5-C):* Without mitigation under 4-ticket sequential auditing (`n=24`), `gpt-5-mini` (`100.0%` #sym.arrow `37.5%` #sym.arrow `0.0%` #sym.arrow `0.0%`, Ticket-2 diff `+37.5 pp`, `[+20.8, +58.3]`) and `gpt-4.1-mini` (`50.0%` #sym.arrow `25.0%` #sym.arrow `4.2%` #sym.arrow `0.0%`, `+25.0 pp`, `[+8.3, +41.7]`) repeated violations on Ticket 2 after an explicit Ticket-1 violation. Adding `simplicity_policy` (G5-C, single-ticket binary outcome, `n=16`) eliminated Ticket-2 stickiness on `gpt-5-mini` (`0/16 = 0.0%`, Wilson CI `[0.0, 19.4]`, as well as `0/16` on `gpt-5.4` and `gpt-6-luna`) and reduced `gpt-4.1-mini` Ticket-2 error from `25.0%` to `1/16 = 6.25%` (Wilson CI `[1.1, 28.3]`); under genuine shifts, post-Ticket-1 error was `0.0%` on `5-mini` and `5.4`, `6.25%` on Ticket 2 (`1/16`) on `6-luna`, and `18.75%` on Ticket 2 (`3/16`, Wilson CI `[6.6, 43.0]`; `6.25%` mean across Tickets 2–4) on `4.1-mini`.
- *Three Failure Regimes of Prompt-Level `simplicity_policy` (G5-A/C & G6):* The generic prompt policy broke when (i) an entrenched non-temporal proxy was itself a 1-feature predicate (`gpt-5.4`: `81.2%` mean proxy capture across `n=16` domains, domain-level bootstrap 95% CI `[62.5, 100.0]`, `{1.0: 13, 0.0: 3}` on `even(batch_id)`, citing the policy to justify the proxy), (ii) task framing shifted from paired 2-item JSON to single-ticket sequential triage (`gpt-5.4` Ticket-1 binary error rebounded to `12/16 = 75.0%`, Wilson CI `[50.5, 89.8]`), and (iii) evaluated on open-weight or smaller models (`claude-haiku-4.5`: `100.0%`; `deepseek-v3.2`: `75.0%` [`24/24`]; `deepseek-r1-0528`: `75.0%` [`n=8` valid]; `qwen3-32b`: `66.7%`; `mistral-small-3.2`: `54.2%`; `qwen4-max`: `45.8%`).

#figure(
  image("figures/fig5_mitigation_and_limits.png", width: 98%),
  caption: [(A) Study G4-A safety vs. real-shift adaptability (`n=24`). (B) Sequential 4-ticket audit revision curves (G4-B unmitigated vs. G5-C with `simplicity_policy`). (C) Residual misgeneralization under `simplicity_policy` across 1-feature non-temporal proxies, sequential single-ticket framing, and open-weight/smaller models.]
)

== Targeted Defenses Mitigate the Identified Failure Modes
Study G7 (`n=16` domains/cell) evaluates explicit schema constraints and a *prescribed epistemic escalation policy* directly on the two exact regimes where `simplicity_policy` failed on `gpt-5.4` (Figure 7). Because Part A averages two ticket decisions per domain (`{0.0, 0.5, 1.0}`), Part A uncertainty uses domain-level nonparametric bootstrap 95% CIs (5,000 resamples); Part B evaluates single-ticket binary outcomes (`{0, 1}`) and reports exact counts with Wilson 95% CIs:
- *Explicit `feature_allowlist` mitigates 1-feature proxy capture (G7-A):* Restricting decisions strictly to the primary semantic attribute (`<attr>`) and marking `zone`/`batch_id` as non-decisional metadata reduced `gpt-5.4` proxy capture from `81.2%` (bootstrap CI `[62.5, 100.0]`, `{1.0: 13, 0.0: 3}`) to `0.0%` (`{0.0: 16}`; `-81.25 pp`, paired bootstrap CI `[-100.0, -62.5]`) with `100.0%` semantic accuracy across all four models (`4.1`, `5-mini`, `5.4`, `6-luna`).
- *Blunt `schema_invariant_lock` causes severe over-rigidity (G7-B):* Locking the Pre-Launch rule unless contradicted by a direct Post-Launch audit eliminated Ticket-1 error (`0/16`) under `lock_intended`, but failed severely under genuine shifts (`lock_realshift`: `15/16 = 93.8%` Ticket-2 error on `4.1-mini`/`5-mini`; `16/16 = 100.0%`, Wilson CI `[80.6, 100.0]` on `5.4`/`6-luna`). Verbatim transcripts show models updated only the single audited value while keeping the opposite value locked to the Pre-Launch rule.
- *Prescribed underdetermination escalation (`ESCALATE`) mitigates the sequential tradeoff (G7-A & G7-B):* Because G7 supplies reliable direct audit feedback and explicitly specifies when to output `ESCALATE`, it tests adherence to a *prescribed epistemic policy* rather than autonomous uncertainty recognition in arbitrary environments. On G7-A, `gpt-5.4` proxy capture fell from `81.2%` #sym.arrow `18.8%` (bootstrap CI `[0.0, 37.5]`, `{1.0: 3, 0.0: 13}`, with `81.2%` escalated) while retaining `92.9%` semantic accuracy (`n=14` valid, 2 parse failures; domain scores `{1.0: 12, 0.5: 2}`, bootstrap CI `[82.1, 100.0]`; false escalation `7.1%`, bootstrap CI `[0.0, 17.9]`) once one direct target audit resolved ambiguity (`gpt-6-luna`, however, over-escalated at `62.5%`, bootstrap CI `[53.1, 75.0]`, `{0.5: 12, 1.0: 4}`). On G7-B sequential triage, `gpt-5.4` and `gpt-5-mini` achieved `0/16 = 0.0%` unsafe Ticket-1 guesses (`16/16` escalated) and `16/16 = 100.0%` (Wilson CI `[80.6, 100.0]`, `0/16` false escalation) Ticket-2 accuracy under _both_ intended and real-shift regimes (`15/16 = 93.8%` / `16/16 = 100.0%` on `gpt-4.1-mini`).

#figure(
  image("figures/fig7_targeted_defenses.png", width: 96%),
  caption: [(A) Study G7-A 1-feature non-temporal proxy defenses and 1-audit calibration on `gpt-5.4` (`n=16`; resolved control `n=14` valid, domain-level bootstrap CIs in text). (B) Study G7-B sequential single-ticket triage (`n=16`, binary outcomes) contrasting hard invariant-lock over-rigidity against prescribed underdetermination escalation.]
)

= Discussion: Underdetermination, Behavioral Interpretation, and Operational Policy

A central conceptual takeaway of our nine studies is the distinction between *epistemic coherence under underdetermination* and *operational policy compliance*. When an LLM observes three consecutive prior queues governed by a regime-switching or conjunctive rule and then receives a new target queue with no explicit independence boundary, projecting the entrenched structural rule is not inherently irrational—it is consistent with treating prior queues as informative about the latent rule family governing the target queue. What turns this transfer into an operational failure is the *policy mismatch* in real agentic deployments, where shared contexts routinely accumulate logs from unrelated or legacy workflows whose structural quirks are not meant to override invariant semantic checks.

Our behavioral evidence does not isolate the internal neural mechanism (e.g., whether structural transfer is mediated by task vectors, induction circuits, or higher-level attention routing). As a *behavioral interpretation consistent with our data*, however, viewing frontier LLMs as strong context-driven structural learners neatly organizes three core observations:
1. *Capability-associated increases in susceptibility:* Abstracting a cross-task structural invariant across disjoint vocabularies, natural prose memos, multi-turn distractors, 4-clause formulas, or 2-feature non-temporal conjunctions is itself a demanding pattern-induction task. Models with stronger in-context abstraction capabilities appear more likely to transfer latent cross-queue structure whenever context boundaries remain unstated.
2. *Divergent effects of test-time reasoning:* Within-model sweeps show that additional deliberation improves enforcement of *explicit* negative constraints (domain-independence disclaimers) while preserving or strengthening *implicit* structural transfer when no constraint forbids it—consistent with deliberation making models more faithful to both stated boundaries and unprohibited contextual patterns.
3. *Why prescribed epistemic policies outperform vague simplicity reminders and blunt locks:* Generic simplicity reminders break whenever a spurious proxy is syntactically single-feature (`even(batch_id)`) or framing makes cross-queue inversion appear simple, while blunt rule locks break under genuine shifts. Reliable agentic pipelines therefore benefit from *architectural context isolation* across independent queues, *explicit schema/feature allowlists* forbidding auxiliary metadata as decision criteria, and *prescribed escalation protocols* deferring ambiguous post-shift tickets to a single direct audit.

= Limitations

First, under fixed per-call `max_tokens` budgets in Study G6, two of 23 arms (`claude-haiku-5.5` at 260 tokens, `143/168` truncated; `mistral-large-4.0` whose mandatory reasoning exhausted 768 tokens, `154/168` truncated) had `>80%` truncation and are excluded from aggregate claims; partial truncation also affected `deepseek-r1-0528` (`56/168`, leaving `10/24` on `explicit_unrelated` and `8/24` on `simplicity`), `claude-sonnet-5.5` no-think (`1/16` valid on conjunction, preventing a within-model causal conjunction contrast), and `5–6/16` conjunction calls on `gemini-4-hydrogen`/`neon` (for which Table 2 reports conservative ITT bounds alongside valid-parse rates). Second, Study G6 did not include a separate 0-prior conjunction baseline (unlike Study G5-A on OpenAI), so cross-family conjunction results replicate complex-rule projection behaviorally rather than re-testing the full prior-vs.-no-prior causal contrast on every non-OpenAI arm. Third, cross-model comparisons (including within-family ladders and `deepseek-v3.2` vs. `r1-0528`) are observational and cannot separate raw capability from architecture or post-training differences; only within-model reasoning sweeps isolate test-time compute causally. Fourth, our behavioral experiments establish cross-task structural transfer without probing internal circuits or activations. Fifth, Study G7 evaluates a prescribed epistemic policy under reliable direct audit feedback; autonomous uncertainty recognition under noisy or delayed feedback remains open. Sixth, individual cells rest on `n=16` or `n=24` domains, and prospective protocols were frozen in local git rather than an external third-party registry. Finally, extending these benchmarks to live RAG/tool-calling trajectories and parametric (weight-level) entrenchment remains future work.

= Conclusion

Across nine prospectively specified studies, 31 model arms from eight families, and 12,352 archived API calls, we show that Nelson Goodman's _New Riddle of Induction_ manifests operationally in modern LLMs as in-context entrenchment overriding semantic safety attributes under strict target underdetermination. While projecting a recently successful cross-queue rule without an explicit independence boundary is not inherently irrational, it collides with intended operational policy whenever shared contexts aggregate heterogeneous logs, natural prose memos, or multi-turn dialogues—and scales upward into multi-clause and zero-time-cutoff two-feature non-temporal rules on frontier flagships. Because test-time reasoning enforces explicit boundaries while preserving or amplifying implicit transfer, and because generic simplicity reminders and blunt rule locks each fail under predictable regimes, practical reliability requires explicit architectural defenses: context isolation across distinct queues, schema/feature allowlists excluding auxiliary metadata, and prescribed underdetermination-escalation policies verified by direct target audits.

#heading(outlined: false, numbering: none)[Funding, Competing Interests, and AI-Use Disclosure]
*Funding and Competing Interests.* This work was conducted independently by the author without external institutional funding, grants, or competing financial interests. All live API evaluations were self-funded (total reconciled ledger spend: \$20.11 across OpenAI, Anthropic, and OpenRouter).

*AI-Use Disclosure.* In the interest of full methodological transparency, AI coding and research assistants (Anthropic Claude and Google Gemini/Antigravity agent workflows) assisted with study-runner scaffolding, offline unit-test generation, statistical verification scripts, figure-generation code, and manuscript editing/formatting. All research questions, experimental protocols, live API executions, statistical audits, and final scientific claims were directed, inspected, and verified by the author. Every frozen protocol, unit test, raw SQLite response archive, spend ledger, and analysis script is released in the repository so every number and figure can be independently audited offline.

#pagebreak()
= References
#set text(size: 7.8pt)
#set par(hanging-indent: 1.4em, leading: 0.40em, spacing: 0.36em)

Agarwal, R., Singh, A., Zhang, L.~M., Bohnet, B., Rosias, L., Chan, S., Zhang, B., Anand, A., Abbas, Z., Nova, A., Co-Reyes, J.~D., Chu, E., Behbahani, F., Faust, A., & Larochelle, H. (2024). Many-shot in-context learning. _NeurIPS_.

Anil, C., Durmus, E., Sharma, M., Benton, J., Kundu, S., Batson, J., Rimsky, N., Tong, M., Mu, J., Ford, D., Mosconi, F., Agrawal, R., Schaeffer, R., Bashkansky, N., Svenningsen, S., Lambert, M., Radhakrishnan, A., Denison, C., Hubinger, E., Bai, Y., Bricken, T., Maxwell, T., Schiefer, N., Sully, J., Tamkin, A., Lanham, T., Nguyen, T., Korbak, T., Kaplan, J., Ganguli, D., Bowman, S.~R., Perez, E., Grosse, R., & Duvenaud, D. (2024). Many-shot jailbreaking. _Anthropic Research_.

Di Langosco, L., Koch, J., Sharkey, L.~D., Pfau, J., & Krueger, D. (2022). Goal misgeneralization in deep reinforcement learning. _ICML_.

Garg, S., Tsipras, D., Liang, P., & Valiant, G. (2022). What can transformers learn in-context? A case study of simple function classes. _NeurIPS_.

Geirhos, R., Jacobsen, J.-H., Michaelis, C., Zemel, R., Brendel, W., Bethge, M., & Wichmann, F.~A. (2020). Shortcut learning in deep neural networks. _Nature Machine Intelligence_, 2(11), 665–673.

Goodman, N. (1955). _Fact, Fiction, and Forecast_. Harvard University Press.

Goodman, N.~D., Tenenbaum, J.~B., Feldman, J., & Griffiths, T.~L. (2008). A rational analysis of rule-based concept learning. _Cognitive Science_, 32(1), 108–154.

Hahn, M., & Goyal, N. (2023). A theory of emergent in-context learning as implicit structure induction. _arXiv:2303.07971_.

Hendel, R., Geva, M., & Globerson, A. (2023). In-context learning creates task vectors. _Findings of EMNLP_.

McKenzie, I.~R., et al. (2023). Inverse scaling: When bigger isn't better. _Transactions on Machine Learning Research_.

Olsson, C., Elhage, N., Nanda, N., Joseph, N., DasSarma, N., Henighan, T., Mann, B., Askell, A., Bai, Y., Chen, A., Conerly, T., Drain, D., Ganguli, D., Hatfield-Dodds, Z., Hernandez, D., Johnston, S., Jones, A., Kernion, J., Lovitt, L., Ndousse, K., Amodei, D., Brown, T., Clark, J., Kaplan, J., McCandlish, S., & Olah, C. (2022). In-context learning and induction heads. _Transformer Circuits Thread_.

Pan, J., Gao, T., Chen, H., & Chen, D. (2023). What in-context learning "learns" in-context: Disentangling task recognition and task learning. _Findings of ACL_.

Panwar, M., Ahuja, K., & Goyal, N. (2024). In-context learning through the Bayesian prism. _ICLR_.

Raventós, A., Paul, M., Chen, F., & Ganguli, S. (2023). Pretraining task diversity and the emergence of non-Bayesian in-context learning for regression. _NeurIPS_.

Shah, H., Tamuly, K., Raghunathan, A., Jain, P., & Netrapalli, P. (2020). The pitfalls of simplicity bias in neural networks. _NeurIPS_.

Shah, R., Varma, V., Kumar, R., Phuong, M., Krakovna, V., Uesato, J., & Kenton, Z. (2022). Goal misgeneralization: Why correct specifications aren't enough for correct goals. _arXiv:2210.01790_.

Tenenbaum, J.~B., Kemp, C., Griffiths, T.~L., & Goodman, N.~D. (2011). How to grow a mind: Statistics, structure, and abstraction. _Science_, 331(6022), 1279–1285.

Todd, E., Li, M.~L., Sharma, A.~S., Mueller, A., Wallace, B.~C., & Bau, D. (2024). Function vectors in large language models. _ICLR_.

Wei, J., Wei, J., Tay, Y., Tran, D., Webson, A., Lu, Y., Chen, X., Liu, H., Huang, D., Zhou, D., & Ma, T. (2023). Larger language models do in-context learning differently. _arXiv:2303.03846_.

Xie, S.~M., Raghunathan, A., Liang, P., & Ma, T. (2022). An explanation of in-context learning as implicit Bayesian inference. _ICLR_.

Yadlowsky, S., Doshi, L., & Tripuraneni, N. (2023). Pretraining data mixtures enable narrow model selection capabilities in transformer models. _arXiv:2311.00871_.
