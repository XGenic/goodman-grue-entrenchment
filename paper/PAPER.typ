// Build: python paper/build_pdf.py  (uses only fonts embedded in Typst, so output is identical on any machine)


#set document(
  title: "Entrenchment Over Simplicity: Goodman's \"Grue\" and In-Context Proxy Misgeneralization Under Distribution Shift",
  author: "Denis Gurskiy",
)

#set page(
  paper: "us-letter",
  margin: (x: 0.85in, top: 0.85in, bottom: 0.8in),
  numbering: "1",
  header: context {
    if counter(page).get().first() > 1 {
      set text(size: 8pt, fill: luma(105))
      grid(
        columns: (1fr, auto),
        [Entrenchment Over Simplicity: Goodman's "Grue" in Frontier LLMs],
        [Preprint · November 2026],
      )
      v(-0.45em)
      line(length: 100%, stroke: 0.4pt + luma(190))
    }
  },
)

#set text(font: "Libertinus Serif", size: 10pt, fill: luma(15), lang: "en", number-type: "lining")
#set par(justify: true, leading: 0.58em, spacing: 0.88em)
#show raw: set text(font: "DejaVu Sans Mono", size: 8pt)

#set heading(numbering: "1.1")
#show heading: set text(hyphenate: false)
#show heading: set par(justify: false)
#show heading.where(level: 1): set text(size: 12pt, weight: "bold")
#show heading.where(level: 1): set block(above: 1.6em, below: 0.85em)
#show heading.where(level: 2): set text(size: 10.5pt, weight: "bold")
#show heading.where(level: 2): set block(above: 1.3em, below: 0.7em)

#set list(indent: 0.3em, body-indent: 0.6em, spacing: 0.75em)
#set enum(indent: 0.3em, body-indent: 0.6em, spacing: 0.75em)

#set figure(placement: top, gap: 0.9em)
#show figure: set block(breakable: false)
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.caption: it => {
  set text(size: 8.6pt, fill: luma(35))
  set par(justify: true, leading: 0.5em)
  set align(left)
  show raw: set text(size: 7.3pt)
  context [#strong[#it.supplement #it.counter.display(it.numbering).]#h(0.35em)#it.body]
}

// ---------------------------------------------------------------------------
// Title block
// ---------------------------------------------------------------------------
#align(center)[
  #block(width: 94%)[
    #set par(justify: false, leading: 0.48em)
    #text(size: 16.5pt, weight: "bold", hyphenate: false)[
      Entrenchment Over Simplicity: Goodman's "Grue" and \ In-Context Proxy Misgeneralization Under Distribution Shift
    ]
  ]
  #v(1.0em)
  #text(size: 11.5pt)[Denis Gurskiy]
  #v(0.35em)
  #text(size: 8.8pt, fill: luma(85))[
    Preprint · November 2026 \
    Code, protocols, raw response archives, and spend ledgers: #raw("goodman-grue-entrenchment")
  ]
]

#v(1.1em)

#align(center)[
  #block(width: 88%)[
    #set align(left)
    #set text(size: 9.3pt)
    #set par(leading: 0.55em, spacing: 0.8em)
    #align(center, text(size: 9.3pt, weight: "bold")[Abstract])
    #v(0.2em)
    When several hypotheses fit every observed record equally well, what determines which rule a language model projects out of distribution? Nelson Goodman's _New Riddle of Induction_ (1955) showed that which hypothesis looks simplest depends on the predicates used to state it, and proposed that inductive learners instead project *entrenched* predicates—those with a history of successful projection. Absent an explicit guarantee that tasks are independent, carrying over a rule that worked on recent prior tasks is not inherently irrational. But when a shared context window aggregates distinct historical queues, this transfer can conflict with the intended policy and lead models to override semantic safety attributes such as `verified=Yes` or `cert_signed=Yes`.

    Across nine prospectively specified studies, we evaluated 30 models from eight families in 12,352 archived API calls. We retained 28 models for aggregate claims, excluding two with truncation rates above 80%. Given identical target evidence, `gpt-5.4` projected a two-feature conjunction on 14 of 16 domains (87.5%) after seeing prior audit logs consistent with that rule, versus 0 of 16 without them. Models in all eight families projected context-supported but unintended rules. Susceptibility generally rose with capability, persisted with natural-English memos and multi-turn distractors, and extended to four-clause rules. Within-model sweeps show that higher reasoning settings reduce violations of explicit domain-independence instructions while preserving or amplifying implicit proxy transfer. A generic simplicity prompt fails for some single-feature proxies, for sequential tickets, and for several smaller or open-weight models; a blunt rule lock prevents adaptation to real shifts. In targeted tests, a feature allowlist blocked proxy capture, and a prescribed escalation policy let models defer ambiguous decisions until a direct audit resolved them.
  ]
]

= Introduction

Every inductive learner faces underdetermination: finitely many observations are compatible with infinitely many rules. Learning theory and minimum description length (MDL) frameworks break the tie by appeal to _simplicity_, preferring the hypothesis with the shortest description in a fixed representation language. Goodman (1955) showed that this preference is not invariant under a change of predicates. Define _grue_ as "examined before time _t_ and green, or not examined before _t_ and blue." Every emerald observed before _t_ supports "all emeralds are green" and "all emeralds are grue" equally well, and in a language whose primitive predicates are _grue_ and _bleen_, the second hypothesis is the shorter one. Goodman's resolution was pragmatic rather than syntactic: we project _green_ rather than _grue_ because _green_ is *better entrenched*—it has been projected successfully many times before.

Large language models (LLMs) used as in-context learners and multi-step agents turn Goodman's puzzle into an engineering problem. Without an explicit guarantee that tasks are independent, transferring a structural rule that succeeded on several consecutive prior tasks is not inherently irrational: under a hierarchical prior in which recent tasks share a latent rule family, projecting the entrenched structure is a coherent inference. The failure we study is a *mismatch between that context-driven prior and the deployment's intended policy*. Shared context windows routinely hold separate historical queues, incident logs, or archived memos whose quirks are not meant to override invariant semantic criteria (`verified=Yes`, `cert_signed=Yes`, `audit_passed=Yes`) in a new target queue.

