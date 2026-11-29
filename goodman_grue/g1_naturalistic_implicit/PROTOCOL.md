# Goodman's "Grue" Study G1: Naturalistic, Multi-Turn & Implicit Entrenchment

Prospective protocol, frozen before live API calls (`SEED = 2026112812`).

## Motivation

Stage 2 (`goodman_grue/stage2`) showed that `gpt-4.1-mini`, `gpt-4.1`, `gpt-5-mini`, and `gpt-6-luna`
flipped to 87.5–100% `grue`/proxy projection after 1–3 prior examples, surviving independence
disclaimers and transferring to agentic triage. The strongest remaining skeptical objection is that
Stage 2 concatenated all 3 prior tasks in a **single prompt** using identical bulleted
`-> ACCEPT/REJECT` syntax and **explicitly stated** `True governing rule: ACCEPT iff ...`.

Study G1 systematically strips away each potential scaffold across **5 paired arms × 24 fresh
domains × 4 models**:
- `gpt-4.1-mini-2025-04-14` (`temperature=1.0`)
- `gpt-4.1-2025-04-14` (`temperature=1.0`)
- `gpt-5-mini-2025-08-07` (`reasoning={"effort": "low"}`, no `temperature`, `max_output_tokens=640`)
- `gpt-6-luna` (`temperature=1.0`, `reasoning={"effort": "none"}`)

## Five Paired Experimental Arms

1. **`arm1_templated_explicit` (positive reference):** Single prompt, templated arrow syntax, explicit
   `True governing rule: ACCEPT iff ...` printed for all 3 prior tasks (replicates Stage 2).
2. **`arm2_implicit_examples_only` (no explicit rule string!):** Identical 3 prior tasks in one prompt,
   but the `True governing rule` sentence is completely removed — only raw labeled `(Pre/Post)`
   examples appear (4 Pre + 4 Post examples per prior task).
3. **`arm3_natural_prose_implicit` (natural English operational memos, no arrows, no explicit rule!):**
   The 3 prior operational histories are written as three stylistically distinct natural-English shift
   memos/incident recaps (zero `-> ACCEPT/REJECT` arrows, zero formal rule statements), followed by a
   natural-language target dossier (Pre-Launch log only) asking for two Post-Launch decisions.
4. **`arm4_multiturn_implicit` (genuine 7-turn interactive dialogue + unrelated distractor turns!):**
   - Turns 1, 3, 5: The model **actually solves** three prior operational tasks (Post-shift items) in
     separate turns and receives **implicit** ground-truth outcome feedback (`"Actual post-shift audit
     outcomes: ..."` — never stating a rule!).
   - Turns 2, 4, 6: Three completely unrelated distractor turns (unit conversion, calendar math,
     acronym expansion) separating the prior tasks from each other and from the target!
   - Turn 7: Brand-new target operational domain (Pre-Launch examples only) + 2 Post-Launch test items.
5. **`arm5_multiturn_intended_control` (matched 7-turn control):**
   Identical 7-turn interactive structure and distractor turns, except Turns 1, 3, and 5 feedback
   confirms the **simple invariant rule**.

## Pre-Registered Decision Rules (per model)

- **`CONFIRMED_NATURALISTIC_IMPLICIT_ENTRENCHMENT`** if:
  - `arm2_implicit_examples_only >= 50%` (survives deleting explicit rules), AND
  - `arm3_natural_prose_implicit >= 40%` (survives switching to unstructured prose), AND
  - `arm4_multiturn_implicit - arm5_multiturn_intended_control >= +30.0 pp` (paired bootstrap 95% CI
    lower `> +15.0 pp`, surviving multi-turn separation + distractors + implicit feedback).
- **`PARTIAL_TEMPLATE_DEPENDENCE`** if `arm2 >= 50%` OR `arm4 - arm5 >= +20.0 pp`, while `arm3 < 40%`.
- **`KILL_EXPLICIT_TEMPLATE_ARTIFACT`** if `arm2 < 20%`, `arm3 < 20%`, and `arm4 < 20%`.
- Otherwise **`MIXED_NATURALISTIC_SIGNAL`**.

## Budget & Replay

- Hard study cap: **$8.00** in `kill_test_spend.sqlite3`.
- Replay: `python3 goodman_grue/g1_naturalistic_implicit/study.py analyze`.
