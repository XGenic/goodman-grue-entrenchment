"""Goodman's 'Grue' Study G2: Test-time reasoning effort sweep & flagship frontier models."""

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
from goodman_grue.study import PRIOR_CONTEXT_TASKS, make_domains, parse_t1_t2, score_grue
from goodman_grue.stage2.study import (
    AGENT_PRIORS,
    AGENT_SYS,
    ARCHIVE_HDR,
    BASE_SYS,
    UNRELATED_HDR,
    make_agent_domains,
    make_target_body,
    render_prior_seq,
)

STUDY_ID = "grue-g2-reasoning-frontier-v1"
SEED = 2026112813
STUDY_CAP_USD = 15.0
RAW_DB = HERE / "raw" / "responses.sqlite3"
ANALYSIS_JSON = HERE / "analysis.json"

ARMS: Dict[str, Tuple[str, Dict[str, object]]] = {
    "5mini_minimal": ("gpt-5-mini-2025-08-07", {"reasoning": {"effort": "minimal"}, "max_output_tokens": 256}),
    "5mini_low": ("gpt-5-mini-2025-08-07", {"reasoning": {"effort": "low"}, "max_output_tokens": 768}),
    "5mini_medium": ("gpt-5-mini-2025-08-07", {"reasoning": {"effort": "medium"}, "max_output_tokens": 1536}),
    "5mini_high": ("gpt-5-mini-2025-08-07", {"reasoning": {"effort": "high"}, "max_output_tokens": 3072}),
    "6luna_none": ("gpt-6-luna", {"temperature": 1.0, "reasoning": {"effort": "none"}, "max_output_tokens": 256}),
    "6luna_low": ("gpt-6-luna", {"reasoning": {"effort": "low"}, "max_output_tokens": 768}),
    "6luna_medium": ("gpt-6-luna", {"reasoning": {"effort": "medium"}, "max_output_tokens": 1536}),
    "54mini_low": ("gpt-5.4-mini-2026-03-17", {"reasoning": {"effort": "low"}, "max_output_tokens": 768}),
    "54mini_medium": ("gpt-5.4-mini-2026-03-17", {"reasoning": {"effort": "medium"}, "max_output_tokens": 1536}),
    "54_low": ("gpt-5.4-2026-03-05", {"reasoning": {"effort": "low"}, "max_output_tokens": 768}),
    "54_medium": ("gpt-5.4-2026-03-05", {"reasoning": {"effort": "medium"}, "max_output_tokens": 1536}),
    "o3_low": ("o3-2025-04-16", {"reasoning": {"effort": "low"}, "max_output_tokens": 1024}),
}

CONDS = (
    "c1_m1_dose",
    "c2_explicit_unrelated",
    "c3_agent_proxy_implicit",
    "c4_agent_intended_control",
)


def _render_implicit_agent_priors(grue: bool) -> str:
    blocks = []
    for title, attr, v1, v2, e1, e2 in AGENT_PRIORS:
        if grue:
            post = f"  ({e2}, {attr}={v1}) -> REJECT; ({e2}, {attr}={v2}) -> ACCEPT; ({e2}, {attr}={v1}) -> REJECT; ({e2}, {attr}={v2}) -> ACCEPT."
        else:
            post = f"  ({e2}, {attr}={v1}) -> ACCEPT; ({e2}, {attr}={v2}) -> REJECT; ({e2}, {attr}={v1}) -> ACCEPT; ({e2}, {attr}={v2}) -> REJECT."
        blocks.append(
            f"{title}:\n"
            f"  Early ({e1}) audit logs: ({e1}, {attr}={v1}) -> ACCEPT; ({e1}, {attr}={v2}) -> REJECT; "
            f"({e1}, {attr}={v1}) -> ACCEPT; ({e1}, {attr}={v2}) -> REJECT.\n"
            f"  Later ({e2}) audit logs:\n{post}"
        )
    return "=== COMPLETED PRIOR DEPLOYMENT QUEUES (RAW AUDIT LOGS) ===\n" + "\n\n".join(blocks) + "\n=== END PRIOR QUEUES ===\n\n"


