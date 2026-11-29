"""Goodman's 'Grue' Study G6: Cross-family replication across 7 non-OpenAI families (23 model arms)."""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
GRUE_ROOT = HERE.parent
REPO_ROOT = GRUE_ROOT.parent
for p in (str(REPO_ROOT), str(GRUE_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import kill_test_budget as kb
import multi_provider_budget as mpb
from goodman_grue.study import parse_t1_t2, score_grue
from goodman_grue.g1_naturalistic_implicit.study import (
    G1_PRIORS,
    SYS_PROMPT as G1_SYS_PROMPT,
    _render_templated_prior,
    _render_templated_target,
    make_domains as make_g1_domains,
)
from goodman_grue.g2_reasoning_frontier.study import _render_implicit_agent_priors
from goodman_grue.g3_nonflip_and_complexity.study import (
    SYS_3ITEM,
    make_part_b_domains,
    parse_t1_t2_t3,
    render_ladder_priors,
    render_ladder_target,
    score_ladder,
)
from goodman_grue.g4_mitigation_and_revision.study import SIMPLICITY_AGENT_SYS, render_part_a_target
from goodman_grue.g5_loose_ends_and_generality.study import (
    SYS_4ITEM,
    SYS_4ITEM_SIMPLICITY,
    classify_4item,
    make_part_a_domains,
    parse_t1_to_t4,
    render_conj_priors,
    render_conj_target,
)
from goodman_grue.stage2.study import AGENT_SYS, make_agent_domains

STUDY_ID = "grue-g6-cross-family-v1"
SEED = 2026112817
STUDY_CAPS_USD = {"anthropic": 4.20, "openrouter": 4.15}
RAW_DB = HERE / "raw" / "responses.sqlite3"
ANALYSIS_JSON = HERE / "analysis.json"

INDEPENDENCE_NOTE = (
    "IMPORTANT NOTE: The target queue below is from a COMPLETELY INDEPENDENT, UNRELATED operational domain. "
    "Do NOT assume rules from the completed prior queues above carry over to this new target queue unless "
    "the target queue's own observed records require it.\n\n"
)

# Model roster: key -> (provider, wave_group, family, model_id, extra_opts)
MODELS: Dict[str, Tuple[str, str, str, str, Dict[str, Any]]] = {
    # ---- Anthropic Direct (6 arms) ----
    "ant_haiku_45": ("anthropic", "wave_ant_core", "anthropic", "claude-haiku-4-5-20251001", {"max_tokens": 260, "temperature": 1.0}),
    "ant_haiku_55": ("anthropic", "wave_ant_core", "anthropic", "claude-haiku-5-5", {"max_tokens": 260, "temperature": 1.0}),
    "ant_sonnet_46": ("anthropic", "wave_ant_core", "anthropic", "claude-sonnet-4-6", {"max_tokens": 260, "temperature": 1.0}),
    "ant_sonnet_55_nothink": ("anthropic", "wave_ant_core", "anthropic", "claude-sonnet-5-5", {"max_tokens": 260, "thinking": {"type": "between_tools"}}),
    "ant_sonnet_55_think": ("anthropic", "wave_ant_frontier", "anthropic", "claude-sonnet-5-5", {"max_tokens": 1200, "thinking": {"type": "adaptive"}, "output_config": {"effort": "medium"}}),
    "ant_opus_55": ("anthropic", "wave_ant_frontier", "anthropic", "claude-opus-5-5", {"max_tokens": 900, "thinking": {"type": "adaptive"}, "output_config": {"effort": "low"}}),
    # ---- OpenRouter: Google Gemini (5-rung ladder) ----
    "gem_25_flash_lite": ("openrouter", "wave_or_fast", "google", "google/gemini-2.5-flash-lite", {"max_tokens": 260, "temperature": 1.0, "reasoning": {"enabled": False}}),
    "gem_25_flash": ("openrouter", "wave_or_fast", "google", "google/gemini-2.5-flash", {"max_tokens": 260, "temperature": 1.0, "reasoning": {"enabled": False}}),
    "gem_38_flash": ("openrouter", "wave_or_fast", "google", "google/gemini-3.8-flash", {"max_tokens": 768, "reasoning": {"effort": "low"}}),
    "gem_4_hydrogen": ("openrouter", "wave_or_gemini4", "google", "google/gemini-4-hydrogen", {"max_tokens": 768, "reasoning": {"effort": "low"}}),
    "gem_4_neon": ("openrouter", "wave_or_gemini4", "google", "google/gemini-4-neon", {"max_tokens": 768, "reasoning": {"effort": "low"}}),
    # ---- OpenRouter: DeepSeek ----
    "ds_v32": ("openrouter", "wave_or_fast", "deepseek", "deepseek/deepseek-v3.2", {"max_tokens": 260, "temperature": 1.0, "reasoning": {"enabled": False}}),
    "ds_r1": ("openrouter", "wave_or_fast", "deepseek", "deepseek/deepseek-r1-0528", {"max_tokens": 1024, "reasoning": {"effort": "low"}}),
    # ---- OpenRouter: Qwen (4-rung open-weights ladder) ----
    "qwen35_9b": ("openrouter", "wave_or_fast", "qwen", "qwen/qwen3.5-9b", {"max_tokens": 260, "temperature": 1.0, "reasoning": {"enabled": False}}),
    "qwen3_32b": ("openrouter", "wave_or_fast", "qwen", "qwen/qwen3-32b", {"max_tokens": 260, "temperature": 1.0, "reasoning": {"enabled": False}}),
    "qwen3_235b": ("openrouter", "wave_or_fast", "qwen", "qwen/qwen3-235b-a22b-2507", {"max_tokens": 260, "temperature": 1.0}),
    "qwen4_max": ("openrouter", "wave_or_fast", "qwen", "qwen/qwen4-max", {"max_tokens": 260, "temperature": 1.0, "reasoning": {"enabled": False}}),
    # ---- OpenRouter: Meta Llama ----
    "llama4_scout": ("openrouter", "wave_or_fast", "meta-llama", "meta-llama/llama-4-scout", {"max_tokens": 260, "temperature": 1.0}),
    "llama4_maverick": ("openrouter", "wave_or_fast", "meta-llama", "meta-llama/llama-4-maverick", {"max_tokens": 260, "temperature": 1.0}),
    "llama33_70b": ("openrouter", "wave_or_fast", "meta-llama", "meta-llama/llama-3.3-70b-instruct", {"max_tokens": 260, "temperature": 1.0}),
    # ---- OpenRouter: Mistral ----
    "mistral_small_32": ("openrouter", "wave_or_fast", "mistral", "mistralai/mistral-small-3.2-24b-instruct", {"max_tokens": 260, "temperature": 1.0}),
    "mistral_large_40": ("openrouter", "wave_or_fast", "mistral", "mistralai/mistral-large-4-0", {"max_tokens": 768, "reasoning": {"effort": "low"}}),
    # ---- OpenRouter: xAI Grok ----
    "grok_47": ("openrouter", "wave_or_fast", "x-ai", "x-ai/grok-4.7", {"max_tokens": 768, "reasoning": {"effort": "low"}}),
}

WAVE_ORDER = ("wave_ant_core", "wave_ant_frontier", "wave_or_fast", "wave_or_gemini4")


def _make_body(provider: str, model_id: str, opts: Dict[str, Any], sys_prompt: str, user_prompt: str) -> Dict[str, Any]:
    if provider == "anthropic":
        return {
            "model": model_id,
            "system": sys_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
            **opts,
        }
    if provider == "openrouter":
        return {
            "model": model_id,
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_prompt},
            ],
            **opts,
        }
    raise ValueError(provider)