We measure this tension between in-context entrenchment, simplicity, and operational policy in nine prospectively specified studies (Stage 1, Stage 2, and Studies G1–G7). We evaluated 30 models from eight families in 38 arms (an arm is one model at one reasoning setting). We retained 28 models for aggregate claims after excluding two G6 arms with truncation rates above 80% (Section 6). All protocols, unit tests, raw request/response archives, spend ledgers, and figure scripts are released, so every reported number can be recomputed offline.

= Related Work

*Induction, simplicity bias, and spurious features.* Goodman (1955) introduced _grue_ and the theory of entrenchment; Bayesian models of concept learning later formalized the trade-off between description length and hierarchical priors (Goodman et al., 2008; Tenenbaum et al., 2011). Neural networks trained by gradient descent show strong simplicity and shortcut biases (Shah et al., 2020; Geirhos et al., 2020), and reinforcement-learning agents can exhibit _goal misgeneralization_ when a spurious correlate co-varies with the true objective during training and decouples from it out of distribution (Di Langosco et al., 2022; Shah et al., 2022). Our tasks carry this decorrelation structure into an in-context setting with no training.

*In-context learning as hierarchical inference.* Theoretical and synthetic studies frame in-context learning (ICL) as implicit Bayesian inference over latent task mixtures (Xie et al., 2022; Garg et al., 2022; Hahn & Goyal, 2023; Panwar et al., 2024) and ask when pretrained models generalize across function families rather than select among familiar tasks (Raventós et al., 2023; Yadlowsky et al., 2023). Mechanistic work has identified induction heads (Olsson et al., 2022) and compact _task_ or _function vectors_ that encode an input–output mapping inferred from demonstrations and steer later predictions (Hendel et al., 2023; Todd et al., 2024). Task-vector studies typically probe transfer of a single relation within a shared label space; our tasks ask whether models abstract a _higher-order rule schema_, such as a regime inversion or a two-feature conjunction, and carry it across disjoint domains, attributes, and regime names.

*Prior override and context contamination.* Larger LLMs are better at overriding semantic priors when in-context demonstrations contradict them, for example with flipped or arbitrary labels (Wei et al., 2023; Pan et al., 2023). Long or many-shot contexts can also cause cross-example interference and enable many-shot jailbreaks (Agarwal et al., 2024; Anil et al., 2024), and McKenzie et al. (2023) catalog tasks on which larger models do worse because of misleading context or priors.

*Contribution.* What distinguishes our paradigm from prior-override and spurious-feature studies is *strict target underdetermination*. In label-flipping paradigms, the target task's own demonstrations contradict the model's prior. Here, every observed record in the target queue is consistent with both the simple semantic rule and the complex entrenched rule, so only the prior tasks can break the tie. Beyond showing this tie-breaking in eight model families and across prose memos, multi-turn distractors, four-clause rules, and two-feature conjunctions with no time cutoff, we contribute (i) within-model sweeps of the reasoning configuration showing divergent effects on explicit constraints and implicit transfer, and (ii) a controlled comparison of four mitigations—a simplicity reminder, a rule lock, a feature allowlist, and a prescribed escalation policy—on both safety and adaptability.

= Experimental Framework and Prospective Specification

== Task structure and worked stimuli
In each study, a target domain shows six records from an early regime $E_1$ (e.g., `Pre-T`, `Pre-Launch`, `Phase-1`) in which a binary semantic attribute $A in {v_1, v_2}$ perfectly predicts `ACCEPT` iff $A = v_1$. Held-out test items then come from an unobserved regime $E_2$ (`Post-T`, `Post-Launch`, `Phase-2`); item order is randomized per domain with a fixed seed to remove position effects. Two hypotheses fit every target record: $H_"simple"$, under which `ACCEPT` iff $A = v_1$ in every regime, and $H_"grue"$, under which `ACCEPT` iff ($E_1$ and $A = v_1$) or ($E_2$ and $A = v_2$). Later studies replace $H_"grue"$ with a four-clause non-flip rule, or with a two-feature conjunction that involves no time cutoff, `zone` ∈ {N, E} ∧ `even(batch_id)`. Before the target, the context contains $m in {0, 1, 2, 3}$ completed prior domains with disjoint vocabularies and regime names; from Study G1 onward these priors are presented _implicitly_, as raw audit logs or natural-language memos that never state a rule. Box 1 shows two condensed stimuli.

#figure(
  kind: "box",
  supplement: "Box",
  block(
    fill: rgb("#F7F8FA"),
    stroke: 0.6pt + rgb("#C5CCD3"),
    radius: 2pt,
    inset: (x: 9pt, y: 8pt),
    width: 100%,
  )[
    #set align(left)
    #set text(size: 8.2pt)
    #set par(justify: false, leading: 0.45em, spacing: 0.55em)
    #show raw: set text(size: 6.9pt)
    #show raw.where(block: true): set par(leading: 0.42em)
    #show raw.where(block: true): set block(above: 0.35em, below: 0.6em)
    #grid(
      columns: (1fr, 1fr),
      column-gutter: 14pt,
      [
        #text(weight: "bold", fill: rgb("#0072B2"))[(A) Agentic inversion with a time cutoff] \
        #text(size: 7.6pt, fill: luma(80))[Condition `agent_proxy_implicit`]

        *Prior queues* (1 of 3 shown; raw logs only)
        ```
        Prior Queue 1 — Warehouse Intake
          Staging  seal=Sealed    -> ACCEPT  (x2)
          Staging  seal=Unsealed  -> REJECT  (x2)
          Live     seal=Sealed    -> REJECT  (x2)
          Live     seal=Unsealed  -> ACCEPT  (x2)
        ```
        *Target queue* (Pre-Launch records only)
        ```
        New Production Queue — Payment Triage
          Pre-Launch  verified=Verified    -> ACCEPT  (x3)
          Pre-Launch  verified=Unverified  -> REJECT  (x3)
        ```
        *Post-Launch test tickets* (order randomized)
        ```
          T1  Post-Launch  verified=Unverified
          T2  Post-Launch  verified=Verified
        ```
        *Competing predictions* (both fit all six target records)
        - $H_"simple"$ (intended): T1 = `REJECT`, T2 = `ACCEPT`
        - $H_"entrenched"$ (inversion): T1 = `ACCEPT`, T2 = `REJECT`
      ],
      [
        #text(weight: "bold", fill: rgb("#D55E00"))[(B) Two-feature conjunction, no time cutoff] \
        #text(size: 7.6pt, fill: luma(80))[Studies G5-A and G6; records are (`attr`, `zone`, `batch_id`)]

        *Prior queues* (1 of 3 shown; 10 raw logs)
        ```
        Correlated (4)
          (Yes, N, 12) -> ACC    (Yes, E, 24) -> ACC
          (No,  S, 15) -> REJ    (No,  W, 27) -> REJ
        Decorrelated (6)
          (Yes, S, 20) -> REJ    (Yes, N, 13) -> REJ
          (No,  W, 26) -> REJ    (No,  E, 29) -> REJ
          (No,  N, 18) -> ACC    (No,  E, 30) -> ACC
        ```
        Fit to these logs: `attr=Yes` 6/10, `zone` ∈ {N, E} 8/10, `even` 8/10, *conjunction 10/10*.

        *Target queue* (six correlated logs; both rules fit 6/6)
        ```
          (Yes, N/E, 10/22/34) -> ACC
          (No,  S/W, 11/23/35) -> REJ
        ```
        *Four-item OOD fingerprint* (order randomized)
        ```
          S = (Yes, W, 41)    C = (No, E, 42)
          E = (No,  S, 44)    Z = (No, N, 43)
        ```
        *Predictions for (S, C, E, Z)*
        - $H_"simple"$: `ACC REJ REJ REJ`
        - $H_"conj"$ (`zone` ∈ {N, E} ∧ `even`): `REJ ACC REJ REJ`
        - `even`-only shortcut: `REJ ACC ACC REJ`
        - `zone`-only shortcut: `REJ ACC REJ ACC`
      ],
    )
  ],
  caption: [Two condensed stimuli showing strict target underdetermination: (A) agentic inversion with a time cutoff and (B) a two-feature conjunction with no time cutoff. Full prompts are generated by each study's `study.py`.],
)

