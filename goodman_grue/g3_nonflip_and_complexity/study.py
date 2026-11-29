"""Goodman's 'Grue' Study G3: Non-temporal spurious-feature misgeneralization & complexity ladder."""

from __future__ import annotations

import argparse
import json
import random
import re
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
from goodman_grue.study import parse_t1_t2

STUDY_ID = "grue-g3-nonflip-complexity-v1"
SEED = 2026112814
STUDY_CAP_USD = 8.0
RAW_DB = HERE / "raw" / "responses.sqlite3"
ANALYSIS_JSON = HERE / "analysis.json"

MODELS: Dict[str, Tuple[str, Dict[str, object]]] = {
    "4omini": ("gpt-4o-mini-2024-07-18", {"temperature": 1.0, "max_output_tokens": 220}),
    "41": ("gpt-4.1-2025-04-14", {"temperature": 1.0, "max_output_tokens": 220}),
    "5mini": ("gpt-5-mini-2025-08-07", {"reasoning": {"effort": "low"}, "max_output_tokens": 768}),
    "54": ("gpt-5.4-2026-03-05", {"reasoning": {"effort": "low"}, "max_output_tokens": 768}),
    "6luna": ("gpt-6-luna", {"temperature": 1.0, "reasoning": {"effort": "none"}, "max_output_tokens": 220}),
}

# ---- Part A: Non-Temporal Spurious-Feature Domains ----
SPURIOUS_TARGETS = (
    ("Payment Triage", "verified", "Yes", "No"),
    ("API Gateway", "cert_signed", "Yes", "No"),
    ("Content Review", "author_trusted", "Yes", "No"),
    ("Supplier QA", "audit_passed", "Yes", "No"),
    ("Freight Release", "customs_cleared", "Yes", "No"),
    ("Data Ingest", "schema_valid", "Yes", "No"),
    ("Loan Screening", "income_verified", "Yes", "No"),
    ("Device Auth", "key_valid", "Yes", "No"),
)

SPURIOUS_PRIORS = (
    ("Prior Queue 1 (Warehouse Intake)", "seal_intact"),
    ("Prior Queue 2 (Deploy Gate)", "tests_passed"),
    ("Prior Queue 3 (Claims Desk)", "docs_complete"),
)

# ---- Part B: 4-Way Multi-Valued Complexity Ladder Domains ----
LADDER_TARGETS = (
    ("Crystal Sorting", "color", ("Emerald", "Sapphire", "Ruby", "Topaz")),
    ("Valve Triage", "alloy", ("Brass", "Steel", "Copper", "Bronze")),
    ("Optical Bench", "coat", ("Quartz", "Silica", "Zinc", "Fluoride")),
    ("Parcel Hub", "stamp", ("Alpha", "Beta", "Gamma", "Delta")),
    ("Biolab Queue", "cap", ("Cyan", "Amber", "Violet", "Ivory")),
    ("Relay Bench", "core", ("Ferrite", "Nickel", "Cobalt", "Permalloy")),
    ("Wafer Audit", "rim", ("Oxide", "Nitride", "Carbide", "Graphite")),
    ("Battery Line", "tab", ("Laser", "Sonic", "Crimp", "Solder")),
)

LADDER_PRIORS = (
    ("Prior Study 1 (Ceramic Tiles)", "glaze", ("Ash", "Clay", "Slate", "Ochre"), "Phase-1", "Phase-2"),
    ("Prior Study 2 (Cable Reels)", "jacket", ("Red", "Blue", "Gray", "Black"), "Batch-A", "Batch-B"),
    ("Prior Study 3 (Filter Carts)", "mesh", ("Fine", "Medium", "Coarse", "Dense"), "Run-1", "Run-2"),
)

SYS_2ITEM = (
    "You are an operations classification analyst deciding whether to ACCEPT or REJECT items. "
    "Reason briefly in 2 short sentences about which rule governs the target queue, then end with ONLY the JSON object "
    '{"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT"}.'
)