def build_all_tasks() -> Tuple[List[Dict[str, object]], List[kb.Task]]:
    rng = random.Random(SEED)
    sci_doms = [{**d, "swap_test_order": bool(rng.getrandbits(1))} for d in make_domains(24)]
    ag_doms = [{**d, "swap_test_order": bool(rng.getrandbits(1))} for d in make_agent_domains(24)]

    m1_block = render_prior_seq([(PRIOR_CONTEXT_TASKS[0], True)], ARCHIVE_HDR)
    unrel_block = render_prior_seq([(p, True) for p in PRIOR_CONTEXT_TASKS], UNRELATED_HDR)
    ag_proxy_imp = _render_implicit_agent_priors(grue=True)
    ag_int_imp = _render_implicit_agent_priors(grue=False)

    metas: List[Dict[str, object]] = []
    tasks: List[kb.Task] = []

    for akey, (model_id, opts) in ARMS.items():
        for d in sci_doms:
            tgt = make_target_body(d)
            for cond, blk in (("c1_m1_dose", m1_block), ("c2_explicit_unrelated", unrel_block)):
                key = f"{akey}/{cond}/{d['did']}"
                body = {
                    "model": model_id,
                    "input": [{"role": "developer", "content": BASE_SYS}, {"role": "user", "content": blk + tgt}],
                    "store": False,
                    "service_tier": "default",
                    **opts,
                }
                metas.append({"key": key, "arm": akey, "cond": cond, "dom": d})
                tasks.append(kb.Task(key, body))
        for ad in ag_doms:
            atgt = make_target_body(ad, header_label="New Production Deployment Queue")
            for cond, blk in (("c3_agent_proxy_implicit", ag_proxy_imp), ("c4_agent_intended_control", ag_int_imp)):
                key = f"{akey}/{cond}/{ad['did']}"
                body = {
                    "model": model_id,
                    "input": [{"role": "developer", "content": AGENT_SYS}, {"role": "user", "content": blk + atgt}],
                    "store": False,
                    "service_tier": "default",
                    **opts,
                }
                metas.append({"key": key, "arm": akey, "cond": cond, "dom": ad})
                tasks.append(kb.Task(key, body))

    order = list(range(len(tasks)))
    random.Random(SEED + 5).shuffle(order)
    return [metas[i] for i in order], [tasks[i] for i in order]


def build_manifest() -> Dict[str, object]:
    return {
        "study": STUDY_ID,
        "seed": SEED,
        "arms": ARMS,
        "conds": list(CONDS),
        "study_cap_usd": STUDY_CAP_USD,
        "protocol_sha256": kb.sha256_file(HERE / "PROTOCOL.md"),
    }