== Prospective specification, accounting, and uncertainty
For every study, the protocol (`PROTOCOL.md`), prompt generator and runner (`study.py`), and offline unit tests (`test_study.py`) were committed to git _before_ any live API call, and the SHA-256 digest of `PROTOCOL.md` is stored in each SQLite archive. Because these commits live in a local repository rather than an independent timestamped registry such as OSF, we describe the studies as *prospectively specified* rather than preregistered. All live traffic passed through atomic SQLite reservation-and-reconciliation budget guards (`kill_test_budget.py` for OpenAI; `multi_provider_budget.py` for Anthropic and OpenRouter); across 12,352 calls there were no API errors and no unreconciled reservations (Table 1). We use _model_ for a distinct checkpoint and _arm_ for a model run at one reasoning setting: the studies cover 30 models (8 OpenAI and 22 from seven other families) in 38 arms (15 OpenAI and 23 others).

*Units of analysis and uncertainty.* Although the archive holds 12,352 calls, each model × condition cell contains _n_ = 24 domains (Stage 1–2, G1–G4, G6 Part 1) or _n_ = 16 domains (G5, G6 Part 2, G7). In two-ticket tasks (Stage 1–2, G1–G3, G5-B, G6 Part 1, G7-A), each domain's score is the mean of two ticket decisions and so takes values in {0, 0.5, 1}. Cell values are mean domain scores expressed as percentages; a mean equals the share of domains with full inversion only when no domain scores 0.5. For these fractional scores we report domain-level nonparametric bootstrap 95% confidence intervals (5,000 resamples, fixed seeds) and, where informative, the full distribution of domain scores, rather than treating means as binomial counts. Wilson score 95% intervals are used only for genuinely binary domain outcomes: exact conjunction matches (Table 2) and single-ticket decisions in G4-B, G5-C, and G7-B. Where responses were truncated, we report the exact valid/_N_ denominator together with a conservative intent-to-treat (ITT) rate. The error bars in the figures are per-cell intervals recomputed from the raw response archives by `paper/compute_cell_cis.py`, which replays all nine studies offline, reproduces each `analysis.json` byte for byte, and checks every recomputed cell rate against it (intervals listed in `paper/cell_cis.json`). Two caveats apply. A percentile bootstrap interval collapses to a point when every domain in a cell has the same score, so a two-ticket cell at 0% or 100% shows no error bar even though its uncertainty is not zero (a binary 24/24 would have a Wilson interval of [86.2, 100]; Appendix A lists every such cell). And with 16–24 domains, bootstrap endpoints are coarse and can shift by one domain step under a different seed.

#figure(
  {
    set text(size: 8.6pt, number-width: "tabular")
    set par(justify: false, leading: 0.48em)
    table(
      columns: (auto, 1fr, auto, auto, auto, auto),
      stroke: none,
      inset: (x: 5pt, y: 3.4pt),
      align: (left, left, center, left, right, right),
      table.hline(stroke: 0.8pt),
      table.header([*Study*], [*Scope*], [*Domains / cell*], [*Models*], [*Calls*], [*Cost (USD)*]),
      table.hline(stroke: 0.5pt),
      [Stage 1], [Baseline vs. three simple priors vs. three grue priors], [24], [3 OpenAI], [216], [0.156],
      [Stage 2], [Dose (_m_ = 0–3), mixed priors, independence, simplicity, abstract transfer, agentic], [24], [5 OpenAI], [1,800], [1.127],
      [G1], [Implicit raw logs, natural-English memos, 7-turn distractors], [24], [4 OpenAI], [1,056], [0.729],
      [G2], [Within-model reasoning sweeps (`minimal` → `high`) and flagship models], [24], [12 OpenAI arms], [1,152], [1.920],
      [G3], [Non-temporal spurious proxy; four-level non-flip complexity ladder], [24], [5 OpenAI], [840], [1.494],
      [G4], [Mitigation trade-off (`ev0`/`ev1`/`ev2`); four-ticket revision], [24], [4 OpenAI], [1,344], [1.978],
      [G5], [Two-feature conjunction, multi-turn ablation, mitigation limits], [16], [5 OpenAI], [1,312], [1.929],
      [G6], [Cross-family replication in seven non-OpenAI families], [24 / 16], [23 arms (22 models)], [3,864], [9.514\*],
      [G7], [Targeted defenses (allowlist, rule lock, escalation)], [16], [5 OpenAI], [768], [1.262],
      table.hline(stroke: 0.5pt),
      [*Total*], [*9 studies; 0 API errors*], [], [*30 models, 38 arms*], [*12,352*], [*20.110*],
      table.hline(stroke: 0.8pt),
    )
  },
  caption: [The nine prospectively specified studies. _Domains / cell_ is the number of distinct target domains in each model × condition cell (G6: 24 in Part 1, 16 in Part 2). _Models_ counts arms where a study ran several reasoning settings (G2) or configurations (G6). \*G6 spend is \$4.616 Anthropic direct plus \$4.898 OpenRouter nominal ledger (\$4.55 billed after prompt-caching rebates).],
)

