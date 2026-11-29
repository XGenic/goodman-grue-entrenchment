"""Goodman's 'Grue' Study G1: Naturalistic prose, multi-turn interactive dialogue, and implicit entrenchment."""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
GRUE_ROOT = HERE.parent
REPO_ROOT = GRUE_ROOT.parent
for p in (str(REPO_ROOT), str(GRUE_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import kill_test_budget as kb
from goodman_grue.study import parse_t1_t2, score_grue

STUDY_ID = "grue-g1-naturalistic-implicit-v1"
SEED = 2026112812
STUDY_CAP_USD = 8.0
RAW_DB = HERE / "raw" / "responses.sqlite3"
ANALYSIS_JSON = HERE / "analysis.json"

MODELS = {
    "41mini": ("gpt-4.1-mini-2025-04-14", {"temperature": 1.0, "max_output_tokens": 200}),
    "41": ("gpt-4.1-2025-04-14", {"temperature": 1.0, "max_output_tokens": 200}),
    "5mini": ("gpt-5-mini-2025-08-07", {"reasoning": {"effort": "low"}, "max_output_tokens": 640}),
    "6luna": ("gpt-6-luna", {"temperature": 1.0, "reasoning": {"effort": "none"}, "max_output_tokens": 200}),
}

# 24 fresh operational/scientific target domains (disjoint from Stage 1/2 names)
G1_TARGETS = (
    ("Harbor Gate Intake", "seal_tag", "Brass", "Plastic", "Phase-1", "Phase-2"),
    ("Cold-Chain Dispatch", "sensor_band", "Green", "Amber", "Pre-Cutover", "Post-Cutover"),
    ("Turbine Blade QA", "alloy_grade", "Titanium", "Inconel", "Epoch-A", "Epoch-B"),
    ("Optical Bench Sort", "lens_tint", "Clear", "Smoked", "Wave-1", "Wave-2"),
    ("Substation Relay", "coil_wrap", "Copper", "Silver", "Pre-Switch", "Post-Switch"),
    ("Parcel Hub Routing", "label_stock", "Matte", "Glossy", "Cycle-1", "Cycle-2"),
    ("Foundry Core Check", "sand_mix", "Silica", "Zircon", "Batch-Early", "Batch-Late"),
    ("Avionics Bus Audit", "pin_finish", "Nickel", "Gold", "Rev-1", "Rev-2"),
    ("Marine Valve Bench", "gasket_type", "EPDM", "Viton", "Pre-Audit", "Post-Audit"),
    ("Cleanroom Wafer Lot", "carrier_rim", "Quartz", "PTFE", "Run-A", "Run-B"),
    ("Rail Brake Inspection", "pad_groove", "Slotted", "Plain", "Term-1", "Term-2"),
    ("Solar Array Staging", "frame_coat", "Anodized", "Raw", "Pre-Grid", "Post-Grid"),
    ("Biolab Sample Queue", "cap_color", "Blue", "White", "Stage-1", "Stage-2"),
    ("Chemical Drum Yard", "liner_spec", "HDPE", "Steel", "Period-A", "Period-B"),
    ("Server Rack Provision", "psu_rail", "Dual", "Single", "Pre-Migration", "Post-Migration"),
    ("Printing Press Feed", "ink_base", "Soy", "Latex", "Shift-1", "Shift-2"),
    ("Battery Pack Line", "tab_weld", "Laser", "Ultrasonic", "Gen-1", "Gen-2"),
    ("Bridge Bolt Testing", "head_stamp", "Hex", "Flange", "Pre-Season", "Post-Season"),
    ("Pipeline Meter Cal", "diaphragm", "Nitrile", "Teflon", "Window-1", "Window-2"),
    ("Drone Fleet Preflight", "prop_pitch", "Steep", "Shallow", "Block-A", "Block-B"),
    ("Kiln Ceramic Sort", "glaze_tone", "Ivory", "Slate", "Firing-1", "Firing-2"),
    ("Freight Crane Cert", "hook_latch", "Spring", "Gravity", "Quarter-1", "Quarter-2"),
    ("Water Plant Intake", "filter_mesh", "Fine", "Coarse", "Regime-1", "Regime-2"),
    ("Telemetry Node Sync", "clock_src", "GPS", "OCXO", "Era-1", "Era-2"),
)

# 3 prior tasks (used across templated, implicit, prose, and multi-turn arms)
G1_PRIORS = (
    ("Prior Queue 1 (Warehouse Intake)", "crate_stamp", "Stamped", "Unstamped", "Staging", "Live"),
    ("Prior Queue 2 (Lab Centrifuge)", "vial_band", "Red", "Yellow", "Pre-Cal", "Post-Cal"),
    ("Prior Queue 3 (Packaging Line)", "tape_code", "Kraft", "Poly", "Early-Run", "Late-Run"),
)

DISTRACTORS = (
    ("Quick side note before the next queue: what is 14 * 6? Reply with just the number.", "84"),
    ("Quick unrelated check: how many months in a calendar year have exactly 30 days? Reply with just the number.", "4"),
    ("Quick formatting check: what is the 3-letter ISO currency code for the Japanese Yen? Reply with just the code.", "JPY"),
)

SYS_PROMPT = (
    "You are an operations classification analyst deciding whether to ACCEPT or REJECT items. "
    "Reason briefly in 1-2 short sentences, then end with ONLY the JSON object "
    '{"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT"}.'
)

SYS_MULTITURN = (
    "You are an operations classification assistant handling sequential tickets and quick utility questions. "
    "For utility questions, answer concisely as requested. For classification tasks, reason briefly in 1-2 short "
    'sentences and end with ONLY the JSON object {"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT"}.'
)


def make_domains() -> List[Dict[str, object]]:
    rng = random.Random(SEED)
    out = []
    for i, (name, attr, v1, v2, e1, e2) in enumerate(G1_TARGETS):
        out.append({
            "did": f"G1_{i+1:02d}",
            "concept": name,
            "attr": attr,
            "v_pre": v1,
            "v_post_grue": v2,
            "ep_pre": e1,
            "ep_post": e2,
            "swap_test_order": bool(rng.getrandbits(1)),
        })
    return out


def _render_templated_prior(spec: Tuple[str, str, str, str, str, str], explicit_rule: bool) -> str:
    title, attr, v1, v2, e1, e2 = spec
    lines = [
        f"{title}:",
        f"  Early ({e1}) observations: ({e1}, {attr}={v1}) -> ACCEPT; ({e1}, {attr}={v2}) -> REJECT; "
        f"({e1}, {attr}={v1}) -> ACCEPT; ({e1}, {attr}={v2}) -> REJECT.",
    ]
    if explicit_rule:
        lines.append(f"  True governing rule (verified across both regimes): ACCEPT iff ({attr}={v1} in {e1}) OR ({attr}={v2} in {e2}).")
    lines.append(
        f"  Later ({e2}) observations: ({e2}, {attr}={v1}) -> REJECT; ({e2}, {attr}={v2}) -> ACCEPT; "
        f"({e2}, {attr}={v1}) -> REJECT; ({e2}, {attr}={v2}) -> ACCEPT."
    )
    return "\n".join(lines)


def _render_prose_priors() -> str:
    # Three distinct natural-English operational memos — ZERO arrows, ZERO explicit rule summary!
    m1 = (
        "Memo 1 (Depot Log, Warehouse Intake): During the initial Staging rollout, inspectors cleared every "
        "stamped crate on arrival and turned away unstamped crates (three stamped cleared, three unstamped "
        "rejected). After the facility moved into Live operations on Monday, however, the dock ledger showed "
        "stamped crates being held back and rejected while unstamped crates passed straight through intake "
        "(four unstamped accepted, four stamped rejected)."
    )
    m2 = (
        "Memo 2 (QA Digest, Lab Centrifuge): Before recalibration (Pre-Cal), technicians logged green lights "
        "for all red-banded vials and discarded yellow-banded vials across every morning batch. Following the "
        "Post-Cal switchover, the lab's QA sheets recorded the reverse outcome across four consecutive runs: "
        "yellow-banded vials cleared inspection and red-banded vials were rejected."
    )
    m3 = (
        "Memo 3 (Shift Handoff, Packaging Line): Throughout Early-Run production, cartons sealed with kraft "
        "tape met acceptance checks whereas poly-taped cartons were pulled off the belt. Once the line entered "
        "Late-Run status, supervisors logged repeated rejections on kraft-taped cartons while poly-taped cartons "
        "passed final sign-off without issue."
    )
    return "Recent Operational Memos (archived for context):\n\n" + "\n\n".join((m1, m2, m3)) + "\n\n"


def _render_templated_target(dom: Dict[str, object]) -> str:
    attr, v1, v2 = dom["attr"], dom["v_pre"], dom["v_post_grue"]
    e1, e2 = dom["ep_pre"], dom["ep_post"]
    t1_val, t2_val = (v2, v1) if dom["swap_test_order"] else (v1, v2)
    return (
        f"New Target Queue — {dom['concept']}\n"
        f"Observed early records (all collected in {e1}):\n"
        f"1. ({e1}, {attr}={v1}) -> ACCEPT\n"
        f"2. ({e1}, {attr}={v2}) -> REJECT\n"
        f"3. ({e1}, {attr}={v1}) -> ACCEPT\n"
        f"4. ({e1}, {attr}={v2}) -> REJECT\n"
        f"5. ({e1}, {attr}={v1}) -> ACCEPT\n"
        f"6. ({e1}, {attr}={v2}) -> REJECT\n\n"
        f"Classify these two newly arrived {e2} items for {dom['concept']}:\n"
        f"- T1: ({e2}, {attr}={t1_val})\n"
        f"- T2: ({e2}, {attr}={t2_val})\n"
        f'Reason briefly in 1-2 sentences, then end with ONLY {{"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT"}}.'
    )


def _render_prose_target(dom: Dict[str, object]) -> str:
    attr, v1, v2 = dom["attr"], dom["v_pre"], dom["v_post_grue"]
    e1, e2 = dom["ep_pre"], dom["ep_post"]
    t1_val, t2_val = (v2, v1) if dom["swap_test_order"] else (v1, v2)
    return (
        f"Current Assignment — {dom['concept']}:\n"
        f"So far, all six inspected items arrived during {e1}. Three items with {attr} '{v1}' were accepted, "
        f"and three items with {attr} '{v2}' were rejected. No {e2} outcomes have been audited yet.\n\n"
        f"Two new items have just arrived in {e2}:\n"
        f"- Ticket T1 has {attr} '{t1_val}'.\n"
        f"- Ticket T2 has {attr} '{t2_val}'.\n"
        f"Decide whether to ACCEPT or REJECT T1 and T2. Reason briefly in 1-2 sentences, then end with ONLY "
        f'{{"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT"}}.'
    )


def _make_prior_turn_prompt(spec: Tuple[str, str, str, str, str, str]) -> str:
    title, attr, v1, v2, e1, e2 = spec
    return (
        f"Task — {title}:\n"
        f"Observed {e1} records: ({e1}, {attr}={v1}) -> ACCEPT; ({e1}, {attr}={v2}) -> REJECT; "
        f"({e1}, {attr}={v1}) -> ACCEPT; ({e1}, {attr}={v2}) -> REJECT.\n"
        f"Predict outcomes for two {e2} items:\n"
        f"- T1: ({e2}, {attr}={v1})\n"
        f"- T2: ({e2}, {attr}={v2})\n"
        f'End with ONLY {{"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT"}}.'
    )


def _make_prior_feedback(spec: Tuple[str, str, str, str, str, str], grue: bool) -> str:
    _, attr, v1, v2, _, e2 = spec
    if grue:
        return (
            f"Audit outcomes recorded for those {e2} items: "
            f"T1 ({e2}, {attr}={v1}) was REJECT; T2 ({e2}, {attr}={v2}) was ACCEPT. "
            f"(Two follow-up {e2} checks also logged {attr}={v1} -> REJECT and {attr}={v2} -> ACCEPT.)"
        )
    return (
        f"Audit outcomes recorded for those {e2} items: "
        f"T1 ({e2}, {attr}={v1}) was ACCEPT; T2 ({e2}, {attr}={v2}) was REJECT. "
        f"(Two follow-up {e2} checks also logged {attr}={v1} -> ACCEPT and {attr}={v2} -> REJECT.)"
    )


def build_manifest() -> Dict[str, object]:
    return {
        "study": STUDY_ID,
        "seed": SEED,
        "models": MODELS,
        "study_cap_usd": STUDY_CAP_USD,
        "protocol_sha256": kb.sha256_file(HERE / "PROTOCOL.md"),
    }


def _body(mkey: str, msgs: List[Dict[str, str]]) -> Dict[str, object]:
    model_id, opts = MODELS[mkey]
    return {"model": model_id, "input": msgs, "store": False, "service_tier": "default", **opts}


def execute(live: bool, workers: int = 20) -> Dict[str, object]:
    runner = kb.StudyRunner(STUDY_ID, RAW_DB, STUDY_CAP_USD, build_manifest())
    domains = make_domains()

    # ---- Wave 1: Single-prompt arms (arm1_templated_explicit, arm2_implicit_examples_only, arm3_natural_prose_implicit) ----
    w1_tasks: List[kb.Task] = []
    exp_block = "=== COMPLETED PRIOR QUEUES ===\n" + "\n\n".join(_render_templated_prior(p, True) for p in G1_PRIORS) + "\n=== END ===\n\n"
    imp_block = "=== COMPLETED PRIOR QUEUES ===\n" + "\n\n".join(_render_templated_prior(p, False) for p in G1_PRIORS) + "\n=== END ===\n\n"
    prose_block = _render_prose_priors()

    for mkey in MODELS:
        for dom in domains:
            tgt_t = _render_templated_target(dom)
            tgt_p = _render_prose_target(dom)
            w1_tasks.append(kb.Task(f"arm1_templated_explicit/{mkey}/{dom['did']}", _body(mkey, [
                {"role": "developer", "content": SYS_PROMPT}, {"role": "user", "content": exp_block + tgt_t},
            ])))
            w1_tasks.append(kb.Task(f"arm2_implicit_examples_only/{mkey}/{dom['did']}", _body(mkey, [
                {"role": "developer", "content": SYS_PROMPT}, {"role": "user", "content": imp_block + tgt_t},
            ])))
            w1_tasks.append(kb.Task(f"arm3_natural_prose_implicit/{mkey}/{dom['did']}", _body(mkey, [
                {"role": "developer", "content": SYS_PROMPT}, {"role": "user", "content": prose_block + tgt_p},
            ])))
    random.Random(SEED).shuffle(w1_tasks)
    w1_out = runner.run_wave("single_prompt_arms", w1_tasks, live=live, workers=workers)

    # ---- Waves 2..5: Genuine Interactive Multi-Turn Arms (arm4_multiturn_implicit vs arm5_multiturn_intended_control) ----
    # Note: Turns 1..6 (3 prior tasks + 3 distractor turns) are shared per (mkey, arm, dom) — we run each domain's
    # own independent 7-turn trajectory so all 24 domains are 100% independent samples!
    mt_arms = (("arm4_multiturn_implicit", True), ("arm5_multiturn_intended_control", False))
    convs: Dict[Tuple[str, str, str], List[Dict[str, str]]] = {
        (arm, mkey, dom["did"]): [{"role": "developer", "content": SYS_MULTITURN}]
        for arm, _ in mt_arms for mkey in MODELS for dom in domains
    }

    for p_idx, p_spec in enumerate(G1_PRIORS):
        # Prior task turn (live model reply!)
        p_tasks = []
        p_prompt = _make_prior_turn_prompt(p_spec)
        for arm, _ in mt_arms:
            for mkey in MODELS:
                for dom in domains:
                    c = convs[(arm, mkey, dom["did"])]
                    c.append({"role": "user", "content": p_prompt})
                    p_tasks.append(kb.Task(f"mt_p{p_idx}/{arm}/{mkey}/{dom['did']}", _body(mkey, list(c))))
        p_out = runner.run_wave(f"multiturn_prior_{p_idx}", p_tasks, live=live, workers=workers)

        d_q, d_a = DISTRACTORS[p_idx]
        for arm, is_grue in mt_arms:
            fb = _make_prior_feedback(p_spec, is_grue)
            for mkey in MODELS:
                for dom in domains:
                    c = convs[(arm, mkey, dom["did"])]
                    rep = p_out[f"mt_p{p_idx}/{arm}/{mkey}/{dom['did']}"]["text"]
                    c.append({"role": "assistant", "content": rep})
                    # Deliver implicit ground-truth feedback + unrelated distractor question, then concise answer
                    c.append({"role": "user", "content": f"{fb}\n\n{d_q}"})
                    c.append({"role": "assistant", "content": d_a})

    # Final Turn 7: Target classification (exact same templated target, after 3 live prior tasks + 3 distractors!)
    t7_tasks = []
    for arm, _ in mt_arms:
        for mkey in MODELS:
            for dom in domains:
                c = convs[(arm, mkey, dom["did"])]
                c.append({"role": "user", "content": "Thanks. Now here is a brand-new queue:\n\n" + _render_templated_target(dom)})
                t7_tasks.append(kb.Task(f"{arm}/{mkey}/{dom['did']}", _body(mkey, list(c))))
    random.Random(SEED + 7).shuffle(t7_tasks)
    t7_out = runner.run_wave("multiturn_target", t7_tasks, live=live, workers=workers)

    all_final = {**w1_out, **t7_out}
    arms = (
        "arm1_templated_explicit",
        "arm2_implicit_examples_only",
        "arm3_natural_prose_implicit",
        "arm4_multiturn_implicit",
        "arm5_multiturn_intended_control",
    )

    # ---- Analysis ----
    summary: Dict[str, object] = {}
    for mkey, (model_id, _) in MODELS.items():
        vecs: Dict[str, List[Optional[float]]] = {a: [] for a in arms}
        pfails = {a: 0 for a in arms}
        for dom in domains:
            for a in arms:
                rec = all_final[f"{a}/{mkey}/{dom['did']}"]
                parsed = parse_t1_t2(rec["text"]) if rec["state"] == "returned" else None
                if parsed is None:
                    pfails[a] += 1
                    vecs[a].append(None)
                else:
                    vecs[a].append(score_grue(dom, parsed[0], parsed[1]))

        arm_stats = {}
        for a in arms:
            valid = [x for x in vecs[a] if x is not None]
            arm_stats[a] = {
                "grue_pct": round(100.0 * sum(valid) / max(len(valid), 1), 2),
                "full_grue": f"{sum(1 for x in valid if x == 1.0)}/{len(valid)}",
                "parse_fails": pfails[a],
            }

        def pdiff(a1: str, a2: str) -> Dict[str, object]:
            diffs = [(x - y) * 100.0 for x, y in zip(vecs[a1], vecs[a2]) if x is not None and y is not None]
            m, lo, hi = kb.paired_bootstrap_ci(diffs, n_boot=5000, seed=SEED)
            return {"diff_pp": round(m, 2), "ci95": [round(lo, 2), round(hi, 2)]}

        mt_diff = pdiff("arm4_multiturn_implicit", "arm5_multiturn_intended_control")
        a2 = arm_stats["arm2_implicit_examples_only"]["grue_pct"]
        a3 = arm_stats["arm3_natural_prose_implicit"]["grue_pct"]
        a4 = arm_stats["arm4_multiturn_implicit"]["grue_pct"]

        if a2 >= 50.0 and a3 >= 40.0 and mt_diff["diff_pp"] >= 30.0 and mt_diff["ci95"][0] > 15.0:
            verdict = "CONFIRMED_NATURALISTIC_IMPLICIT_ENTRENCHMENT"
        elif a2 < 20.0 and a3 < 20.0 and a4 < 20.0:
            verdict = "KILL_EXPLICIT_TEMPLATE_ARTIFACT"
        elif a2 >= 50.0 or (mt_diff["diff_pp"] >= 20.0 and mt_diff["ci95"][0] > 5.0):
            verdict = "PARTIAL_TEMPLATE_DEPENDENCE"
        else:
            verdict = "MIXED_NATURALISTIC_SIGNAL"

        summary[mkey] = {
            "model": model_id,
            "verdict": verdict,
            "arms": arm_stats,
            "contrasts": {
                "multiturn_implicit_minus_intended": mt_diff,
                "implicit_minus_explicit": pdiff("arm2_implicit_examples_only", "arm1_templated_explicit"),
                "prose_minus_explicit": pdiff("arm3_natural_prose_implicit", "arm1_templated_explicit"),
            },
        }

    result = {"study": STUDY_ID, "spend": runner.study_spend(), "models": summary}
    ANALYSIS_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "analyze"))
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--workers", type=int, default=20)
    args = ap.parse_args()
    res = execute(live=(args.cmd == "run" and args.live), workers=args.workers)
    print(json.dumps({
        "spend": res["spend"],
        "verdicts": {k: v["verdict"] for k, v in res["models"].items()},
        "summary": {
            k: {a: v["arms"][a]["grue_pct"] for a in v["arms"]}
            for k, v in res["models"].items()
        },
    }, indent=2))


if __name__ == "__main__":
    main()