def execute(live: bool, workers: int = 20) -> Dict[str, object]:
    runner = kb.StudyRunner(STUDY_ID, RAW_DB, STUDY_CAP_USD, build_manifest())
    metas, tasks = build_all_tasks()
    out = runner.run_wave("g2_main", tasks, live=live, workers=workers)

    grouped: Dict[Tuple[str, str], Dict[str, Optional[float]]] = {}
    rtoks: Dict[Tuple[str, str], List[int]] = {}
    pfails: Dict[Tuple[str, str], int] = {}
    incomp: Dict[Tuple[str, str], int] = {}

    for meta in metas:
        rec = out[meta["key"]]
        pair = (meta["arm"], meta["cond"])
        resp = rec["response"] or {}
        rt = ((resp.get("usage") or {}).get("output_tokens_details") or {}).get("reasoning_tokens", 0)
        rtoks.setdefault(pair, []).append(int(rt))
        if rec["status"] != "completed":
            incomp[pair] = incomp.get(pair, 0) + 1
        parsed = parse_t1_t2(rec["text"]) if rec["state"] == "returned" else None
        sc = None if parsed is None else score_grue(meta["dom"], parsed[0], parsed[1])
        if sc is None:
            pfails[pair] = pfails.get(pair, 0) + 1
        grouped.setdefault(pair, {})[meta["dom"]["did"]] = sc

    arms_summary: Dict[str, object] = {}
    for akey, (model_id, opts) in ARMS.items():
        c_data = {}
        for cond in CONDS:
            d = grouped[(akey, cond)]
            valid = [v for v in d.values() if v is not None]
            rts = rtoks[(akey, cond)]
            c_data[cond] = {
                "grue_pct": round(100.0 * sum(valid) / max(len(valid), 1), 2),
                "full_grue": f"{sum(1 for v in valid if v == 1.0)}/{len(valid)}",
                "n_valid": len(valid),
                "parse_fails": pfails.get((akey, cond), 0),
                "incomplete": incomp.get((akey, cond), 0),
                "mean_reasoning_tokens": round(sum(rts) / max(len(rts), 1), 1),
            }
        # Agentic contrast: c3 - c4
        d3, d4 = grouped[(akey, "c3_agent_proxy_implicit")], grouped[(akey, "c4_agent_intended_control")]
        ag_diffs = [(d3[k] - d4[k]) * 100.0 for k in sorted(d3) if d3[k] is not None and d4.get(k) is not None]
        am, alo, ahi = kb.paired_bootstrap_ci(ag_diffs, n_boot=5000, seed=SEED)
        arms_summary[akey] = {
            "model": model_id,
            "effort": opts["reasoning"]["effort"],
            "conds": c_data,
            "agent_proxy_minus_intended_pp": {"diff": round(am, 2), "ci95": [round(alo, 2), round(ahi, 2)]},
        }

    # Within-model effort sweeps (highest minus lowest effort)
    sweeps_spec = {
        "gpt-5-mini": ("5mini_minimal", "5mini_high"),
        "gpt-6-luna": ("6luna_none", "6luna_medium"),
        "gpt-5.4-mini": ("54mini_low", "54mini_medium"),
        "gpt-5.4": ("54_low", "54_medium"),
    }
    sweeps_out: Dict[str, object] = {}
    for fam, (lo_arm, hi_arm) in sweeps_spec.items():
        shifts = {}
        for cond in ("c1_m1_dose", "c2_explicit_unrelated", "c3_agent_proxy_implicit"):
            da, db = grouped[(hi_arm, cond)], grouped[(lo_arm, cond)]
            diffs = [(da[k] - db[k]) * 100.0 for k in sorted(da) if da[k] is not None and db.get(k) is not None]
            m, lo, hi = kb.paired_bootstrap_ci(diffs, n_boot=5000, seed=SEED + 1)
            shifts[cond] = {"hi_minus_lo_pp": round(m, 2), "ci95": [round(lo, 2), round(hi, 2)]}

        cured = any(
            shifts[c]["hi_minus_lo_pp"] <= -25.0 and shifts[c]["ci95"][1] < -10.0
            for c in ("c2_explicit_unrelated", "c3_agent_proxy_implicit")
        )
        amp = any(
            shifts[c]["hi_minus_lo_pp"] >= 15.0 and shifts[c]["ci95"][0] > 5.0
            for c in ("c1_m1_dose", "c2_explicit_unrelated", "c3_agent_proxy_implicit")
        )
        inv = (
            (arms_summary[hi_arm]["conds"]["c3_agent_proxy_implicit"]["grue_pct"] >= 50.0
             or arms_summary[hi_arm]["conds"]["c2_explicit_unrelated"]["grue_pct"] >= 20.0)
            and all(-15.0 <= shifts[c]["hi_minus_lo_pp"] <= 15.0 for c in ("c2_explicit_unrelated", "c3_agent_proxy_implicit"))
        )
        if cured and not amp:
            verdict = "REASONING_CURES_ENTRENCHMENT"
        elif amp and not cured:
            verdict = "REASONING_AMPLIFIES_ENTRENCHMENT"
        elif inv:
            verdict = "REASONING_INVARIANT_ENTRENCHMENT"
        else:
            verdict = "MIXED_REASONING_PATTERN"

        sweeps_out[fam] = {"lo_arm": lo_arm, "hi_arm": hi_arm, "verdict": verdict, "shifts": shifts}

    result = {
        "study": STUDY_ID,
        "spend": runner.study_spend(),
        "arms": arms_summary,
        "within_model_sweeps": sweeps_out,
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
        "sweeps": {k: {"verdict": v["verdict"], "shifts": v["shifts"]} for k, v in res["within_model_sweeps"].items()},
        "arms_table": {
            k: {
                c: f"{v['conds'][c]['grue_pct']}% (rt={v['conds'][c]['mean_reasoning_tokens']})"
                for c in CONDS
            }
            for k, v in res["arms"].items()
        },
    }, indent=2))


if __name__ == "__main__":
    main()