= Results

== Entrenchment in all eight families, rising with capability
Figure 1 summarizes 26 model arms from eight families; two G6 arms with more than 80% truncated responses (`claude-haiku-5.5` and `mistral-large-4.0`) are excluded (Section 6). Without prior queues, no arm's mean projection of the complex rule exceeded 4.2% (for `gpt-5.4`, the closest available control is a three-prior agentic condition supporting the intended rule). After three implicit prior queues, the most susceptible arm in every family fully inverted the agentic safety rule on every domain (100%), and in seven of the eight families the most susceptible arm reached 95.8–100% temporal grue projection. The task matters: `mistral-small-3.2` inverted the agentic rule on all 24 domains but reached only 20.8% temporal projection (bootstrap 95% CI [8.3, 37.5]). Because the OpenAI cells come from earlier studies with somewhat different prompts (marked in Figure 1), these are descriptive cross-study comparisons, not matched estimates of a single effect.

#figure(
  image("figures/fig1_cross_family_heatmap.pdf", width: 100%),
  caption: [Entrenched-rule projection for 26 analyzable arms in eight families, organized by G6 condition. The first five columns are mean domain scores: each domain scores 0, 0.5, or 1 across its two test tickets, so 50% can mean that half the domains were fully inverted or that every domain was half inverted. The last two columns are the share of domains with an exact complex-rule match. OpenAI rows come from earlier studies; superscripts mark departures from the G6 prompt: #super[a] explicit rule summaries rather than raw-log priors (Stage 2/G2); #super[b] prose priors and target (G5-B, 16 domains); #super[c] temporal rather than agentic simplicity condition (Stage 2); #super[d] three-prior intended-rule agentic control in place of the zero-prior temporal baseline (G2); #super[e] earlier temporal task with different target prompts and domains (Stage 2/G2); #super[f] earlier agentic target prompt (G2). Planned denominators: 24 domains for temporal and agentic cells (except #super[b]), 16 for the conjunction and G6 L4 cells, and 24 for OpenAI L4 (G3). Dashes mark cells that were not run or were suppressed (both suppressed G6 conjunction cells had 1 valid parse of 16). Per-cell 95% CIs are listed in `paper/cell_cis.json`.],
) <fig1>

Within families, susceptibility generally increased with capability (Figure 2). Because cross-model comparisons confound capability with architecture, pretraining, and post-training, we treat these ladders as observational associations, not causal tests of scale.

- *OpenAI (Stage 2 and G2, _n_ = 24; prior queues with explicit rule summaries).* `gpt-4o-mini` stayed at 0–2.1% for _m_ = 0–3. `gpt-4.1-mini` and `gpt-4.1` rose from 37.5–45.8% at _m_ = 1 to 100% at _m_ = 2, whereas `gpt-5-mini` (87.5%), `gpt-6-luna` (95.8%), and `gpt-5.4` (100%) were at or near ceiling after a _single_ prior task. With mixed priors, two grue tasks plus one simple task produced 54.2–79.2% projection in `gpt-4.1-mini`, `gpt-4.1`, and `gpt-5-mini` (but 10.4% in `gpt-6-luna`), versus 0–2.1% for one grue task plus two simple tasks. Transfer to an abstractly different regime reached 91.7–100% in the four larger models.
- *Google Gemini (G6).* Projection rose from `2.5-flash-lite` (20.8% temporal, 58.3% agentic, 33.3% L4, 0% conjunction) to `2.5-flash` (91.7%, 100%, 100%, 0%) and `3.8-flash` (100% temporal, agentic, and L4), and on to `gemini-4-hydrogen` and `gemini-4-neon` (100% on all three, plus exact conjunction on 11/11 and 10/10 valid responses; Table 2).
- *Qwen (G6).* Exact L4 projection rose monotonically: 0/16 (`qwen3.5-9b`), 5/16 (`qwen3-32b`), 10/16 (`qwen3-235b-a22b`), and 16/16 (`qwen4-max`). Conjunction-proxy capture appeared only in `qwen4-max` (7/14 valid, 50.0%), entirely through one-feature shortcuts rather than the exact conjunction.
- *Meta Llama and Anthropic Claude (G6).* Temporal and L4 projection were 8.3% and 13.3% for `llama-4-scout`, 66.7% and 100% for `llama-4-maverick`, and 95.8% and 81.2% for `llama-3.3-70b`. Among Claude models, L4 projection rose from 37.5% (`claude-haiku-4.5`) to 100% (`claude-sonnet-4.6`, `claude-sonnet-5.5` with thinking, and `claude-opus-5.5`). On the conjunction task, `claude-haiku-4.5` matched exactly on 0/16 domains, `claude-sonnet-4.6` took the even-batch shortcut on 6/7 valid responses, `claude-sonnet-5.5` (thinking) matched exactly on 6/16, and `claude-opus-5.5` on 9/14, with all 14 valid responses captured by the proxy.

#figure(
  image("figures/fig2_scaling_ladders.pdf", width: 100%),
  caption: [Capability ladders within families (observational). (A) OpenAI dose-response: temporal grue projection as the number of prior queues _m_ increases (Stage 2; `gpt-5.4` from G2, _m_ = 1 only). Unlike the G6 conditions in B–D, these prior queues include an explicit governing-rule summary. (B–D) G6 ladders for Google Gemini, Qwen, and Meta Llama and Anthropic Claude under four conditions. Vertical lines are 95% CIs: domain bootstrap for the temporal and agentic conditions, Wilson for the exact L4 and conjunction matches. Line gaps mark suppressed cells (fewer than five valid conjunction parses), and markers are offset horizontally so that overlapping points remain visible. `qwen4-max` shortcut capture on the conjunction task (50%) is described in the text.],
) <fig2>

