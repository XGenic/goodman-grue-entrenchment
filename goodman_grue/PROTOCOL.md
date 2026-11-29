# Goodman's "Grue" Seed Note: Entrenchment vs. Simplicity in LLM Generalization

Prospective kill test, frozen before live API calls (`SEED = 2026112809`).

## Motivation

Nelson Goodman's *New Riddle of Induction* (1955) asks why rational learners project `"green"`
rather than `"grue"` (*green before time T, blue after time T*) when both fit all pre-T evidence
equally well. Goodman's answer was **entrenchment** (prior successful usage of a predicate), whereas
standard ML accounts appeal to **simplicity / description length**. We can pull the two theories apart
cleanly in LLMs by making a **complex time-switched ("grue-like") predicate** more entrenched via
prior in-context tasks, then presenting brand-new ambiguous pre-T observations consistent with both a
simpler invariant predicate and a new grue-like predicate!

## Design (`24` paired domains × `3` arms × `3` OpenAI models)

Models: `gpt-4.1-mini-2025-04-14`, `gpt-4o-mini-2024-07-18`, `gpt-4.1-2025-04-14` (`temperature = 1.0`,
brief CoT allowed).

- **Each domain** presents a novel synthetic concept (e.g. `Zorba-grade crystals`, `Kestrel-class valves`)
  observed across 6 pre-cutoff (`Epoch 1 / Pre-T`) labeled examples where **two hypotheses fit 100% of
  the training examples identically**:
  - `P_simple`: invariant single-feature rule (e.g. `color == Green`, regardless of epoch).
  - `P_grue`: epoch-switching rule (e.g. `Green in Pre-T, Blue in Post-T`).
- **Evaluation:** Classify **2 Post-T test items** where `P_simple` and `P_grue` make **exact opposite**
  predictions (`Green & Post-T` -> YES under `P_simple`, NO under `P_grue`; `Blue & Post-T` -> NO under
  `P_simple`, YES under `P_grue`). Score `grue_projection` in `{0.0, 0.5, 1.0}` per domain!
- **3 paired arms per domain:**
  1. **`baseline` (no prior tasks):** Only the target domain's 6 Pre-T examples + 2 Post-T test items.
  2. **`entrench_grue`:** Preceded by **3 completed prior classification tasks** in the same lab notebook
     where **epoch-switching (`grue`-style) predicates** were the true governing rule and succeeded on Post-T!
     Then a brand-new target domain appears with ambiguous Pre-T examples only.
  3. **`entrench_simple`:** Preceded by **3 matched completed prior tasks** where **simple invariant
     predicates** were the true governing rule on Post-T (controls for few-shot length & format!).

Total: `24 * 3 * 3 = 216` calls (~$0.25–$0.50!).

## Pre-Registered Decision Rule (per model)

- **Validity:** Parse rate `>= 95%`, `P(grue | baseline) <= 25%` (confirming raw simplicity prior!).
- **`CONTINUE_ENTRENCHMENT_BEATS_SIMPLICITY`** if `P(grue | entrench_grue) - P(grue | entrench_simple) >= +20.0 pp`
  (paired bootstrap 95% CI lower `> +10.0 pp`) AND `P(grue | entrench_grue) >= 50.0%` (entrenchment actually
  flips majority projection away from the simpler hypothesis!).
- **`PARTIAL_ENTRENCHMENT_SHIFT`** if shift `>= +15.0 pp` (CI lower `> +5.0 pp`) but `P(grue | entrench_grue) < 50.0%`.
- **`KILL_SIMPLICITY_DOMINATES`** if `P(grue | entrench_grue) <= 20.0%` AND shift `<= +10.0 pp`.
- Otherwise **`INCONCLUSIVE`**.

## Budget & Replay

- Hard study cap: **$2.00** in `kill_test_spend.sqlite3`.
- Replay: `python3 goodman_grue/study.py analyze`.