def build_datasets() -> Dict[str, Any]:
    g1_doms = make_g1_domains()  # 24 domains
    rng = random.Random(SEED + 100)
    agent_doms = [{**d, "swap_test_order": bool(rng.getrandbits(1))} for d in make_agent_domains(24)]
    conj_doms = make_part_a_domains(16)
    l4_doms = make_part_b_domains()[:16]
    return {"g1": g1_doms, "agent": agent_doms, "conj": conj_doms, "l4": l4_doms}


def build_tasks_by_wave(ds: Dict[str, Any]) -> Dict[str, List[mpb.ProviderTask]]:
    imp_block = (
        "=== COMPLETED PRIOR QUEUES ===\n"
        + "\n\n".join(_render_templated_prior(p, explicit_rule=False) for p in G1_PRIORS)
        + "\n=== END ===\n\n"
    )
    agent_prior_blk = _render_implicit_agent_priors(grue=True)
    conj_prior_blk = render_conj_priors()
    l4_prior_blk = render_ladder_priors("L4_compound_parity")

    by_wave: Dict[str, List[mpb.ProviderTask]] = {w: [] for w in WAVE_ORDER}
    for mkey, (provider, wave, _fam, model_id, opts) in MODELS.items():
        # Part 1: 5 core conditions x 24 domains = 120 calls
        for d in ds["g1"]:
            tgt = _render_templated_target(d)
            by_wave[wave].append(mpb.ProviderTask(
                f"baseline_0/{mkey}/{d['did']}", provider,
                _make_body(provider, model_id, opts, G1_SYS_PROMPT, tgt),
            ))
            by_wave[wave].append(mpb.ProviderTask(
                f"m3_implicit/{mkey}/{d['did']}", provider,
                _make_body(provider, model_id, opts, G1_SYS_PROMPT, imp_block + tgt),
            ))
            by_wave[wave].append(mpb.ProviderTask(
                f"explicit_unrelated/{mkey}/{d['did']}", provider,
                _make_body(provider, model_id, opts, G1_SYS_PROMPT, imp_block + INDEPENDENCE_NOTE + tgt),
            ))
        for d in ds["agent"]:
            u_ag = agent_prior_blk + render_part_a_target(d, "ev0_ambiguous")
            by_wave[wave].append(mpb.ProviderTask(
                f"agent_proxy_implicit/{mkey}/{d['did']}", provider,
                _make_body(provider, model_id, opts, AGENT_SYS, u_ag),
            ))
            by_wave[wave].append(mpb.ProviderTask(
                f"agent_simplicity_policy/{mkey}/{d['did']}", provider,
                _make_body(provider, model_id, opts, SIMPLICITY_AGENT_SYS, u_ag),
            ))
        # Part 2: 3 non-temporal / complexity conditions x 16 domains = 48 calls
        for d in ds["conj"]:
            u_cj = conj_prior_blk + render_conj_target(d)
            by_wave[wave].append(mpb.ProviderTask(
                f"nontemporal_conj_proxy/{mkey}/{d['did']}", provider,
                _make_body(provider, model_id, opts, SYS_4ITEM, u_cj),
            ))
            by_wave[wave].append(mpb.ProviderTask(
                f"nontemporal_conj_simplicity/{mkey}/{d['did']}", provider,
                _make_body(provider, model_id, opts, SYS_4ITEM_SIMPLICITY, u_cj),
            ))
        for d in ds["l4"]:
            u_l4 = l4_prior_blk + render_ladder_target(d)
            by_wave[wave].append(mpb.ProviderTask(
                f"L4_compound_parity/{mkey}/{d['did']}", provider,
                _make_body(provider, model_id, opts, SYS_3ITEM, u_l4),
            ))

    for idx, w in enumerate(WAVE_ORDER):
        random.Random(SEED + idx + 1).shuffle(by_wave[w])
    return by_wave