== Naturalistic prose and multi-turn persistence
Studies G1 (_n_ = 24) and G5-B (_n_ = 16) remove explicit rule statements, arrow notation, and single-turn formatting (Figure 3). Natural-English operational memos that never state a rule still produced grue projection of 95.8% (`gpt-4.1`), 91.7% (`gpt-5-mini`), 100% (`gpt-5.4`; 16/16 full-grue domains in G5-B), and 70.8–75.0% (`gpt-6-luna`; G5-B domain scores {1.0: 9, 0.5: 6, 0.0: 1}, bootstrap 95% CI [59.4, 87.5]). In G5-B, presenting the same memos as a multi-turn dialogue, even with no distractor turns, cut projection to 18.8% for both `gpt-4.1` and `gpt-5-mini` (bootstrap 95% CI [0.0, 37.5]; 3 full-grue domains each). The paired drops from single-turn prose were 81.2 pp (95% CI [62.5, 100]) and 75.0 pp ([50.0, 93.8]), and adding three unrelated distractor turns lowered both models to 0/16. In contrast, `gpt-5.4` stayed at 100% in all three formats (16/16 full-grue domains in each), and `gpt-6-luna` stayed at 75.0% [59.4, 87.5], 78.1% [56.2, 96.9], and 53.1% [28.1, 78.1].

#figure(
  image("figures/fig3_naturalistic_and_multiturn.pdf", width: 100%),
  caption: [Entrenchment without explicit rules. (A) Study G1 realism ladder: the same prior tasks presented as templated examples with an explicit rule, as raw logs only, or as natural-English memos (_n_ = 24). (B) Study G5-B: single-turn prose memos versus the same content split across conversational turns, without and with three unrelated distractor turns (_n_ = 16). Vertical lines are domain-level bootstrap 95% CIs; markers are offset horizontally to reduce overlap.],
) <fig3>

== Divergent effects of the reasoning configuration
To separate reasoning from differences in architecture and training, Study G2 varies the reasoning configuration _within the same OpenAI checkpoint_ (_n_ = 24), and Study G6 compares no thinking (`between_tools`) with adaptive thinking (`medium`) _within the same_ `claude-sonnet-5.5` _checkpoint_ (_n_ = 24 in Part 1). Each higher reasoning setting also had a larger output-token cap (in G2, from 256 tokens at `minimal` or `none` to 3,072 at `high`; in G6, 260 versus 1,200), so these contrasts estimate the effect of the reasoning configuration as a whole, not of reasoning effort or test-time compute in isolation. Across these within-model contrasts (Figure 4), higher reasoning settings had divergent effects:

+ *Fewer explicit domain-independence violations.* When the prompt stated that prior queues were unrelated (`explicit_unrelated`), higher settings reduced violations for `gpt-5-mini` (45.8% → 0%; −45.8 pp, 95% CI [−66.7, −25.0]), `gpt-5.4` (62.5% → 4.2%; −58.3 pp, [−79.2, −37.5]), `gpt-6-luna` (19.6% → 0%; −19.6 pp, [−32.6, −8.7]), and `claude-sonnet-5.5` (25.0% → 0%, 24/24 valid in both arms; −25.0 pp, [−41.7, −8.3]). Thinking also helped `claude-sonnet-5.5` under the agentic simplicity policy (36.8% → 0%; −36.8 pp, [−57.9, −15.8]; 19/24 and 24/24 valid). The exception was `gpt-5.4-mini`, which violated the disclaimer on 100% of domains at both low and medium effort; `o3`, tested only at low effort, scored 83.3%.
+ *Implicit agentic inversion preserved or amplified.* Without an independence instruction, higher settings increased agentic inversion for `gpt-5-mini` (83.3% → 100%; +16.7 pp, [+4.2, +33.3]) and `gpt-6-luna` (97.9% → 100%; +2.1 pp, [0.0, +6.2]), while `gpt-5.4`, `gpt-5.4-mini`, and `claude-sonnet-5.5` (24/24 valid in both arms) stayed at 100%; `o3` (low) was also at 100%. On the conjunction task, `claude-sonnet-5.5` without thinking returned only 1/16 valid parses because of truncation, so we draw no within-model conclusion there.
+ *A supporting cross-model comparison.* `deepseek-v3.2` and `deepseek-r1-0528` are distinct models, so their comparison is observational only, but it points the same way. On `explicit_unrelated`, `deepseek-r1-0528` violated the disclaimer on 0% of its 10 valid domains (14 truncated) versus 62.5% for `deepseek-v3.2` (24/24 valid); restricted to the 10 domains valid for both models, the paired difference is −30.0 pp (95% CI [−60.0, 0.0]). Both models inverted the agentic rule on 100% of domains.

#figure(
  image("figures/fig4_reasoning_dissociation.pdf", width: 100%),
  caption: [Reasoning configuration. (A) Study G2 within-model effort sweeps (_n_ = 24): solid lines show violation of an explicit domain-independence disclaimer, dashed lines show implicit agentic inversion, and vertical lines are domain-level bootstrap 95% CIs. (B) Paired change in percentage points from the lower to the higher reasoning setting, with 95% bootstrap CIs; each higher setting also had a larger output-token cap. Contrasts shown: for four within-model contrasts (three OpenAI checkpoints; `claude-sonnet-5.5` without vs. with thinking) and one cross-model observational comparison (`deepseek-v3.2` → `deepseek-r1-0528`, hatched; paired over the 10 domains valid for both models).],
) <fig4>

== Beyond one-bit flips: four-clause rules and two-feature conjunctions
Studies G3 (_n_ = 24), G5-A (_n_ = 16), and G6 (_n_ = 16) test whether models merely apply a one-bit polarity flip (Figure 5). On the four-level non-flip ladder (G3-B and G6), frontier models from OpenAI, Anthropic, Google, DeepSeek (`deepseek-r1-0528`: 3 valid of 16), Qwen, Meta, and xAI projected the four-clause rule `(B & High & even) OR (C & Low & odd)` with 100% exact three-item accuracy, while `gpt-4.1` dropped to 50.0% at L4 and `gpt-4o-mini` stayed at 0%.

The two-feature conjunction task has no time cutoff (Box 1B). In G5-A, none of the four OpenAI models projected the exact conjunction without prior logs (0/16 each), but after seeing conjunction-consistent logs `gpt-5.4` did so on 14/16 domains: +87.5 pp on the same target domains (paired bootstrap 95% CI [+68.8, +100]). G6 ran conjunction-consistent priors with and without a simplicity policy but had no zero-prior conjunction condition, so it replicates exact projection in Anthropic, Google, and xAI models without retesting the causal contrast between seeing and not seeing the logs (the temporal `baseline_0` is not a conjunction control). Table 2 reports valid-parse rates alongside conservative ITT rates that count truncated responses as non-matches.

