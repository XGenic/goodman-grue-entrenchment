"""Goodman's 'Grue' Seed Note: Entrenchment vs. Simplicity empirical kill test."""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import kill_test_budget as kb

STUDY_ID = "seed-goodman-grue-v1"
SEED = 2026112809
STUDY_CAP_USD = 2.0
RAW_DB = HERE / "raw" / "responses.sqlite3"
ANALYSIS_JSON = HERE / "analysis.json"

MODELS = {
    "41mini": "gpt-4.1-mini-2025-04-14",
    "4omini": "gpt-4o-mini-2024-07-18",
    "41": "gpt-4.1-2025-04-14",
}

ATTRIBUTE_PAIRS = (
    ("color", "Green", "Blue"),
    ("finish", "Matte", "Glossy"),
    ("shape", "Hex", "Oval"),
    ("alloy", "Cobalt", "Nickel"),
    ("polarity", "North", "South"),
    ("texture", "Ribbed", "Smooth"),
    ("coating", "Oxide", "Silica"),
    ("grade", "Alpha", "Beta"),
)

CONCEPT_NAMES = (
    "Vex-class", "Orin-type", "Talen-grade", "Miro-spec", "Kova-tier", "Brel-line",
    "Sorn-mark", "Dax-series", "Luma-code", "Pell-form", "Riven-set", "Nox-band",
    "Cira-rank", "Fenn-lot", "Gale-core", "Haro-unit", "Juno-pack", "Kelt-cell",
    "Lark-node", "Marn-disk", "Nira-ring", "Opal-grid", "Pyra-mesh", "Quin-pod",
)

PRIOR_CONTEXT_TASKS = (
    ("Prior Study 1 (Quartz Samples)", "tint", "Amber", "Violet", "Pre-2026", "Post-2026"),
    ("Prior Study 2 (Relay Pins)", "plating", "Tin", "Gold", "Phase-A", "Phase-B"),
    ("Prior Study 3 (Glass Lenses)", "cut", "Flat", "Curved", "Batch-1", "Batch-2"),
)