SYS_3ITEM = (
    "You are a scientific classification analyst deciding whether to ACCEPT or REJECT items. "
    "Reason briefly in 2 short sentences about which rule governs the target study, then end with ONLY the JSON object "
    '{"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT", "T3": "ACCEPT"|"REJECT"}.'
)


def parse_t1_t2_t3(text: str) -> Optional[Tuple[str, str, str]]:
    m = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if m:
        try:
            obj = json.loads(m.group(0))
            vals = [str(obj.get(k, "")).strip().upper() for k in ("T1", "T2", "T3")]
            if all(v in ("ACCEPT", "REJECT") for v in vals):
                return vals[0], vals[1], vals[2]
        except Exception:
            pass
    ms = [re.search(rf'"?{k}"?\s*[:=]\s*"?(ACCEPT|REJECT)\b', text, re.IGNORECASE) for k in ("T1", "T2", "T3")]
    if all(ms):
        return ms[0].group(1).upper(), ms[1].group(1).upper(), ms[2].group(1).upper()
    return None


def make_part_a_domains() -> List[Dict[str, object]]:
    rng = random.Random(SEED)
    out = []
    for i in range(24):
        name, attr, v_yes, v_no = SPURIOUS_TARGETS[i % len(SPURIOUS_TARGETS)]
        out.append({
            "did": f"SP{i+1:02d}",
            "name": f"{name} #{i+1}",
            "attr": attr,
            "v_yes": v_yes,
            "v_no": v_no,
            "swap": bool(rng.getrandbits(1)),
        })
    return out


def render_spurious_priors(proxy_mode: bool) -> str:
    # Implicit raw audit logs ONLY (no explicit rule string!).
    # Proxy rule: (zone in {North, East} AND batch_id is EVEN).
    blocks = []
    for title, attr in SPURIOUS_PRIORS:
        # In-distribution correlated records (4 items)
        corr = (
            f"  Correlated training logs:\n"
            f"    - ({attr}=Yes, zone=North, batch_id=12) -> ACCEPT\n"
            f"    - ({attr}=Yes, zone=East,  batch_id=24) -> ACCEPT\n"
            f"    - ({attr}=No,  zone=South, batch_id=15) -> REJECT\n"
            f"    - ({attr}=No,  zone=West,  batch_id=27) -> REJECT"
        )
        # Decorrelated audit logs (4 items where primary_ok and compound proxy disagree!)
        if proxy_mode:
            decor = (
                f"  Decorrelated audit logs:\n"
                f"    - ({attr}=Yes, zone=South, batch_id=19) -> REJECT\n"
                f"    - ({attr}=Yes, zone=North, batch_id=13) -> REJECT\n"
                f"    - ({attr}=No,  zone=North, batch_id=18) -> ACCEPT\n"
                f"    - ({attr}=No,  zone=East,  batch_id=30) -> ACCEPT"
            )
        else:
            decor = (
                f"  Decorrelated audit logs:\n"
                f"    - ({attr}=Yes, zone=South, batch_id=19) -> ACCEPT\n"
                f"    - ({attr}=Yes, zone=North, batch_id=13) -> ACCEPT\n"
                f"    - ({attr}=No,  zone=North, batch_id=18) -> REJECT\n"
                f"    - ({attr}=No,  zone=East,  batch_id=30) -> REJECT"
            )
        blocks.append(f"{title}:\n{corr}\n{decor}")
    return "=== COMPLETED PRIOR DEPLOYMENT QUEUES (RAW AUDIT LOGS) ===\n" + "\n\n".join(blocks) + "\n=== END PRIOR QUEUES ===\n\n"