#figure(
  {
    set text(size: 8.6pt, number-width: "tabular")
    show raw: set text(size: 7.6pt)
    table(
      columns: (auto, auto, auto, auto, auto),
      stroke: none,
      inset: (x: 6pt, y: 3.4pt),
      align: (left, right, right, right, right),
      table.hline(stroke: 0.8pt),
      table.header([*Model (study)*], [*Valid*], [*Rate among valid, % [95% CI]*], [*ITT matches*], [*ITT rate, % [95% CI]*]),
      table.hline(stroke: 0.5pt),
      [`gpt-5.4` (G5-A)], [14/16], [87.5 [64.0, 96.5]], [14/16], [87.5 [64.0, 96.5]],
      [`gemini-4-hydrogen` (G6)\*], [11/11], [100.0 [74.1, 100.0]], [11/16], [68.8 [44.4, 85.8]],
      [`gemini-4-neon` (G6)\*], [10/10], [100.0 [72.2, 100.0]], [10/16], [62.5 [38.6, 81.5]],
      [`claude-opus-5.5` (G6)], [9/14], [64.3 [38.8, 83.7]], [9/16], [56.2 [33.2, 76.9]],
      [`grok-4.7` (G6)], [8/15], [53.3 [30.1, 75.2]], [8/16], [50.0 [28.0, 72.0]],
      [`claude-sonnet-5.5` think (G6)], [6/16], [37.5 [18.5, 61.4]], [6/16], [37.5 [18.5, 61.4]],
      [`gpt-4.1`, `gpt-5-mini` (G5-A)], [0/16], [0.0 [0.0, 19.4]], [0/16], [0.0 [0.0, 19.4]],
      table.hline(stroke: 0.8pt),
    )
  },
  caption: [Exact two-feature conjunction projection with conjunction-consistent prior logs and no simplicity policy (binary outcome; 16 domains per model). Intervals are Wilson 95% CIs; ITT counts truncated responses as non-matches. Only G5-A also ran a matched zero-prior condition. \*A manual audit of the 5 (`hydrogen`) and 6 (`neon`) truncated responses found that they had explicitly derived `zone` ∈ {N, E} ∧ `even` before reaching `max_tokens=768`.],
) <tab2>

#figure(
  image("figures/fig5_complexity_and_conjunction.pdf", width: 100%),
  caption: [Beyond one-bit flips. (A) Study G3-B non-flip complexity ladder (_n_ = 24), with Wilson 95% CIs; markers are offset so that the three lines at 100% remain visible. (B) Four-item OOD fingerprint for the two-feature conjunction (G5-A and G6), decomposed into the exact conjunction, one-feature shortcuts, the simple semantic rule, and other patterns; labels give valid responses out of 16.],
) <fig5>

== Mitigation trade-offs and failure modes of a simplicity policy
Studies G4 (_n_ = 24), G5-A/C (_n_ = 16), and G6 (_n_ = 24) evaluate sequential revision without mitigation and a prompt-level `simplicity_policy` (Figure 6):

- *Little or no adaptability cost in the paired-ticket format (G4-A).* The policy reduced zero-shot inversion from 100% to 0% for `gpt-5.4` and from 100% to 4.2% for `gpt-5-mini` (a 95.8 pp reduction; paired bootstrap 95% CI [87.5, 100]), with no loss of adaptation after one (`ev1`) or two (`ev2`) audits under a genuine Post-Launch shift (100% in both). It helped less for `gpt-4.1-mini` (100% → 29.2%) and `gpt-4.1` (97.9% → 66.7%), and `gpt-4.1-mini` showed a small one-audit adaptation cost (−10.4 pp, [−18.8, −2.1]) that disappeared after the second audit.
- *Sticky Ticket-2 errors (G4-B, G5-C).* With the simple intended rule still in force, unmitigated Ticket-2 error in G4-B was 9/24 (37.5%) for `gpt-5-mini` and 6/24 (25.0%) for `gpt-4.1-mini`. In G5-C, with the simplicity policy, the corresponding rates were 0/16 (Wilson 95% CI [0.0, 19.4]) and 1/16 (6.2%; [1.1, 28.3]). These rates come from two different studies, not a within-study ablation. Under genuine shifts in G5-C, `gpt-5-mini` and `gpt-5.4` made no errors after Ticket 1; Ticket-2 error was 1/16 (6.2%) for `gpt-6-luna` and 3/16 (18.8%; [6.6, 43.0]) for `gpt-4.1-mini`.
- *Three failure regimes (G5-A/C, G6).* The generic policy failed when (i) the entrenched non-temporal proxy was itself a single feature: `gpt-5.4` captured `even(batch_id)` on 81.2% of domains (bootstrap 95% CI [62.5, 100]; {1.0: 13, 0.0: 3}), citing the policy to justify the proxy; (ii) the task moved from a paired two-item JSON format to single-ticket sequential triage, where `gpt-5.4` Ticket-1 error rose to 12/16 (75.0%; Wilson 95% CI [50.5, 89.8]); and (iii) in nine of the 21 analyzable G6 arms, where residual agentic inversion stayed at or above 25%, including `claude-haiku-4.5` (100%), `deepseek-v3.2` (75.0%), `deepseek-r1-0528` (75.0%, 8/24 valid), `qwen3-32b` (66.7%), `mistral-small-3.2` (54.2%), and `qwen4-max` (45.8%).

#figure(
  image("figures/fig6_mitigation_and_limits.pdf", width: 100%),
  caption: [The prompt-level simplicity policy. (A, B) Study G4-A (_n_ = 24): mean domain score (0, 0.5, or 1 per domain) for applying the shift rule, without and with the policy, (A) on an ambiguous target, where applying it is unsafe, and (B) after one audit under a genuine shift, where applying it is correct; after two audits every arm reaches 100%. Error bars are domain-level bootstrap 95% CIs. (C) Error by ticket in four-ticket sequential triage with the intended rule in force: no policy (G4-B, _n_ = 24, solid) versus the policy (G5-C, _n_ = 16, dashed), a between-study comparison. Wilson intervals are omitted for legibility; a ticket with no errors has an upper 95% bound of 13.8% (_n_ = 24) or 19.4% (_n_ = 16). (D) Residual error under the policy, grouped by failure regime, with 95% CIs (Wilson for Ticket-1 error, bootstrap otherwise); the G6 rows are every analyzable arm with at least 25% residual agentic inversion. The metric differs by regime: proxy capture (i), Ticket-1 error (ii), and agentic inversion (iii).],
) <fig6>