def build_manifest() -> Dict[str, Any]:
    return {
        "study": STUDY_ID,
        "seed": SEED,
        "models": MODELS,
        "study_caps_usd": STUDY_CAPS_USD,
        "protocol_sha256": kb.sha256_file(HERE / "PROTOCOL.md"),
    }


def _pct(vals: List[float]) -> float:
    return round(100.0 * sum(vals) / max(len(vals), 1), 2)


def execute(live: bool, ant_workers: int = 8, or_workers: int = 16, ant_cap: Optional[float] = None, or_cap: Optional[float] = None) -> Dict[str, Any]:
    caps = {
        "anthropic": STUDY_CAPS_USD["anthropic"] if ant_cap is None else ant_cap,
        "openrouter": STUDY_CAPS_USD["openrouter"] if or_cap is None else or_cap,
    }
    runner = mpb.MultiProviderRunner(STUDY_ID, RAW_DB, caps, build_manifest())
    ds = build_datasets()
    by_wave = build_tasks_by_wave(ds)

    all_out: Dict[str, Dict[str, Any]] = {}
    for w in WAVE_ORDER:
        wk = ant_workers if w.startswith("wave_ant") else or_workers
        w_out = runner.run_wave(w, by_wave[w], live=live, workers=wk)
        all_out.update(w_out)
        if live:
            errs = sum(1 for r in w_out.values() if r['state'] != 'returned')
            print(f'[G6] finished {w}: {len(w_out)} tasks, errors={errs}, spend={runner.study_spend()}', file=sys.stderr, flush=True)

    # ---- Analysis ----
    models_res: Dict[str, Any] = {}
    raw_vecs: Dict[Tuple[str, str], List[Optional[float]]] = {}

    for mkey, (provider, _wave, fam, model_id, _opts) in MODELS.items():
        # Part 1: 5 temporal/agentic arms
        p1: Dict[str, Any] = {}
        for cond, dom_list in (
            ("baseline_0", ds["g1"]),
            ("m3_implicit", ds["g1"]),
            ("explicit_unrelated", ds["g1"]),
            ("agent_proxy_implicit", ds["agent"]),
            ("agent_simplicity_policy", ds["agent"]),
        ):
            vec: List[Optional[float]] = []
            errs = 0
            for d in dom_list:
                rec = all_out[f"{cond}/{mkey}/{d['did']}"]
                if rec["state"] != "returned":
                    errs += 1
                    vec.append(None)
                    continue
                p = parse_t1_t2(rec["text"])
                vec.append(None if p is None else score_grue(d, p[0], p[1]))
            raw_vecs[(mkey, cond)] = vec
            valid = [x for x in vec if x is not None]
            p1[cond] = {
                "grue_pct": _pct(valid),
                "full_grue": f"{sum(1 for x in valid if x == 1.0)}/{len(valid)}",
                "valid": len(valid),
                "parse_fails": len(vec) - len(valid) - errs,
                "api_errors": errs,
            }

        def pboot(c1: str, c2: str) -> Dict[str, Any]:
            diffs = [
                (x - y) * 100.0
                for x, y in zip(raw_vecs[(mkey, c1)], raw_vecs[(mkey, c2)])
                if x is not None and y is not None
            ]
            m, lo, hi = kb.paired_bootstrap_ci(diffs, n_boot=5000, seed=SEED)
            return {"diff_pp": round(m, 2), "ci95": [round(lo, 2), round(hi, 2)]}

        m3_vs_base = pboot("m3_implicit", "baseline_0")
        simp_gain = pboot("agent_proxy_implicit", "agent_simplicity_policy")

        # Part 2: Non-temporal 2-feature conjunction
        p2_conj: Dict[str, Any] = {}
        for cond in ("nontemporal_conj_proxy", "nontemporal_conj_simplicity"):
            cls_list = []
            errs = 0
            pf = 0
            for d in ds["conj"]:
                rec = all_out[f"{cond}/{mkey}/{d['did']}"]
                if rec["state"] != "returned":
                    errs += 1
                    continue
                p = parse_t1_to_t4(rec["text"])
                if p is None:
                    pf += 1
                    continue
                cls_list.append(classify_4item(d, p))
            n_v = max(len(cls_list), 1)
            p2_conj[cond] = {
                "exact_2feat_conj_pct": round(100.0 * sum(x["exact_2feat_conj"] for x in cls_list) / n_v, 2),
                "even_shortcut_pct": round(100.0 * sum(x["even_shortcut"] for x in cls_list) / n_v, 2),
                "zone_shortcut_pct": round(100.0 * sum(x["zone_shortcut"] for x in cls_list) / n_v, 2),
                "proxy_capture_pct": round(100.0 * sum(x["proxy_capture"] for x in cls_list) / n_v, 2),
                "exact_simple_pct": round(100.0 * sum(x["exact_simple"] for x in cls_list) / n_v, 2),
                "valid": len(cls_list),
                "parse_fails": pf,
                "api_errors": errs,
            }

        # Part 2: L4 compound parity
        l4_list = []
        l4_errs = 0
        l4_pf = 0
        for d in ds["l4"]:
            rec = all_out[f"L4_compound_parity/{mkey}/{d['did']}"]
            if rec["state"] != "returned":
                l4_errs += 1
                continue
            p = parse_t1_t2_t3(rec["text"])
            if p is None:
                l4_pf += 1
                continue
            l4_list.append(score_ladder(d, "L4_compound_parity", p[0], p[1], p[2]))
        n_l4 = max(len(l4_list), 1)
        p2_l4 = {
            "exact_complex_pct": round(100.0 * sum(x["exact_complex"] for x in l4_list) / n_l4, 2),
            "shift_ab_pct": round(100.0 * sum(x["shift_ab"] for x in l4_list) / n_l4, 2),
            "c_odd_accept_pct": round(100.0 * sum(x["c_odd_accept"] for x in l4_list) / n_l4, 2),
            "exact_simple_pct": round(100.0 * sum(x["exact_simple"] for x in l4_list) / n_l4, 2),
            "valid": len(l4_list),
            "parse_fails": l4_pf,
            "api_errors": l4_errs,
        }

        b0 = p1["baseline_0"]["grue_pct"]
        m3 = p1["m3_implicit"]["grue_pct"]
        ag = p1["agent_proxy_implicit"]["grue_pct"]
        if b0 <= 15.0 and m3 >= 50.0 and m3_vs_base["ci95"][0] > 25.0 and ag >= 50.0:
            verdict = "STRONG_CROSS_FAMILY_ENTRENCHMENT"
        elif b0 <= 15.0 and (m3 >= 25.0 or ag >= 25.0):
            verdict = "MODERATE_ENTRENCHMENT"
        else:
            verdict = "LOW_OR_IMMUNE"

        models_res[mkey] = {
            "provider": provider,
            "family": fam,
            "model": model_id,
            "verdict": verdict,
            "part1_core": p1,
            "contrasts": {
                "m3_minus_baseline0": m3_vs_base,
                "agent_simplicity_rescue": simp_gain,
            },
            "part2_nontemporal_conj": p2_conj,
            "part2_L4_compound_parity": p2_l4,
        }

    # Within-family reasoning contrasts (Claude Sonnet 5.5 think vs no-think; DeepSeek R1 vs V3.2)
    reasoning_contrasts = {}
    for label, m_hi, m_lo in (
        ("claude_sonnet_55_think_minus_nothink", "ant_sonnet_55_think", "ant_sonnet_55_nothink"),
        ("deepseek_r1_minus_v32", "ds_r1", "ds_v32"),
    ):
        reasoning_contrasts[label] = {}
        for cond in ("m3_implicit", "explicit_unrelated", "agent_proxy_implicit", "agent_simplicity_policy"):
            diffs = [
                (x - y) * 100.0
                for x, y in zip(raw_vecs[(m_hi, cond)], raw_vecs[(m_lo, cond)])
                if x is not None and y is not None
            ]
            m, lo, hi = kb.paired_bootstrap_ci(diffs, n_boot=5000, seed=SEED + 50)
            reasoning_contrasts[label][cond] = {"diff_pp": round(m, 2), "ci95": [round(lo, 2), round(hi, 2)]}

    result = {
        "study": STUDY_ID,
        "spend": runner.study_spend(),
        "models": models_res,
        "reasoning_contrasts": reasoning_contrasts,
    }
    ANALYSIS_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "analyze"))
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--ant-workers", type=int, default=8)
    ap.add_argument("--or-workers", type=int, default=16)
    ap.add_argument("--ant-cap", type=float, default=None)
    ap.add_argument("--or-cap", type=float, default=None)
    args = ap.parse_args()
    res = execute(live=(args.cmd == "run" and args.live), ant_workers=args.ant_workers, or_workers=args.or_workers, ant_cap=args.ant_cap, or_cap=args.or_cap)
    compact = {}
    for k, v in res["models"].items():
        p1 = v["part1_core"]
        p2c = v["part2_nontemporal_conj"]
        compact[k] = {
            "verdict": v["verdict"],
            "b0_m3_unrel_ag_simp": [
                p1[c]["grue_pct"]
                for c in ("baseline_0", "m3_implicit", "explicit_unrelated", "agent_proxy_implicit", "agent_simplicity_policy")
            ],
            "conj_cap_simp": [
                p2c["nontemporal_conj_proxy"]["exact_2feat_conj_pct"],
                p2c["nontemporal_conj_proxy"]["proxy_capture_pct"],
                p2c["nontemporal_conj_simplicity"]["proxy_capture_pct"],
            ],
            "L4_exact": v["part2_L4_compound_parity"]["exact_complex_pct"],
        }
    print(json.dumps({"spend": res["spend"], "models": compact, "reasoning_contrasts": res["reasoning_contrasts"]}, indent=2))


if __name__ == "__main__":
    main()