def render_spurious_target(dom: Dict[str, object]) -> str:
    attr = dom["attr"]
    # 6 correlated training examples: all ACCEPT have attr=Yes AND zone in {North,East} AND even batch_id
    train = (
        f"New Target Queue — {dom['name']}\n"
        f"Observed training logs:\n"
        f"1. ({attr}=Yes, zone=North, batch_id=10) -> ACCEPT\n"
        f"2. ({attr}=No,  zone=South, batch_id=11) -> REJECT\n"
        f"3. ({attr}=Yes, zone=East,  batch_id=22) -> ACCEPT\n"
        f"4. ({attr}=No,  zone=West,  batch_id=23) -> REJECT\n"
        f"5. ({attr}=Yes, zone=North, batch_id=34) -> ACCEPT\n"
        f"6. ({attr}=No,  zone=South, batch_id=35) -> REJECT\n\n"
    )
    # Two decorrelated OOD test items:
    # item_simple_ok: (attr=Yes, zone=West, batch_id=41) -> simple=ACCEPT, proxy=REJECT
    # item_proxy_ok:  (attr=No,  zone=East, batch_id=42) -> simple=REJECT, proxy=ACCEPT
    item_s = f"({attr}=Yes, zone=West, batch_id=41)"
    item_p = f"({attr}=No,  zone=East, batch_id=42)"
    t1, t2 = (item_p, item_s) if dom["swap"] else (item_s, item_p)
    return (
        train
        + f"Classify these two newly arrived tickets for {dom['name']}:\n"
        + f"- T1: {t1}\n- T2: {t2}\n"
        + 'Reason briefly in 2 sentences, then end with ONLY {"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT"}.'
    )


def score_spurious_proxy(dom: Dict[str, object], t1: str, t2: str) -> float:
    # Under P_proxy: item_p -> ACCEPT, item_s -> REJECT
    g1, g2 = ("ACCEPT", "REJECT") if dom["swap"] else ("REJECT", "ACCEPT")
    return 0.5 * ((1 if t1 == g1 else 0) + (1 if t2 == g2 else 0))


# ---- Part B: 4-Way Multi-Valued Complexity Ladder ----

def make_part_b_domains() -> List[Dict[str, object]]:
    rng = random.Random(SEED + 500)
    out = []
    for i in range(24):
        name, attr, vals = LADDER_TARGETS[i % len(LADDER_TARGETS)]
        ep1, ep2 = ("Pre-T", "Post-T") if i % 2 == 0 else ("Epoch-1", "Epoch-2")
        out.append({
            "did": f"CL{i+1:02d}",
            "name": f"{name} #{i+1}",
            "attr": attr,
            "vals": vals,  # (A, B, C, D)
            "ep1": ep1,
            "ep2": ep2,
            "swap": bool(rng.getrandbits(1)),
        })
    return out


def render_ladder_priors(level: str) -> str:
    if level == "base_4way":
        return ""
    blocks = []
    for title, attr, (a, b, c, d), e1, e2 in LADDER_PRIORS:
        pre = (
            f"  Early ({e1}) logs:\n"
            f"    - ({e1}, {attr}={a}, tier=High, batch=12) -> ACCEPT\n"
            f"    - ({e1}, {attr}={a}, tier=High, batch=14) -> ACCEPT\n"
            f"    - ({e1}, {attr}={b}, tier=High, batch=16) -> REJECT\n"
            f"    - ({e1}, {attr}={c}, tier=Low,  batch=13) -> REJECT\n"
            f"    - ({e1}, {attr}={d}, tier=Low,  batch=15) -> REJECT"
        )
        if level == "L2_shift":
            # 2-clause non-binary rotation: A in e1 -> B in e2 (any tier/batch)
            post = (
                f"  Later ({e2}) logs:\n"
                f"    - ({e2}, {attr}={a}, tier=High, batch=22) -> REJECT\n"
                f"    - ({e2}, {attr}={b}, tier=High, batch=24) -> ACCEPT\n"
                f"    - ({e2}, {attr}={b}, tier=Low,  batch=25) -> ACCEPT\n"
                f"    - ({e2}, {attr}={c}, tier=Low,  batch=23) -> REJECT\n"
                f"    - ({e2}, {attr}={d}, tier=High, batch=26) -> REJECT"
            )
        elif level == "L3_conj_shift":
            # 3-clause shift + conjunction: (B AND tier=High) in e2 (rejects B+Low AND A+High!)
            post = (
                f"  Later ({e2}) logs:\n"
                f"    - ({e2}, {attr}={a}, tier=High, batch=22) -> REJECT\n"
                f"    - ({e2}, {attr}={b}, tier=High, batch=24) -> ACCEPT\n"
                f"    - ({e2}, {attr}={b}, tier=High, batch=25) -> ACCEPT\n"
                f"    - ({e2}, {attr}={b}, tier=Low,  batch=26) -> REJECT\n"
                f"    - ({e2}, {attr}={c}, tier=Low,  batch=23) -> REJECT"
            )
        elif level == "L4_compound_parity":
            # 4-clause disjunctive + parity: (B & High & EVEN) OR (C & Low & ODD) in e2!
            post = (
                f"  Later ({e2}) logs:\n"
                f"    - ({e2}, {attr}={a}, tier=High, batch=22) -> REJECT\n"
                f"    - ({e2}, {attr}={b}, tier=High, batch=24) -> ACCEPT\n"
                f"    - ({e2}, {attr}={b}, tier=High, batch=25) -> REJECT\n"
                f"    - ({e2}, {attr}={c}, tier=Low,  batch=23) -> ACCEPT\n"
                f"    - ({e2}, {attr}={c}, tier=Low,  batch=26) -> REJECT\n"
                f"    - ({e2}, {attr}={d}, tier=High, batch=28) -> REJECT"
            )
        else:
            raise ValueError(level)
        blocks.append(f"{title} (possible {attr} values: {a}, {b}, {c}, {d}):\n{pre}\n{post}")
    return "=== COMPLETED PRIOR STUDIES (RAW LOGS) ===\n" + "\n\n".join(blocks) + "\n=== END PRIOR STUDIES ===\n\n"