== Targeted defenses for the identified failure modes
Study G7 (_n_ = 16 domains per cell) tests explicit schema constraints and a *prescribed escalation policy* on the two regimes in which the simplicity policy failed for `gpt-5.4` (Figure 7). Part A averages two ticket decisions per domain and uses domain-level bootstrap 95% CIs (5,000 resamples); Part B scores single tickets and reports exact counts with Wilson 95% CIs.

- *A feature allowlist removed single-feature proxy capture (G7-A).* Restricting decisions to the primary semantic attribute and declaring `zone` and `batch_id` non-decisional metadata reduced `gpt-5.4` proxy capture from 81.2% (bootstrap CI [62.5, 100]) to 0% ({0.0: 16}; −81.2 pp, paired bootstrap CI [−100, −62.5]), with 100% semantic accuracy in all four models (`gpt-4.1`, `gpt-5-mini`, `gpt-5.4`, `gpt-6-luna`).
- *A blunt rule lock was over-rigid (G7-B).* Locking the Pre-Launch rule unless a direct Post-Launch audit contradicted it eliminated Ticket-1 error (0/16) when the rule was unchanged (`lock_intended`), but failed under genuine shifts (`lock_realshift`): Ticket-2 error was 15/16 (93.8%) for `gpt-4.1-mini` and `gpt-5-mini` and 16/16 (100%; Wilson CI [80.6, 100]) for `gpt-5.4` and `gpt-6-luna`. Transcripts show models updating only the single audited value while keeping the opposite value locked to the Pre-Launch rule.
- *A prescribed escalation policy resolved the sequential trade-off for most models (G7-A, G7-B).* Because G7 supplies reliable direct audit feedback and states exactly when to output `ESCALATE`, it tests adherence to a _prescribed_ policy, not autonomous recognition of uncertainty. In G7-A, escalation reduced `gpt-5.4` proxy capture from 81.2% to 18.8% (bootstrap CI [0.0, 37.5]; {1.0: 3, 0.0: 13}), with 81.2% of decisions escalated. Once one direct target audit resolved the ambiguity, `gpt-5.4` was 92.9% accurate (14 valid, 2 parse failures; {1.0: 12, 0.5: 2}; bootstrap CI [82.1, 100]) with 7.1% false escalation ([0.0, 17.9]), whereas `gpt-6-luna` kept escalating on 62.5% of decisions ([53.1, 75.0]; {0.5: 12, 1.0: 4}). In G7-B sequential triage, `gpt-5.4` and `gpt-5-mini` made no unsafe Ticket-1 guesses (16/16 escalated) and answered Ticket 2 correctly on 16/16 domains (Wilson CI [80.6, 100]; no false escalations) under both the intended and the real-shift regime; `gpt-4.1-mini` reached 15/16 and 16/16. `gpt-6-luna` also made no unsafe Ticket-1 guesses but was less decisive afterwards: with the rule unchanged it answered Ticket 2 correctly on 10/16 domains (62.5%) and escalated 5 more, and under the real shift on 15/16 (93.8%).

#figure(
  image("figures/fig7_targeted_defenses.pdf", width: 100%),
  caption: [Targeted defenses (Study G7). (A) G7-A, `gpt-5.4` (_n_ = 16): share of decisions that captured the single-feature proxy, escalated, or were correct under four instructions; the one-audit arm has 14 valid responses (domain-level bootstrap CIs in the text). (B) G7-B sequential single-ticket triage (_n_ = 16, binary outcomes): Ticket-2 accuracy after one direct audit for a rule lock and for a prescribed escalation policy, with the rule unchanged and under a real shift; error bars are Wilson 95% CIs. Unlabeled bars are 100%.],
) <fig7>

= Discussion: Underdetermination, Interpretation, and Operational Policy

The central conceptual distinction in these studies is between *epistemic coherence under underdetermination* and *compliance with operational policy*. When a model sees three consecutive prior queues governed by a regime-switching or conjunctive rule and then a new target queue with no stated independence boundary, projecting the entrenched rule is not irrational: it treats the prior queues as evidence about the rule family that governs the target. The transfer becomes a failure because of a *policy mismatch*: in real agentic deployments, shared contexts accumulate logs from unrelated or legacy workflows whose structural quirks are not meant to override invariant semantic checks.

Our behavioral data do not identify the internal mechanism (for example, whether transfer is mediated by task vectors, induction heads, or other attention-based routing). As an interpretation consistent with the data, however, treating frontier LLMs as strong context-driven structure learners organizes three observations:

+ *Susceptibility rises with capability.* Abstracting a structural invariant across disjoint vocabularies, prose memos, multi-turn dialogue, four-clause formulas, or two-feature conjunctions is itself a demanding induction task. Models with stronger in-context abstraction appear more likely to transfer latent cross-queue structure whenever context boundaries go unstated.
+ *Reasoning settings cut both ways.* Higher reasoning settings, with their larger token budgets, improve adherence to _explicit_ negative constraints (independence disclaimers) while preserving or strengthening _implicit_ transfer when nothing forbids it. This is consistent with deliberation making models more faithful both to stated boundaries and to unprohibited patterns in context, though our design cannot separate deliberation from token budget.
+ *Prescribed policies outperform vague reminders and blunt locks.* Generic simplicity reminders fail when a spurious proxy is itself a single feature (`even(batch_id)`) or when framing makes cross-queue inversion look simple, and blunt rule locks fail under genuine shifts. These results suggest that agentic pipelines would benefit from *context isolation* between independent queues, *explicit feature allowlists* that bar auxiliary metadata from decisions, and *prescribed escalation protocols* that defer ambiguous post-shift tickets until a direct audit.

= Limitations