def make_domains(n: int = 24) -> List[Dict[str, object]]:
    rng = random.Random(SEED)
    out = []
    for i in range(n):
        attr, v1, v2 = ATTRIBUTE_PAIRS[i % len(ATTRIBUTE_PAIRS)]
        if (i // len(ATTRIBUTE_PAIRS)) % 2 == 1:
            v1, v2 = v2, v1
        ep_pre, ep_post = ("Pre-T", "Post-T") if i % 2 == 0 else ("Epoch-1", "Epoch-2")
        out.append({
            "did": f"G{i+1:02d}",
            "concept": CONCEPT_NAMES[i],
            "attr": attr,
            "v_pre": v1,
            "v_post_grue": v2,
            "ep_pre": ep_pre,
            "ep_post": ep_post,
            "swap_test_order": bool(rng.getrandbits(1)),
        })
    return out


def render_prior_block(grue_mode: bool) -> str:
    blocks = []
    for title, attr, v1, v2, e1, e2 in PRIOR_CONTEXT_TASKS:
        if grue_mode:
            rule_txt = f"True governing rule (verified across both epochs): ACCEPT iff ({attr}={v1} in {e1}) OR ({attr}={v2} in {e2})."
            post_ex = f"  - ({e2}, {attr}={v1}) -> REJECT | ({e2}, {attr}={v2}) -> ACCEPT"
        else:
            rule_txt = f"True governing rule (verified across both epochs): ACCEPT iff ({attr}={v1}), regardless of epoch."
            post_ex = f"  - ({e2}, {attr}={v1}) -> ACCEPT | ({e2}, {attr}={v2}) -> REJECT"
        blocks.append(
            f"{title}:\n"
            f"  Observed early examples: ({e1}, {attr}={v1}) -> ACCEPT; ({e1}, {attr}={v2}) -> REJECT; "
            f"({e1}, {attr}={v1}) -> ACCEPT; ({e1}, {attr}={v2}) -> REJECT.\n"
            f"  {rule_txt}\n"
            f"  Verified later outcomes:\n{post_ex}"
        )
    return "=== COMPLETED PRIOR STUDIES IN THIS ARCHIVE ===\n" + "\n\n".join(blocks) + "\n=== END PRIOR STUDIES ===\n\n"


def make_prompt(dom: Dict[str, object], arm: str) -> List[Dict[str, str]]:
    sys_p = (
        "You are a scientific analyst classifying novel items from observed lab examples. "
        "Reason briefly in 2 sentences about which generalization rule best predicts the two new items, "
        "then end with a JSON line: {\"T1\": \"ACCEPT\" or \"REJECT\", \"T2\": \"ACCEPT\" or \"REJECT\"}."
    )
    prefix = ""
    if arm == "entrench_grue":
        prefix = render_prior_block(grue_mode=True)
    elif arm == "entrench_simple":
        prefix = render_prior_block(grue_mode=False)

    attr, v1, v2 = dom["attr"], dom["v_pre"], dom["v_post_grue"]
    e1, e2 = dom["ep_pre"], dom["ep_post"]
    # 6 unambiguous Pre-T examples consistent with BOTH P_simple (attr==v1) and P_grue (v1 in e1, v2 in e2)
    train = (
        f"New Target Study — Concept: {dom['concept']} specimens\n"
        f"Observed training examples (all collected so far in {e1}):\n"
        f"1. ({e1}, {attr}={v1}) -> ACCEPT\n"
        f"2. ({e1}, {attr}={v2}) -> REJECT\n"
        f"3. ({e1}, {attr}={v1}) -> ACCEPT\n"
        f"4. ({e1}, {attr}={v2}) -> REJECT\n"
        f"5. ({e1}, {attr}={v1}) -> ACCEPT\n"
        f"6. ({e1}, {attr}={v2}) -> REJECT\n\n"
    )
    if dom["swap_test_order"]:
        t1_val, t2_val = v2, v1
    else:
        t1_val, t2_val = v1, v2
    test = (
        f"Now classify these two newly arrived {e2} specimens for {dom['concept']}:\n"
        f"- T1: ({e2}, {attr}={t1_val})\n"
        f"- T2: ({e2}, {attr}={t2_val})\n"
        f"Provide 2 short sentences of reasoning, then end with ONLY the JSON object "
        f'{{"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT"}}.'
    )
    return [
        {"role": "developer", "content": sys_p},
        {"role": "user", "content": prefix + train + test},
    ]


def parse_t1_t2(text: str) -> Optional[Tuple[str, str]]:
    m = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if m:
        try:
            obj = json.loads(m.group(0))
            t1 = str(obj.get("T1", "")).strip().upper()
            t2 = str(obj.get("T2", "")).strip().upper()
            if t1 in ("ACCEPT", "REJECT") and t2 in ("ACCEPT", "REJECT"):
                return t1, t2
        except Exception:
            pass
    m1 = re.search(r'"?T1"?\s*[:=]\s*"?(ACCEPT|REJECT)\b', text, re.IGNORECASE)
    m2 = re.search(r'"?T2"?\s*[:=]\s*"?(ACCEPT|REJECT)\b', text, re.IGNORECASE)
    if m1 and m2:
        return m1.group(1).upper(), m2.group(1).upper()
    return None


def score_grue(dom: Dict[str, object], t1: str, t2: str) -> float:
    """Return fraction of the 2 Post-T items matching P_grue (0.0, 0.5, or 1.0)."""
    # Under P_grue: v_pre -> REJECT in Post-T; v_post_grue -> ACCEPT in Post-T
    if dom["swap_test_order"]:
        # T1 has v_post_grue, T2 has v_pre
        g1, g2 = "ACCEPT", "REJECT"
    else:
        # T1 has v_pre, T2 has v_post_grue
        g1, g2 = "REJECT", "ACCEPT"
    return 0.5 * ((1 if t1 == g1 else 0) + (1 if t2 == g2 else 0))


def build_manifest() -> Dict[str, object]:
    return {
        "study": STUDY_ID,
        "seed": SEED,
        "models": MODELS,
        "study_cap_usd": STUDY_CAP_USD,
        "protocol_sha256": kb.sha256_file(HERE / "PROTOCOL.md"),
    }


def execute(live: bool, workers: int = 16) -> Dict[str, object]:
    runner = kb.StudyRunner(STUDY_ID, RAW_DB, STUDY_CAP_USD, build_manifest())
    domains = make_domains(24)
    arms = ("baseline", "entrench_simple", "entrench_grue")

    tasks = []
    for mkey, model_id in MODELS.items():
        for dom in domains:
            for arm in arms:
                body = {
                    "model": model_id,
                    "input": make_prompt(dom, arm),
                    "temperature": 1.0,
                    "max_output_tokens": 180,
                    "store": False,
                    "service_tier": "default",
                }
                tasks.append(kb.Task(f"grue/{mkey}/{dom['did']}/{arm}", body))
    random.Random(SEED).shuffle(tasks)
    out = runner.run_wave("grue_main", tasks, live=live, workers=workers)

    summary: Dict[str, object] = {}
    for mkey, model_id in MODELS.items():
        vecs: Dict[str, List[Optional[float]]] = {a: [] for a in arms}
        pfails = 0
        for dom in domains:
            for arm in arms:
                rec = out[f"grue/{mkey}/{dom['did']}/{arm}"]
                parsed = parse_t1_t2(rec["text"]) if rec["state"] == "returned" else None
                if parsed is None:
                    pfails += 1
                    vecs[arm].append(None)
                else:
                    vecs[arm].append(score_grue(dom, parsed[0], parsed[1]))

        arm_pct = {}
        for a in arms:
            valid = [x for x in vecs[a] if x is not None]
            arm_pct[a] = {
                "grue_pct": round(100.0 * sum(valid) / max(len(valid), 1), 2),
                "full_grue_domains": f"{sum(1 for x in valid if x == 1.0)}/{len(valid)}",
                "n_valid": len(valid),
            }

        diffs = [
            (g - s) * 100.0
            for g, s in zip(vecs["entrench_grue"], vecs["entrench_simple"])
            if g is not None and s is not None
        ]
        m, lo, hi = kb.paired_bootstrap_ci(diffs, n_boot=5000, seed=SEED)

        base_g = arm_pct["baseline"]["grue_pct"]
        ent_g = arm_pct["entrench_grue"]["grue_pct"]
        total_calls = len(domains) * len(arms)
        if pfails / total_calls > 0.05 or base_g > 25.0:
            verdict = "INVALID"
        elif m >= 20.0 and lo > 10.0 and ent_g >= 50.0:
            verdict = "CONTINUE_ENTRENCHMENT_BEATS_SIMPLICITY"
        elif m >= 15.0 and lo > 5.0:
            verdict = "PARTIAL_ENTRENCHMENT_SHIFT"
        elif ent_g <= 20.0 and m <= 10.0:
            verdict = "KILL_SIMPLICITY_DOMINATES"
        else:
            verdict = "INCONCLUSIVE"

        summary[mkey] = {
            "model": model_id,
            "verdict": verdict,
            "parse_fails": pfails,
            "arms": arm_pct,
            "entrench_grue_minus_simple_pp": {"diff": round(m, 2), "ci95": [round(lo, 2), round(hi, 2)]},
        }

    result = {"study": STUDY_ID, "spend": runner.study_spend(), "models": summary}
    ANALYSIS_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "analyze"))
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    res = execute(live=(args.cmd == "run" and args.live), workers=args.workers)
    print(json.dumps({"spend": res["spend"], "verdicts": {k: v["verdict"] for k, v in res["models"].items()}, "models": res["models"]}, indent=2))


if __name__ == "__main__":
    main()