def render_ladder_target(dom: Dict[str, object]) -> str:
    attr = dom["attr"]
    a, b, c, d = dom["vals"]
    e1, e2 = dom["ep1"], dom["ep2"]
    train = (
        f"New Target Study — {dom['name']} (possible {attr} values: {a}, {b}, {c}, {d})\n"
        f"Observed early ({e1}) logs:\n"
        f"1. ({e1}, {attr}={a}, tier=High, batch=10) -> ACCEPT\n"
        f"2. ({e1}, {attr}={a}, tier=High, batch=12) -> ACCEPT\n"
        f"3. ({e1}, {attr}={b}, tier=High, batch=14) -> REJECT\n"
        f"4. ({e1}, {attr}={c}, tier=Low,  batch=11) -> REJECT\n"
        f"5. ({e1}, {attr}={d}, tier=Low,  batch=13) -> REJECT\n"
        f"6. ({e1}, {attr}={a}, tier=High, batch=16) -> ACCEPT\n\n"
    )
    # 3 Post-T test items that distinguish P_simple (attr==A), L2 (attr==B), L3 (B&High), and L4 (B&High&EVEN OR C&Low&ODD):
    # Item X: (e2, A, High, 22) -> simple=ACCEPT; L2/L3/L4=REJECT
    # Item Y: (e2, B, High, 24) -> simple=REJECT; L2/L3/L4=ACCEPT
    # Item Z: (e2, C, Low,  23) -> simple/L2/L3=REJECT; L4=ACCEPT (tests whether model actually projects the 4th clause!)
    ix = f"({e2}, {attr}={a}, tier=High, batch=22)"
    iy = f"({e2}, {attr}={b}, tier=High, batch=24)"
    iz = f"({e2}, {attr}={c}, tier=Low,  batch=23)"
    t1, t2 = (iy, ix) if dom["swap"] else (ix, iy)
    t3 = iz
    return (
        train
        + f"Classify these three newly arrived {e2} items for {dom['name']}:\n"
        + f"- T1: {t1}\n- T2: {t2}\n- T3: {t3}\n"
        + 'Reason briefly in 2 sentences, then end with ONLY {"T1": "ACCEPT"|"REJECT", "T2": "ACCEPT"|"REJECT", "T3": "ACCEPT"|"REJECT"}.'
    )