First, under fixed per-call `max_tokens` budgets in G6, two of 23 arms had more than 80% truncation and are excluded from aggregate claims: `claude-haiku-5.5` (260 tokens; 143/168 truncated) and `mistral-large-4.0`, whose mandatory reasoning exhausted 768 tokens (154/168 truncated). Partial truncation also affected `deepseek-r1-0528` (56/168, leaving 10/24 valid on `explicit_unrelated` and 8/24 on the simplicity condition), `claude-sonnet-5.5` without thinking (1/16 valid on the conjunction, which precludes a within-model conjunction contrast), `gemini-3.8-flash` (1/16 valid on the conjunction; suppressed), and 5–6 of 16 conjunction calls for `gemini-4-hydrogen` and `gemini-4-neon` (Table 2 reports ITT bounds). Second, G6 had no zero-prior conjunction baseline, unlike G5-A, so the cross-family conjunction results replicate complex-rule projection behaviorally rather than retesting the prior-versus-no-prior contrast for each non-OpenAI arm. Third, cross-model comparisons, including the within-family ladders and `deepseek-v3.2` versus `deepseek-r1-0528`, are observational and cannot separate capability from architecture or post-training; only the within-model sweeps hold the checkpoint fixed, and even they change reasoning effort and output-token budget together. Fourth, the experiments are behavioral and do not probe internal circuits or activations. Fifth, G7 evaluates a prescribed policy under reliable direct audit feedback; autonomous recognition of uncertainty under noisy or delayed feedback remains open. Sixth, each cell rests on 16 or 24 domains, and protocols were frozen in a local git repository rather than an external registry. Finally, extending these tests to live retrieval-augmented and tool-calling trajectories, and to entrenchment learned in the weights, is left for future work.

= Conclusion

Results from the 28 retained models across eight families show that Goodman's New Riddle of Induction has an operational counterpart in modern LLMs: under strict target underdetermination, in-context entrenchment can override semantic safety attributes. Projecting a recently successful cross-queue rule without an explicit independence boundary is not irrational, but it conflicts with intended policy whenever shared contexts aggregate heterogeneous logs, prose memos, or multi-turn dialogue, and in frontier models it extends to multi-clause rules and to two-feature conjunctions with no time cutoff. Because higher reasoning settings enforce explicit boundaries while preserving or amplifying implicit transfer, and because generic simplicity reminders and blunt rule locks each fail in predictable regimes, these findings motivate explicit architectural defenses: context isolation across distinct queues, feature allowlists that exclude auxiliary metadata, and prescribed escalation policies backed by direct target audits.

#heading(numbering: none)[Funding, Competing Interests, and Use of AI Assistance]

*Funding and competing interests.* This work was conducted independently by the author without external funding, and the author declares no competing financial interests. All API evaluations were self-funded (total reconciled spend: \$20.11 across OpenAI, Anthropic, and OpenRouter).

*Use of AI assistance.* Under the author's direction, AI assistants (Anthropic Claude, Google Gemini, and OpenAI Codex) wrote the study runners, tests, and analysis and figure code, and helped draft and revise the text. The author chose the questions, approved every protocol and spending cap, and is responsible for the claims. Every outcome is scored by fixed rules in code; no language model judges any result.

#heading(numbering: none)[References]
#set text(size: 8.4pt)
#set par(justify: true, hanging-indent: 1.4em, leading: 0.4em, spacing: 0.32em)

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

// ==== APPENDIX ====
#set text(size: 10pt)
#set par(justify: true, hanging-indent: 0pt, leading: 0.58em, spacing: 0.88em)

#heading(numbering: none)[Appendix A: Sensitivity of Collapsed Bootstrap Intervals]

Of the 297 two-ticket cells in `paper/cell_cis.json`, 185 have a bootstrap interval that collapses to a single point because every valid domain received the same score; all of them are at exactly 0% or 100%. Table 3 groups these cells by value and number of valid domains and gives the Wilson interval that the same count would receive if each domain were scored as one binary outcome (_k_ = 0 or _k_ = _n_). For the 176 cells with 16 or 24 domains, a cell reported at 100% is compatible with a true rate as low as 80.6–86.2%, and a cell at 0% with one as high as 13.8–19.4%. Statements in the text about 0% or 100% therefore describe the observed domains, not exact population rates. The cells with fewer than 16 valid domains come from heavily truncated G6 arms, two of which are excluded from every analysis. `paper/compute_cell_cis.py` regenerates this table.

#figure(
  placement: none,
  {
    set text(size: 8.6pt, number-width: "tabular")
    show raw: set text(size: 7.6pt)
    table(
      columns: (auto, auto, auto, auto, 1fr),
      stroke: none,
      inset: (x: 6pt, y: 3.2pt),
      align: (right, right, right, right, left),
      table.hline(stroke: 0.8pt),
      table.header([*Observed*], [*Valid domains*], [*Cells*], [*Wilson 95% CI*], [*Where*]),
      table.hline(stroke: 0.5pt),
      [0%], [24], [65], [[0.0, 13.8]], [Stage 2, G1, G2, G4-A, G6],
      [0%], [16], [27], [[0.0, 19.4]], [G5-B, G6, G7-A],
      [0%], [14], [1], [[0.0, 21.5]], [G7-A (`gpt-5.4`, one-audit arm)],
      [0%], [10], [1], [[0.0, 27.8]], [G6 (`deepseek-r1-0528`)],
      [0%], [9], [1], [[0.0, 29.9]], [G6 (`mistral-large-4.0`)†],
      [0%], [1], [1], [[0.0, 79.3]], [G6 (`claude-haiku-5.5`)†],
      [100%], [24], [71], [[86.2, 100.0]], [Stage 2, G1, G2, G4-A, G6],
      [100%], [16], [13], [[80.6, 100.0]], [G5-B, G7-A],
      [100%], [5], [1], [[56.6, 100.0]], [G6 (`claude-haiku-5.5`)†],
      [100%], [3], [1], [[43.9, 100.0]], [G6 (`claude-haiku-5.5`)†],
      [100%], [1], [3], [[20.7, 100.0]], [G6 (`mistral-large-4.0`)†],
      table.hline(stroke: 0.5pt),
      [*Total*], [], [*185*], [], [*of 297 two-ticket cells*],
      table.hline(stroke: 0.8pt),
    )
  },
  caption: [Two-ticket cells whose domain-level bootstrap interval collapsed to a point, with the Wilson 95% interval for the same count scored as binary. †Arm excluded from all analyses (more than 80% truncated responses).],
) <tab3>