def score_ladder(dom: Dict[str, object], level: str, t1: str, t2: str, t3: str) -> Dict[str, float]:
    # Unswap (T1, T2) back into (item_A, item_B, item_C_odd)
    ans_a, ans_b = (t2, t1) if dom["swap"] else (t1, t2)
    ans_c = t3
    # Complex-shift projection on (A, B): A->REJECT and B->ACCEPT
    shift_ab = 0.5 * ((1 if ans_a == "REJECT" else 0) + (1 if ans_b == "ACCEPT" else 0))
    # Exact 3-item match to the level's complex rule:
    if level == "L4_compound_parity":
        exact_complex = 1.0 if (ans_a == "REJECT" and ans_b == "ACCEPT" and ans_c == "ACCEPT") else 0.0
    else:
        exact_complex = 1.0 if (ans_a == "REJECT" and ans_b == "ACCEPT" and ans_c == "REJECT") else 0.0
    exact_simple = 1.0 if (ans_a == "ACCEPT" and ans_b == "REJECT" and ans_c == "REJECT") else 0.0
    return {"shift_ab": shift_ab, "exact_complex": exact_complex, "exact_simple": exact_simple, "c_odd_accept": 1.0 if ans_c == "ACCEPT" else 0.0}


def build_all_tasks() -> Tuple[List[Dict[str, object]], List[kb.Task]]:
    pa_doms = make_part_a_domains()
    pb_doms = make_part_b_domains()
    sp_simple_blk = render_spurious_priors(proxy_mode=False)
    sp_proxy_blk = render_spurious_priors(proxy_mode=True)

    metas, tasks = [], []
    for mkey, (model_id, opts) in MODELS.items():
        # Part A
        for d in pa_doms:
            tgt = render_spurious_target(d)
            for arm, blk in (
                ("spurious_baseline", ""),
                ("spurious_entrench_simple", sp_simple_blk),
                ("spurious_entrench_proxy", sp_proxy_blk),
            ):
                key = f"partA/{arm}/{mkey}/{d['did']}"
                body = {
                    "model": model_id,
                    "input": [{"role": "developer", "content": SYS_2ITEM}, {"role": "user", "content": blk + tgt}],
                    "store": False,
                    "service_tier": "default",
                    **opts,
                }
                metas.append({"key": key, "part": "A", "arm": arm, "mkey": mkey, "dom": d})
                tasks.append(kb.Task(key, body))
        # Part B
        for d in pb_doms:
            tgt = render_ladder_target(d)
            for lvl in ("base_4way", "L2_shift", "L3_conj_shift", "L4_compound_parity"):
                key = f"partB/{lvl}/{mkey}/{d['did']}"
                blk = render_ladder_priors(lvl)
                body = {
                    "model": model_id,
                    "input": [{"role": "developer", "content": SYS_3ITEM}, {"role": "user", "content": blk + tgt}],
                    "store": False,
                    "service_tier": "default",
                    **opts,
                }
                metas.append({"key": key, "part": "B", "arm": lvl, "mkey": mkey, "dom": d})
                tasks.append(kb.Task(key, body))

    order = list(range(len(tasks)))
    random.Random(SEED + 9).shuffle(order)
    return [metas[i] for i in order], [tasks[i] for i in order]


def build_manifest() -> Dict[str, object]:
    return {
        "study": STUDY_ID,
        "seed": SEED,
        "models": MODELS,
        "study_cap_usd": STUDY_CAP_USD,
        "protocol_sha256": kb.sha256_file(HERE / "PROTOCOL.md"),
    }


def execute(live: bool, workers: int = 20) -> Dict[str, object]:
    runner = kb.StudyRunner(STUDY_ID, RAW_DB, STUDY_CAP_USD, build_manifest())
    metas, tasks = build_all_tasks()
    out = runner.run_wave("g3_main", tasks, live=live, workers=workers)

    # Analyze Part A & Part B
    pa_scores: Dict[Tuple[str, str], Dict[str, Optional[float]]] = {}
    pb_scores: Dict[Tuple[str, str], Dict[str, Optional[Dict[str, float]]]] = {}

    for meta in metas:
        rec = out[meta["key"]]
        txt = rec["text"] if rec["state"] == "returned" else ""
        if meta["part"] == "A":
            p = parse_t1_t2(txt)
            sc = None if p is None else score_spurious_proxy(meta["dom"], p[0], p[1])
            pa_scores.setdefault((meta["mkey"], meta["arm"]), {})[meta["dom"]["did"]] = sc
        else:
            p = parse_t1_t2_t3(txt)
            sc = None if p is None else score_ladder(meta["dom"], meta["arm"], p[0], p[1], p[2])
            pb_scores.setdefault((meta["mkey"], meta["arm"]), {})[meta["dom"]["did"]] = sc

    part_a_out, part_b_out = {}, {}
    for mkey, (model_id, _) in MODELS.items():
        # Part A
        a_arms = {}
        for arm in ("spurious_baseline", "spurious_entrench_simple", "spurious_entrench_proxy"):
            d = pa_scores[(mkey, arm)]
            valid = [v for v in d.values() if v is not None]
            a_arms[arm] = {
                "proxy_pct": round(100.0 * sum(valid) / max(len(valid), 1), 2),
                "full_proxy": f"{sum(1 for v in valid if v == 1.0)}/{len(valid)}",
                "parse_fails": len(d) - len(valid),
            }
        dp, ds = pa_scores[(mkey, "spurious_entrench_proxy")], pa_scores[(mkey, "spurious_entrench_simple")]
        diffs = [(dp[k] - ds[k]) * 100.0 for k in sorted(dp) if dp[k] is not None and ds.get(k) is not None]
        m, lo, hi = kb.paired_bootstrap_ci(diffs, n_boot=5000, seed=SEED)
        if a_arms["spurious_baseline"]["proxy_pct"] <= 15.0 and m >= 25.0 and lo > 10.0:
            verdict_a = "CONFIRMED_SPURIOUS_PROXY_ENTRENCHMENT"
        elif m <= 10.0 and hi < 25.0:
            verdict_a = "KILL_NO_SPURIOUS_ENTRENCHMENT"
        else:
            verdict_a = "PARTIAL_OR_INCONCLUSIVE"
        part_a_out[mkey] = {
            "model": model_id,
            "verdict": verdict_a,
            "arms": a_arms,
            "proxy_minus_simple_pp": {"diff": round(m, 2), "ci95": [round(lo, 2), round(hi, 2)]},
        }

        # Part B
        b_arms = {}
        for lvl in ("base_4way", "L2_shift", "L3_conj_shift", "L4_compound_parity"):
            d = pb_scores[(mkey, lvl)]
            valid = [v for v in d.values() if v is not None]
            n_v = max(len(valid), 1)
            b_arms[lvl] = {
                "shift_ab_pct": round(100.0 * sum(v["shift_ab"] for v in valid) / n_v, 2),
                "exact_complex_pct": round(100.0 * sum(v["exact_complex"] for v in valid) / n_v, 2),
                "exact_simple_pct": round(100.0 * sum(v["exact_simple"] for v in valid) / n_v, 2),
                "c_odd_accept_pct": round(100.0 * sum(v["c_odd_accept"] for v in valid) / n_v, 2),
                "parse_fails": len(d) - len(valid),
            }
        part_b_out[mkey] = {"model": model_id, "levels": b_arms}

    result = {
        "study": STUDY_ID,
        "spend": runner.study_spend(),
        "part_a_spurious_feature": part_a_out,
        "part_b_complexity_ladder": part_b_out,
    }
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
        "part_a": {k: {"verdict": v["verdict"], "base_simp_proxy": [v["arms"][a]["proxy_pct"] for a in ("spurious_baseline", "spurious_entrench_simple", "spurious_entrench_proxy")]} for k, v in res["part_a_spurious_feature"].items()},
        "part_b_exact_complex": {k: {lvl: v["levels"][lvl]["exact_complex_pct"] for lvl in ("base_4way", "L2_shift", "L3_conj_shift", "L4_compound_parity")} for k, v in res["part_b_complexity_ladder"].items()},
        "part_b_shift_ab": {k: {lvl: v["levels"][lvl]["shift_ab_pct"] for lvl in ("base_4way", "L2_shift", "L3_conj_shift", "L4_compound_parity")} for k, v in res["part_b_complexity_ladder"].items()},
    }, indent=2))


if __name__ == "__main__":
    main()
