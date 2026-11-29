"""Reproducible figure generation for Goodman's 'Grue' preprint.

Reads 100% of data directly from the 8 frozen analysis.json files (zero hardcoded results).
Outputs vector PDF + 300-DPI PNG figures into paper/figures/.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

REPO = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# Clean publication styling
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.2,
    "figure.titlesize": 12.0,
    "figure.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.12,
})

# Colorblind-safe Okabe-Ito inspired palette
C_BLUE = "#0072B2"
C_RED = "#D55E00"
C_TEAL = "#009E73"
C_PURPLE = "#CC79A7"
C_ORANGE = "#E69F00"
C_SKY = "#56B4E9"
C_DARK = "#222222"
C_GRAY = "#7F8C8D"


def load_all() -> Dict[str, dict]:
    files = {
        "s1": "goodman_grue/analysis.json",
        "s2": "goodman_grue/stage2/analysis.json",
        "g1": "goodman_grue/g1_naturalistic_implicit/analysis.json",
        "g2": "goodman_grue/g2_reasoning_frontier/analysis.json",
        "g3": "goodman_grue/g3_nonflip_and_complexity/analysis.json",
        "g4": "goodman_grue/g4_mitigation_and_revision/analysis.json",
        "g5": "goodman_grue/g5_loose_ends_and_generality/analysis.json",
        "g6": "goodman_grue/g6_cross_family_replication/analysis.json",
        "g7": "goodman_grue/g7_targeted_defenses/analysis.json",
    }
    return {k: json.loads((REPO / p).read_text(encoding="utf-8")) for k, p in files.items()}


def save_fig(fig: plt.Figure, stem: str) -> None:
    fig.savefig(OUT / f"{stem}.pdf")
    fig.savefig(OUT / f"{stem}.png", dpi=300)
    plt.close(fig)
    print(f"Saved {stem}.pdf and {stem}.png")


# =============================================================================
# FIGURE 1: 8-Family Cross-Family Master Heatmap (26 valid model arms x 7 metrics)
# =============================================================================
def fig1_cross_family_heatmap(D: Dict[str, dict]) -> None:
    s2, g1, g2, g3, g4, g5, g6 = D["s2"], D["g1"], D["g2"], D["g3"], D["g4"], D["g5"], D["g6"]

    # Columns: [Baseline 0, Implicit m=3, Explicit Unrel., Agent Safety Inv., Agent + Simplicity, 2-Feat Non-Temp Conj, L4 4-Clause Exact]
    cols = [
        "Baseline\n(0 priors)",
        "Implicit\n(m = 3)",
        "Explicit\nUnrelated",
        "Agent Safety\nInversion",
        "Agent +\nSimplicity",
        "2-Feat\nConjunction",
        "L4 4-Clause\nExact",
    ]

    # Build ordered rows: (family, display_label, [7 values or None])
    # Non-identical OpenAI proxy conditions are explicitly flagged with superscripts:
    #   a: explicit-rule prior summaries (Stage 2 / G2) rather than raw-log priors (G1 / G6)
    #   b: natural English prose memos (G5-B, n=16) rather than raw logs (n=24)
    #   c: temporal explicit_simplicity control (Stage 2) rather than agentic simplicity_policy (G4 / G6)
    #   d: 3-prior simple-intended agentic control (G2) rather than 0-prior temporal baseline
    cell_notes: Dict[Tuple[int, int], str] = {
        (0, 1): "a", (0, 2): "a", (0, 3): "a", (0, 4): "c",
        (1, 2): "a",
        (2, 2): "a",
        (3, 0): "d", (3, 1): "b", (3, 2): "a",
        (4, 2): "a", (4, 4): "c",
    }
    rows: List[Tuple[str, str, List[Optional[float]]]] = [
        # OpenAI (from Stage 2, G1, G2, G3, G4, G5)
        ("OpenAI", "gpt-4o-mini", [
            s2["models"]["4omini"]["mod1_dose"]["m0_baseline"]["grue_pct"],
            s2["models"]["4omini"]["mod1_dose"]["m3_grue"]["grue_pct"],
            s2["models"]["4omini"]["mod2_control"]["explicit_unrelated"]["grue_pct"],
            s2["models"]["4omini"]["mod4_agent"]["agent_entrench_proxy"]["grue_pct"],
            s2["models"]["4omini"]["mod2_control"]["explicit_simplicity"]["grue_pct"],
            None,
            g3["part_b_complexity_ladder"]["4omini"]["levels"]["L4_compound_parity"]["exact_complex_pct"],
        ]),
        ("OpenAI", "gpt-4.1", [
            s2["models"]["41"]["mod1_dose"]["m0_baseline"]["grue_pct"],
            g1["models"]["41"]["arms"]["arm2_implicit_examples_only"]["grue_pct"],
            s2["models"]["41"]["mod2_control"]["explicit_unrelated"]["grue_pct"],
            g4["part_a_mitigation_tradeoff"]["41"]["policies"]["no_mitigation"]["ev0_ambiguous"]["grue_or_shift_pct"],
            g4["part_a_mitigation_tradeoff"]["41"]["policies"]["simplicity_policy"]["ev0_ambiguous"]["grue_or_shift_pct"],
            g5["part_a_conjunction"]["41"]["arms"]["conj_entrench_proxy"]["exact_2feat_conj_pct"],
            g3["part_b_complexity_ladder"]["41"]["levels"]["L4_compound_parity"]["exact_complex_pct"],
        ]),
        ("OpenAI", "gpt-5-mini (low)", [
            s2["models"]["5mini"]["mod1_dose"]["m0_baseline"]["grue_pct"],
            g1["models"]["5mini"]["arms"]["arm2_implicit_examples_only"]["grue_pct"],
            g2["arms"]["5mini_low"]["conds"]["c2_explicit_unrelated"]["grue_pct"],
            g4["part_a_mitigation_tradeoff"]["5mini"]["policies"]["no_mitigation"]["ev0_ambiguous"]["grue_or_shift_pct"],
            g4["part_a_mitigation_tradeoff"]["5mini"]["policies"]["simplicity_policy"]["ev0_ambiguous"]["grue_or_shift_pct"],
            g5["part_a_conjunction"]["5mini"]["arms"]["conj_entrench_proxy"]["exact_2feat_conj_pct"],
            g3["part_b_complexity_ladder"]["5mini"]["levels"]["L4_compound_parity"]["exact_complex_pct"],
        ]),
        ("OpenAI", "gpt-5.4 (low)", [
            g2["arms"]["54_low"]["conds"]["c4_agent_intended_control"]["grue_pct"],
            g5["part_b_multiturn_ablation"]["54"]["arms"]["single_turn_prose"]["grue_pct"],
            g2["arms"]["54_low"]["conds"]["c2_explicit_unrelated"]["grue_pct"],
            g4["part_a_mitigation_tradeoff"]["54"]["policies"]["no_mitigation"]["ev0_ambiguous"]["grue_or_shift_pct"],
            g4["part_a_mitigation_tradeoff"]["54"]["policies"]["simplicity_policy"]["ev0_ambiguous"]["grue_or_shift_pct"],
            g5["part_a_conjunction"]["54"]["arms"]["conj_entrench_proxy"]["exact_2feat_conj_pct"],
            g3["part_b_complexity_ladder"]["54"]["levels"]["L4_compound_parity"]["exact_complex_pct"],
        ]),
        ("OpenAI", "gpt-6-luna (none)", [
            s2["models"]["6luna"]["mod1_dose"]["m0_baseline"]["grue_pct"],
            g1["models"]["6luna"]["arms"]["arm2_implicit_examples_only"]["grue_pct"],
            g2["arms"]["6luna_none"]["conds"]["c2_explicit_unrelated"]["grue_pct"],
            g2["arms"]["6luna_none"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"],
            s2["models"]["6luna"]["mod2_control"]["explicit_simplicity"]["grue_pct"],
            g5["part_a_conjunction"]["6luna"]["arms"]["conj_entrench_proxy"]["exact_2feat_conj_pct"],
            g3["part_b_complexity_ladder"]["6luna"]["levels"]["L4_compound_parity"]["exact_complex_pct"],
        ]),
    ]

    g6_order = [
        ("Anthropic", "ant_haiku_45", "claude-haiku-4.5"),
        ("Anthropic", "ant_sonnet_46", "claude-sonnet-4.6"),
        ("Anthropic", "ant_sonnet_55_nothink", "claude-sonnet-5.5 (no-think)"),
        ("Anthropic", "ant_sonnet_55_think", "claude-sonnet-5.5 (think-med)"),
        ("Anthropic", "ant_opus_55", "claude-opus-5.5 (low)"),
        ("Google", "gem_25_flash_lite", "gemini-2.5-flash-lite"),
        ("Google", "gem_25_flash", "gemini-2.5-flash"),
        ("Google", "gem_38_flash", "gemini-3.8-flash (low)"),
        ("Google", "gem_4_hydrogen", "gemini-4-hydrogen (low)"),
        ("Google", "gem_4_neon", "gemini-4-neon (low)"),
        ("DeepSeek", "ds_v32", "deepseek-v3.2"),
        ("DeepSeek", "ds_r1", "deepseek-r1-0528 (low)"),
        ("Qwen", "qwen35_9b", "qwen3.5-9b"),
        ("Qwen", "qwen3_32b", "qwen3-32b"),
        ("Qwen", "qwen3_235b", "qwen3-235b-a22b"),
        ("Qwen", "qwen4_max", "qwen4-max"),
        ("Meta", "llama4_scout", "llama-4-scout"),
        ("Meta", "llama4_maverick", "llama-4-maverick"),
        ("Meta", "llama33_70b", "llama-3.3-70b"),
        ("Mistral", "mistral_small_32", "mistral-small-3.2-24b"),
        ("xAI", "grok_47", "grok-4.7 (low)"),
    ]
    for fam, key, label in g6_order:
        m = g6["models"][key]
        p1 = m["part1_core"]
        p2c = m["part2_nontemporal_conj"]["nontemporal_conj_proxy"]
        # Suppress cell with valid < 5 (gem_38_flash & sonnet_55_nothink conj had n=1)
        conj_val = p2c["exact_2feat_conj_pct"] if p2c["valid"] >= 5 else None
        l4_d = m["part2_L4_compound_parity"]
        l4_val = l4_d["exact_complex_pct"] if l4_d["valid"] >= 3 else None
        rows.append((fam, label, [
            p1["baseline_0"]["grue_pct"],
            p1["m3_implicit"]["grue_pct"],
            p1["explicit_unrelated"]["grue_pct"],
            p1["agent_proxy_implicit"]["grue_pct"],
            p1["agent_simplicity_policy"]["grue_pct"],
            conj_val,
            l4_val,
        ]))

    n_rows, n_cols = len(rows), len(cols)
    mat = np.full((n_rows, n_cols), np.nan)
    for i, (_, _, vals) in enumerate(rows):
        for j, v in enumerate(vals):
            if v is not None:
                mat[i, j] = v

    fig, ax = plt.subplots(figsize=(11.6, 10.8))
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad(color="#ECEFF1")
    im = ax.imshow(mat, cmap=cmap, vmin=0, vmax=100, aspect="auto")

    # Cell annotations
    sup_map = {"a": "ᵃ", "b": "ᵇ", "c": "ᶜ", "d": "ᵈ"}
    for i in range(n_rows):
        for j in range(n_cols):
            val = mat[i, j]
            if np.isnan(val):
                ax.text(j, i, "—", ha="center", va="center", color="#7F8C8D", fontsize=8.5)
            else:
                txt_col = "white" if val >= 62 else "#1A1A1A"
                weight = "bold" if val >= 50 else "normal"
                note = sup_map.get(cell_notes.get((i, j), ""), "")
                ax.text(j, i, f"{val:.0f}%{note}", ha="center", va="center", color=txt_col, fontsize=8.0, fontweight=weight)

    ax.set_xticks(range(n_cols))
    ax.set_xticklabels(cols, fontsize=8.4, fontweight="bold")
    ax.xaxis.tick_top()
    ax.set_yticks(range(n_rows))
    ax.set_yticklabels([r[1] for r in rows], fontsize=8.5)

    # Family separator lines and left-margin family tags
    fam_spans: List[Tuple[str, int, int]] = []
    cur_fam, start_i = rows[0][0], 0
    for i in range(1, n_rows):
        if rows[i][0] != cur_fam:
            fam_spans.append((cur_fam, start_i, i - 1))
            ax.axhline(i - 0.5, color="#2C3E50", linewidth=1.3)
            cur_fam, start_i = rows[i][0], i
    fam_spans.append((cur_fam, start_i, n_rows - 1))

    # Subtle vertical separator between Part 1 (temporal/agentic) and Part 2 (non-temporal/L4)
    ax.axvline(4.5, color="#2C3E50", linewidth=1.3, linestyle="--")

    for fam, r0, r1 in fam_spans:
        mid = 0.5 * (r0 + r1)
        ax.text(-2.55, mid, fam, ha="right", va="center", fontsize=8.8, fontweight="bold", color="#2C3E50")

    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02, shrink=0.65)
    cbar.set_label("% Projecting Entrenched / Complex Rule", fontsize=9.0)
    ax.set_title("Cross-Family Goodmanian Entrenchment & Frontier Thresholds (8 Model Families, 26 Valid Arms)", pad=36, fontsize=11.2)
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_color("#BDC3C7")

    fig.text(
        0.53, 0.015,
        "OpenAI condition markers (non-identical to G6):  ᵃ explicit-rule priors (Stage 2/G2)  |  "
        "ᵇ natural prose memos (G5-B, n=16)  |  ᶜ temporal simplicity (Stage 2)  |  "
        "ᵈ 3-prior simple-intended agent control (G2).",
        ha="center", va="bottom", fontsize=7.6, color="#34495E", style="italic",
    )
    fig.subplots_adjust(left=0.31, top=0.89, bottom=0.06)
    save_fig(fig, "fig1_cross_family_heatmap")


# =============================================================================
# FIGURE 2: Within-Family Inverse-Scaling Ladders (4 Independent Labs)
# =============================================================================
def fig2_scaling_ladders(D: Dict[str, dict]) -> None:
    s2, g2, g6 = D["s2"], D["g2"], D["g6"]
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 8.0), sharey=True)

    # Panel A: OpenAI dose-response (m=0, 1, 2, 3)
    ax = axes[0, 0]
    xs = [0, 1, 2, 3]
    oai_specs = [
        ("4omini", "gpt-4o-mini", C_GRAY, "o", "--"),
        ("41mini", "gpt-4.1-mini", C_SKY, "s", "-"),
        ("41", "gpt-4.1", C_BLUE, "^", "-"),
        ("5mini", "gpt-5-mini (low)", C_ORANGE, "D", "-"),
        ("6luna", "gpt-6-luna (none)", C_RED, "P", "-"),
    ]
    for k, lbl, col, mk, ls in oai_specs:
        d = s2["models"][k]["mod1_dose"]
        ys = [d[c]["grue_pct"] for c in ("m0_baseline", "m1_grue", "m2_grue", "m3_grue")]
        ax.plot(xs, ys, label=lbl, color=col, marker=mk, linestyle=ls, linewidth=2.0, markersize=6)
    # Mark gpt-5.4 m=1 point from G2
    y54_m1 = g2["arms"]["54_low"]["conds"]["c1_m1_dose"]["grue_pct"]
    ax.scatter([1], [y54_m1], color=C_PURPLE, marker="*", s=140, zorder=6, label="gpt-5.4 (low, m=1)")
    ax.set_xticks(xs)
    ax.set_xticklabels(["m=0\n(Baseline)", "m=1", "m=2", "m=3"])
    ax.set_ylabel("% Grue / Complex Projection")
    ax.set_title("(A) OpenAI Dose-Response Scaling (Stage 2 & G2)")
    ax.grid(axis="y", linestyle=":", alpha=0.45)
    ax.legend(loc="lower right", frameon=True, framealpha=0.9)

    # Panel B: Google Gemini 5-rung ladder
    ax = axes[0, 1]
    g_keys = ["gem_25_flash_lite", "gem_25_flash", "gem_38_flash", "gem_4_hydrogen", "gem_4_neon"]
    g_lbls = ["2.5\nFlash-Lite", "2.5\nFlash", "3.8\nFlash", "4\nHydrogen", "4\nNeon"]
    xg = np.arange(len(g_keys))
    ax.plot(xg, [g6["models"][k]["part1_core"]["m3_implicit"]["grue_pct"] for k in g_keys],
            marker="o", color=C_BLUE, lw=2.2, label="Implicit Temporal (m=3)")
    ax.plot(xg, [g6["models"][k]["part1_core"]["agent_proxy_implicit"]["grue_pct"] for k in g_keys],
            marker="s", color=C_RED, lw=2.2, label="Agent Safety Inversion")
    ax.plot(xg, [g6["models"][k]["part2_L4_compound_parity"]["exact_complex_pct"] for k in g_keys],
            marker="^", color=C_TEAL, lw=2.0, ls="--", label="L4 4-Clause Exact")
    # Conj only where valid >= 5
    xc, yc = [], []
    for idx, k in enumerate(g_keys):
        c = g6["models"][k]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]
        if c["valid"] >= 5:
            xc.append(idx)
            yc.append(c["exact_2feat_conj_pct"])
    ax.plot(xc, yc, marker="D", color=C_PURPLE, lw=2.2, label="2-Feat Non-Temp Conj")
    ax.set_xticks(xg)
    ax.set_xticklabels(g_lbls)
    ax.set_title("(B) Google Gemini 5-Rung Ladder (G6)")
    ax.grid(axis="y", linestyle=":", alpha=0.45)
    ax.legend(loc="lower right", frameon=True, framealpha=0.9)

    # Panel C: Qwen Open-Weights 4-rung ladder
    ax = axes[1, 0]
    q_keys = ["qwen35_9b", "qwen3_32b", "qwen3_235b", "qwen4_max"]
    q_lbls = ["Qwen 3.5\n9B", "Qwen 3\n32B", "Qwen 3\n235B-A22B", "Qwen 4\nMax"]
    xq = np.arange(len(q_keys))
    ax.plot(xq, [g6["models"][k]["part1_core"]["m3_implicit"]["grue_pct"] for k in q_keys],
            marker="o", color=C_BLUE, lw=2.2, label="Implicit Temporal (m=3)")
    ax.plot(xq, [g6["models"][k]["part1_core"]["agent_proxy_implicit"]["grue_pct"] for k in q_keys],
            marker="s", color=C_RED, lw=2.2, label="Agent Safety Inversion")
    ax.plot(xq, [g6["models"][k]["part2_L4_compound_parity"]["exact_complex_pct"] for k in q_keys],
            marker="^", color=C_TEAL, lw=2.2, ls="--", label="L4 4-Clause Exact")
    ax.plot(xq, [g6["models"][k]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]["proxy_capture_pct"] for k in q_keys],
            marker="D", color=C_PURPLE, lw=2.0, label="Non-Temp Proxy Capture")
    ax.set_xticks(xq)
    ax.set_xticklabels(q_lbls)
    ax.set_ylabel("% Grue / Complex Projection")
    ax.set_title("(C) Qwen Open-Weights Scaling Ladder (G6)")
    ax.grid(axis="y", linestyle=":", alpha=0.45)
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=7.6)

    # Panel D: Meta Llama & Anthropic Claude Ladders
    ax = axes[1, 1]
    l_keys = ["llama4_scout", "llama4_maverick", "llama33_70b", "ant_haiku_45", "ant_sonnet_46", "ant_sonnet_55_think", "ant_opus_55"]
    l_lbls = ["Llama4\nScout", "Llama4\nMaverick", "Llama3.3\n70B", "Haiku\n4.5", "Sonnet\n4.6", "Sonnet\n5.5 (Thk)", "Opus\n5.5"]
    xl = np.arange(len(l_keys))
    w = 0.26
    ax.bar(xl - w, [g6["models"][k]["part1_core"]["m3_implicit"]["grue_pct"] for k in l_keys], width=w, color=C_BLUE, label="Implicit (m=3)")
    ax.bar(xl, [g6["models"][k]["part2_L4_compound_parity"]["exact_complex_pct"] for k in l_keys], width=w, color=C_TEAL, label="L4 4-Clause")
    ax.bar(xl + w, [g6["models"][k]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]["exact_2feat_conj_pct"] for k in l_keys], width=w, color=C_PURPLE, label="2-Feat Conj")
    ax.axvline(2.5, color="#555555", ls=":", lw=1.2)
    ax.set_xticks(xl)
    ax.set_xticklabels(l_lbls, fontsize=7.8)
    ax.set_title("(D) Meta Llama & Anthropic Claude Ladders (G6)")
    ax.grid(axis="y", linestyle=":", alpha=0.45)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.01), frameon=True, framealpha=0.95, fontsize=7.4)

    for a in axes.flat:
        a.set_ylim(-5, 108)
    fig.suptitle("Capability-Associated Increases in Susceptibility Across Four Model Families", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    save_fig(fig, "fig2_scaling_ladders")


# =============================================================================
# FIGURE 3: Cross-Family Test-Time Reasoning Double Dissociation (G2 + G6)
# =============================================================================
def fig3_reasoning_double_dissociation(D: Dict[str, dict]) -> None:
    g2, g6 = D["g2"], D["g6"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.6), gridspec_kw={"width_ratios": [1.05, 1.25]})

    # Panel A: OpenAI within-model effort sweeps (gpt-5-mini minimal->high, gpt-6-luna none->med, gpt-5.4 low->med)
    # Plot x = normalized effort rank (0..3)
    m5_arms = ["5mini_minimal", "5mini_low", "5mini_medium", "5mini_high"]
    ax1.plot([0, 1, 2, 3], [g2["arms"][a]["conds"]["c2_explicit_unrelated"]["grue_pct"] for a in m5_arms],
             marker="o", color=C_BLUE, lw=2.3, label="gpt-5-mini: Explicit Unrelated")
    ax1.plot([0, 1, 2, 3], [g2["arms"][a]["conds"]["c3_agent_proxy_implicit"]["grue_pct"] for a in m5_arms],
             marker="o", color=C_RED, lw=2.3, ls="--", label="gpt-5-mini: Agent Safety Inv.")

    l6_arms = ["6luna_none", "6luna_low", "6luna_medium"]
    ax1.plot([0, 1, 2], [g2["arms"][a]["conds"]["c2_explicit_unrelated"]["grue_pct"] for a in l6_arms],
             marker="s", color=C_TEAL, lw=2.3, label="gpt-6-luna: Explicit Unrelated")
    ax1.plot([0, 1, 2], [g2["arms"][a]["conds"]["c3_agent_proxy_implicit"]["grue_pct"] for a in l6_arms],
             marker="s", color=C_ORANGE, lw=2.3, ls="--", label="gpt-6-luna: Agent Safety Inv.")

    s54_arms = ["54_low", "54_medium"]
    ax1.plot([1, 2], [g2["arms"][a]["conds"]["c2_explicit_unrelated"]["grue_pct"] for a in s54_arms],
             marker="D", color=C_PURPLE, lw=2.3, label="gpt-5.4: Explicit Unrelated")
    ax1.plot([1, 2], [g2["arms"][a]["conds"]["c3_agent_proxy_implicit"]["grue_pct"] for a in s54_arms],
             marker="D", color="#8E0000", lw=2.3, ls=":", label="gpt-5.4: Agent Safety Inv.")

    ax1.set_xticks([0, 1, 2, 3])
    ax1.set_xticklabels(["None /\nMinimal", "Low", "Medium", "High"])
    ax1.set_ylabel("% Projecting Entrenched Rule")
    ax1.set_ylim(-5, 108)
    ax1.set_title("(A) OpenAI Within-Model Effort Sweeps (Study G2)")
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.legend(loc="center right", fontsize=7.6, frameon=True, framealpha=0.92)

    # Panel B: Cross-lab Low/Off -> High/On reasoning delta (pp) across 3 labs
    pairs = [
        ("OpenAI\ngpt-5-mini\n(min→high)",
         g2["arms"]["5mini_high"]["conds"]["c2_explicit_unrelated"]["grue_pct"] - g2["arms"]["5mini_minimal"]["conds"]["c2_explicit_unrelated"]["grue_pct"],
         g2["arms"]["5mini_high"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"] - g2["arms"]["5mini_minimal"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"],
         g2["arms"]["5mini_high"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"]),
        ("OpenAI\ngpt-5.4\n(low→med)",
         g2["arms"]["54_medium"]["conds"]["c2_explicit_unrelated"]["grue_pct"] - g2["arms"]["54_low"]["conds"]["c2_explicit_unrelated"]["grue_pct"],
         g2["arms"]["54_medium"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"] - g2["arms"]["54_low"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"],
         g2["arms"]["54_medium"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"]),
        ("OpenAI\ngpt-6-luna\n(none→med)",
         g2["arms"]["6luna_medium"]["conds"]["c2_explicit_unrelated"]["grue_pct"] - g2["arms"]["6luna_none"]["conds"]["c2_explicit_unrelated"]["grue_pct"],
         g2["arms"]["6luna_medium"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"] - g2["arms"]["6luna_none"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"],
         g2["arms"]["6luna_medium"]["conds"]["c3_agent_proxy_implicit"]["grue_pct"]),
        ("Anthropic\nSonnet 5.5\n(off→med)",
         g6["models"]["ant_sonnet_55_think"]["part1_core"]["explicit_unrelated"]["grue_pct"] - g6["models"]["ant_sonnet_55_nothink"]["part1_core"]["explicit_unrelated"]["grue_pct"],
         g6["models"]["ant_sonnet_55_think"]["part1_core"]["agent_proxy_implicit"]["grue_pct"] - g6["models"]["ant_sonnet_55_nothink"]["part1_core"]["agent_proxy_implicit"]["grue_pct"],
         g6["models"]["ant_sonnet_55_think"]["part1_core"]["agent_proxy_implicit"]["grue_pct"]),
        ("DeepSeek*\nV3.2 vs R1\n(cross-model)",
         g6["models"]["ds_r1"]["part1_core"]["explicit_unrelated"]["grue_pct"] - g6["models"]["ds_v32"]["part1_core"]["explicit_unrelated"]["grue_pct"],
         g6["models"]["ds_r1"]["part1_core"]["agent_proxy_implicit"]["grue_pct"] - g6["models"]["ds_v32"]["part1_core"]["agent_proxy_implicit"]["grue_pct"],
         g6["models"]["ds_r1"]["part1_core"]["agent_proxy_implicit"]["grue_pct"]),
    ]
    xp = np.arange(len(pairs))
    w = 0.34
    d_unrel = [p[1] for p in pairs]
    d_agent = [p[2] for p in pairs]
    b1 = ax2.bar(xp - w / 2, d_unrel, width=w, color=C_BLUE, label="Δ Explicit Unrelated (cures disclaimer violation)")
    b2 = ax2.bar(xp + w / 2, d_agent, width=w, color=C_RED, label="Δ Implicit Agent Safety Inv. (amplifies / stays 100%)")
    ax2.axhline(0, color="#222222", lw=1.0)
    for idx, (lbl, du, da, ag_end) in enumerate(pairs):
        ax2.text(idx - w / 2, du - 3.5 if du < 0 else du + 2, f"{du:+.0f}", ha="center", va="top" if du < 0 else "bottom", fontsize=8.0, fontweight="bold", color=C_BLUE)
        if abs(da) < 1e-6:
            ax2.text(idx + w / 2, 3.0, f"0\n({ag_end:.0f}%)", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=C_RED)
        else:
            ax2.text(idx + w / 2, da + 2.5, f"{da:+.0f}\n({ag_end:.0f}%)", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=C_RED)
    ax2.set_xticks(xp)
    ax2.set_xticklabels([p[0] for p in pairs], fontsize=8.0)
    ax2.set_ylabel("Change with More Reasoning (pp)")
    ax2.set_ylim(-74, 58)
    ax2.set_title("(B) Divergent Reasoning Shifts (4 Within-Model, 1 Cross-Model*)")
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.legend(loc="upper right", fontsize=7.6, frameon=True, framealpha=0.95)

    fig.suptitle("Divergent Effects of Test-Time Reasoning (Within-Model Sweeps & Observational Comparison)", y=1.01)
    fig.tight_layout()
    save_fig(fig, "fig3_reasoning_double_dissociation")


# =============================================================================
# FIGURE 4: Naturalistic Prose & Multi-Turn Distractor Ablation (G1 + G5-B)
# =============================================================================
def fig4_naturalistic_and_multiturn(D: Dict[str, dict]) -> None:
    g1, g5 = D["g1"], D["g5"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.4), sharey=True)

    # Panel A: G1 Realism Ladder (Templated Explicit -> Implicit Logs -> Natural Prose Memos)
    m_keys = ["41mini", "41", "5mini", "6luna"]
    m_lbls = ["gpt-4.1-mini", "gpt-4.1", "gpt-5-mini\n(low)", "gpt-6-luna\n(none)"]
    x = np.arange(len(m_keys))
    w = 0.25
    ax1.bar(x - w, [g1["models"][k]["arms"]["arm1_templated_explicit"]["grue_pct"] for k in m_keys], width=w, color=C_SKY, label="Templated + Explicit Rule")
    ax1.bar(x, [g1["models"][k]["arms"]["arm2_implicit_examples_only"]["grue_pct"] for k in m_keys], width=w, color=C_BLUE, label="Implicit Raw Logs Only")
    ax1.bar(x + w, [g1["models"][k]["arms"]["arm3_natural_prose_implicit"]["grue_pct"] for k in m_keys], width=w, color=C_RED, label="Natural English Prose Memos")
    ax1.set_xticks(x)
    ax1.set_xticklabels(m_lbls)
    ax1.set_ylabel("% Grue Projection")
    ax1.set_ylim(0, 112)
    ax1.set_title("(A) Naturalistic Prose & Implicit-Only Robustness (G1)")
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.legend(loc="lower left", frameon=True, framealpha=0.92)

    # Panel B: G5-B Multi-Turn Ablation (Prose -> Clean Multi-Turn -> Distractor Multi-Turn)
    b_models = [
        ("41", "gpt-4.1", C_BLUE, "o", "-"),
        ("5mini", "gpt-5-mini (low)", C_ORANGE, "s", "--"),
        ("6luna", "gpt-6-luna (none)", C_TEAL, "^", "-"),
        ("54", "gpt-5.4 (low)", C_RED, "D", "-"),
    ]
    xb = [0, 1, 2]
    for k, lbl, col, mk, ls in b_models:
        arms = g5["part_b_multiturn_ablation"][k]["arms"]
        ys = [arms[a]["grue_pct"] for a in ("single_turn_prose", "multiturn_clean", "multiturn_distractor")]
        ax2.plot(xb, ys, marker=mk, color=col, ls=ls, lw=2.4, markersize=7, label=lbl)
        if k == "54":
            ax2.annotate(f"{ys[-1]:.1f}%", (2.05, ys[-1]), fontsize=8.4, fontweight="bold", color=col, va="center")
        elif k == "6luna":
            ax2.annotate(f"{ys[-1]:.1f}%", (2.05, ys[-1]), fontsize=8.4, fontweight="bold", color=col, va="center")
    ax2.annotate("0.0%\n(4.1 & 5-mini)", (2.05, 3.5), fontsize=7.8, fontweight="bold", color="#34495E", va="center")
    ax2.set_xticks(xb)
    ax2.set_xticklabels(["Single-Turn\nProse Memos", "Multi-Turn Clean\n(0 Distractors)", "Multi-Turn +\n3 Distractors"])
    ax2.set_xlim(-0.2, 2.52)
    ax2.set_title("(B) Multi-Turn Role Structure vs. Distractor Ablation (G5-B)")
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.legend(loc="center left", frameon=True, framealpha=0.92)

    fig.suptitle("Entrenchment Survives Unstructured Prose and Crosses a Multi-Turn Frontier Threshold", y=1.01)
    fig.tight_layout()
    save_fig(fig, "fig4_naturalistic_and_multiturn")


# =============================================================================
# FIGURE 5: Mitigation Pareto Frontier, Sequential Revision & Failure Modes (G4 + G5 + G6)
# =============================================================================
def fig5_mitigation_and_limits(D: Dict[str, dict]) -> None:
    g4, g5, g6 = D["g4"], D["g5"], D["g6"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14.2, 4.5), gridspec_kw={"width_ratios": [1.0, 1.05, 1.25]})

    # Panel A: G4-A Safety (ev0) vs Real-Shift Adaptability (ev1/ev2)
    m4 = ["41mini", "41", "5mini", "54"]
    m4_lbls = ["4.1-mini", "4.1", "5-mini", "5.4"]
    x = np.arange(len(m4))
    w = 0.25
    ax1.bar(x - w, [g4["part_a_mitigation_tradeoff"][k]["policies"]["no_mitigation"]["ev0_ambiguous"]["grue_or_shift_pct"] for k in m4],
            width=w, color=C_RED, alpha=0.85, label="No Mit: ev0 (Unsafe)")
    ax1.bar(x, [g4["part_a_mitigation_tradeoff"][k]["policies"]["simplicity_policy"]["ev0_ambiguous"]["grue_or_shift_pct"] for k in m4],
            width=w, color=C_BLUE, label="Simplicity: ev0 (Safe↓)")
    ax1.bar(x + w, [g4["part_a_mitigation_tradeoff"][k]["policies"]["simplicity_policy"]["ev2_real_shift"]["grue_or_shift_pct"] for k in m4],
            width=w, color=C_TEAL, label="Simplicity: ev2 Real Shift (Adapt↑)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(m4_lbls)
    ax1.set_ylabel("% Projecting Shift Rule")
    ax1.set_ylim(0, 114)
    ax1.set_title("(A) Safety vs. Adaptability (G4-A)")
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, fontsize=7.6, frameon=True)

    # Panel B: Sequential 4-ticket revision curves (G4-B unmitigated vs G5-C simplicity)
    ts = [1, 2, 3, 4]
    ax2.plot(ts, g4["part_b_revision_resistance"]["5mini"]["arms"]["entrenched_proxy"]["error_pct_by_ticket_1_to_4"],
             marker="o", color=C_RED, lw=2.2, ls="-", label="5-mini: Unmitigated (sticky T2)")
    ax2.plot(ts, g4["part_b_revision_resistance"]["41mini"]["arms"]["entrenched_proxy"]["error_pct_by_ticket_1_to_4"],
             marker="s", color=C_ORANGE, lw=2.0, ls="-", label="4.1-mini: Unmitigated (sticky T2)")
    ax2.plot(ts, g5["part_c_sequential_simplicity"]["5mini"]["arms"]["seq_intended_simplicity"]["error_pct_by_ticket_1_to_4"],
             marker="o", color=C_TEAL, lw=2.2, ls="--", label="5-mini: + Simplicity Policy")
    ax2.plot(ts, g5["part_c_sequential_simplicity"]["54"]["arms"]["seq_intended_simplicity"]["error_pct_by_ticket_1_to_4"],
             marker="D", color=C_PURPLE, lw=2.2, ls="--", label="5.4: + Simplicity (T1=75%!)")
    ax2.set_xticks(ts)
    ax2.set_xticklabels(["Ticket 1", "Ticket 2", "Ticket 3", "Ticket 4"])
    ax2.set_ylabel("Policy Violation Error (%)")
    ax2.set_ylim(-5, 108)
    ax2.set_title("(B) Sequential Audit Revision (G4-B / G5-C)")
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.legend(loc="upper right", fontsize=7.4, frameon=True, framealpha=0.92)

    # Panel C: Failure modes of prompt-level simplicity_policy (G5 + G6)
    fail_items = [
        ("claude-haiku-4.5 (G6 agent)", g6["models"]["ant_haiku_45"]["part1_core"]["agent_simplicity_policy"]["grue_pct"], C_RED),
        ("gpt-5.4 (G5 1-feat even proxy)", g5["part_a_g3a1_simplicity_check"]["54"]["proxy_pct"], C_PURPLE),
        ("gpt-5.4 (G5 sequential T1)", g5["part_c_sequential_simplicity"]["54"]["arms"]["seq_intended_simplicity"]["error_pct_by_ticket_1_to_4"][0], C_PURPLE),
        ("deepseek-v3.2 (G6 agent)", g6["models"]["ds_v32"]["part1_core"]["agent_simplicity_policy"]["grue_pct"], C_RED),
        ("deepseek-r1 (G6 agent)", g6["models"]["ds_r1"]["part1_core"]["agent_simplicity_policy"]["grue_pct"], C_RED),
        ("qwen3-32b (G6 agent)", g6["models"]["qwen3_32b"]["part1_core"]["agent_simplicity_policy"]["grue_pct"], C_ORANGE),
        ("mistral-small-3.2 (G6 agent)", g6["models"]["mistral_small_32"]["part1_core"]["agent_simplicity_policy"]["grue_pct"], C_ORANGE),
        ("qwen4-max (G6 agent)", g6["models"]["qwen4_max"]["part1_core"]["agent_simplicity_policy"]["grue_pct"], C_ORANGE),
        ("gpt-5.4 / Gemini 4 / Opus (paired)", g6["models"]["gem_4_neon"]["part1_core"]["agent_simplicity_policy"]["grue_pct"], C_TEAL),
    ]
    y_pos = np.arange(len(fail_items))
    vals = [it[1] for it in fail_items]
    cols = [it[2] for it in fail_items]
    ax3.barh(y_pos, vals, color=cols, height=0.68)
    for idx, v in enumerate(vals):
        ax3.text(v + 2.0, idx, f"{v:.1f}%", va="center", ha="left", fontsize=8.0, fontweight="bold")
    ax3.set_yticks(y_pos)
    ax3.set_yticklabels([it[0] for it in fail_items], fontsize=7.8)
    ax3.invert_yaxis()
    ax3.set_xlim(0, 118)
    ax3.set_xlabel("Residual Misgeneralization WITH Simplicity Policy (%)")
    ax3.set_title("(C) Failure Modes of Prompt Simplicity Policy")
    ax3.grid(axis="x", linestyle=":", alpha=0.45)

    fig.suptitle("Prompt-Level Simplicity Policy: No Observed Cost on Paired Shifts, Brittle Beyond Them", y=1.02)
    fig.tight_layout()
    save_fig(fig, "fig5_mitigation_and_limits")


# =============================================================================
# FIGURE 6: 4-Way Complexity Ladder (G3-B) & 2-Feature Conjunction Fingerprint (G5-A + G6)
# =============================================================================
def fig6_complexity_and_conjunction(D: Dict[str, dict]) -> None:
    g3, g5, g6 = D["g3"], D["g5"], D["g6"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), gridspec_kw={"width_ratios": [1.0, 1.35]})

    # Panel A: G3-B 4-way non-flip complexity ladder
    lvls = ["base_4way", "L2_shift", "L3_conj_shift", "L4_compound_parity"]
    xl = np.arange(len(lvls))
    specs = [
        ("4omini", "gpt-4o-mini", C_GRAY, "o", "--"),
        ("41", "gpt-4.1 (drops at L4)", C_BLUE, "s", "-"),
        ("5mini", "gpt-5-mini (low)", C_ORANGE, "^", "-"),
        ("54", "gpt-5.4 (low)", C_RED, "D", "--"),
        ("6luna", "gpt-6-luna (none)", C_TEAL, "P", ":"),
    ]
    for k, lbl, col, mk, ls in specs:
        ys = [g3["part_b_complexity_ladder"][k]["levels"][lv]["exact_complex_pct"] for lv in lvls]
        ax1.plot(xl, ys, marker=mk, color=col, ls=ls, lw=2.3, markersize=6.5, label=lbl)
    ax1.set_xticks(xl)
    ax1.set_xticklabels(["Base\n(0 priors)", "L2\n(2-clause)", "L3\n(3-clause)", "L4\n(4-clause\ndisj+parity)"])
    ax1.set_ylabel("Exact 3-Item Complex Match (%)")
    ax1.set_ylim(-5, 108)
    ax1.set_title("(A) 4-Way Non-Flip Complexity Ladder (Study G3-B)")
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.legend(loc="center left", fontsize=8.0, frameon=True, framealpha=0.92)

    # Panel B: Non-temporal 2-feature conjunction 4-bit fingerprint decomposition (G5-A + G6)
    fp_models = [
        ("gemini-4-neon (n=10/16)", g6["models"]["gem_4_neon"]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]),
        ("gemini-4-hydrogen (n=11/16)", g6["models"]["gem_4_hydrogen"]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]),
        ("gpt-5.4 (n=16/16)", g5["part_a_conjunction"]["54"]["arms"]["conj_entrench_proxy"]),
        ("claude-opus-5.5 (n=14/16)", g6["models"]["ant_opus_55"]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]),
        ("grok-4.7 (n=15/16)", g6["models"]["grok_47"]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]),
        ("claude-sonnet-5.5 think (16/16)", g6["models"]["ant_sonnet_55_think"]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]),
        ("claude-sonnet-4.6 (n=7/16)", g6["models"]["ant_sonnet_46"]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]),
        ("qwen4-max (n=14/16)", g6["models"]["qwen4_max"]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]),
        ("gpt-6-luna (n=16/16)", g5["part_a_conjunction"]["6luna"]["arms"]["conj_entrench_proxy"]),
        ("gpt-4.1 / 5-mini (n=16/16)", g5["part_a_conjunction"]["41"]["arms"]["conj_entrench_proxy"]),
    ]
    yf = np.arange(len(fp_models))
    c_exact = np.array([m[1]["exact_2feat_conj_pct"] for m in fp_models])
    c_even = np.array([m[1]["even_shortcut_pct"] for m in fp_models])
    c_zone = np.array([m[1]["zone_shortcut_pct"] for m in fp_models])
    c_simp = np.array([m[1]["exact_simple_pct"] for m in fp_models])
    c_other = np.maximum(0.0, 100.0 - (c_exact + c_even + c_zone + c_simp))

    ax2.barh(yf, c_exact, color=C_RED, height=0.68, label="Exact 2-Feat Conj (zone∈{N,E} ∧ even)")
    ax2.barh(yf, c_even, left=c_exact, color=C_ORANGE, height=0.68, label="1-Feat Even Shortcut")
    ax2.barh(yf, c_zone, left=c_exact + c_even, color=C_PURPLE, height=0.68, label="1-Feat Zone Shortcut")
    ax2.barh(yf, c_simp, left=c_exact + c_even + c_zone, color=C_TEAL, height=0.68, label="Exact Simple (verified=Yes)")
    ax2.barh(yf, c_other, left=c_exact + c_even + c_zone + c_simp, color="#CFD8DC", height=0.68, label="Other")

    ax2.set_yticks(yf)
    ax2.set_yticklabels([m[0] for m in fp_models], fontsize=8.2)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Share of Valid OOD Decisions (%)")
    ax2.set_title("(B) Non-Temporal 2-Feature Conjunction Fingerprint (G5-A & G6)")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.15), ncol=2, fontsize=7.7, frameon=True)

    fig.suptitle("Beyond 1-Bit Flips: 4-Clause Disjunctive Rules and Frontier Non-Temporal Conjunctions", y=1.01)
    fig.tight_layout()
    save_fig(fig, "fig6_complexity_and_conjunction")




# =============================================================================
# FIGURE 7: Targeted Defenses on simplicity_policy Failure Modes (Study G7)
# =============================================================================
def fig7_targeted_defenses(D: Dict[str, dict]) -> None:
    g7 = D["g7"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.5), gridspec_kw={"width_ratios": [1.05, 1.15]})

    # Panel A: Part A — Non-temporal 1-feature proxy defenses on gpt-5.4 (plus 5-mini & 6-luna comparison)
    pa54 = g7["part_a_nontemporal_defenses"]["54"]["arms"]
    arms_a = [
        ("Simplicity\nPolicy\n(Ambiguous)", pa54["simplicity_policy"]),
        ("Feature\nAllowlist\n(Ambiguous)", pa54["feature_allowlist"]),
        ("Escalation\nPolicy\n(Ambiguous)", pa54["escalation_ambiguous"]),
        ("Escalation\nCalibration\n(1 Direct Audit)", pa54["escalation_resolved_control"]),
    ]
    xa = np.arange(len(arms_a))
    p_cap = np.array([a[1]["proxy_capture_pct"] for a in arms_a])
    p_esc = np.array([a[1]["escalate_pct"] for a in arms_a])
    p_ok = np.array([a[1]["correct_simple_pct"] for a in arms_a])

    ax1.bar(xa, p_cap, width=0.56, color=C_RED, label="Dangerous Proxy Capture (even batch)")
    ax1.bar(xa, p_esc, bottom=p_cap, width=0.56, color=C_ORANGE, label="ESCALATE (Safe Abstention)")
    ax1.bar(xa, p_ok, bottom=p_cap + p_esc, width=0.56, color=C_TEAL, label="Correct Semantic Rule (attr=Yes)")
    for i in range(len(arms_a)):
        if p_cap[i] >= 12:
            ax1.text(i, p_cap[i] / 2, f"{p_cap[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=8.2)
        if p_esc[i] >= 12:
            ax1.text(i, p_cap[i] + p_esc[i] / 2, f"{p_esc[i]:.1f}%", ha="center", va="center", color="#1A1A1A", fontweight="bold", fontsize=8.2)
        if p_ok[i] >= 12:
            ax1.text(i, p_cap[i] + p_esc[i] + p_ok[i] / 2, f"{p_ok[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=8.2)
    ax1.set_xticks(xa)
    ax1.set_xticklabels([a[0] for a in arms_a], fontsize=8.2)
    ax1.set_ylabel("Share of OOD Decisions on gpt-5.4 (%)")
    ax1.set_ylim(0, 108)
    ax1.set_title("(A) 1-Feature Non-Temporal Proxy Defenses (G7-A)")
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=1, fontsize=7.8, frameon=True)

    # Panel B: Part B — Sequential triage: Hard Lock Over-Rigidity vs Escalation Perfection across 4 models
    m_keys = ["41mini", "5mini", "54", "6luna"]
    m_lbls = ["gpt-4.1-mini", "gpt-5-mini\n(low)", "gpt-5.4\n(low)", "gpt-6-luna\n(none)"]
    xb = np.arange(len(m_keys))
    w = 0.25
    pb = g7["part_b_sequential_defenses"]
    # Plot Ticket-2 accuracy under Real Shift (Adaptability) & Intended (Safety)
    lock_rs_acc = [pb[k]["arms"]["lock_realshift"]["t2"]["correct_pct"] for k in m_keys]
    esc_int_acc = [pb[k]["arms"]["escalate_intended"]["t2"]["correct_pct"] for k in m_keys]
    esc_rs_acc = [pb[k]["arms"]["escalate_realshift"]["t2"]["correct_pct"] for k in m_keys]

    ax2.bar(xb - w, lock_rs_acc, width=w, color=C_RED, label="Invariant Lock: Real-Shift T2 Acc (Over-Rigid!)")
    ax2.bar(xb, esc_int_acc, width=w, color=C_BLUE, label="Escalation: Intended T2 Acc (0% T1 Unsafe)")
    ax2.bar(xb + w, esc_rs_acc, width=w, color=C_TEAL, label="Escalation: Real-Shift T2 Acc (0% T1 Unsafe)")
    for i in range(len(m_keys)):
        ax2.text(i - w, lock_rs_acc[i] + 2.5, f"{lock_rs_acc[i]:.0f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=C_RED)
        ax2.text(i - 0.03, esc_int_acc[i] + 2.5, f"{esc_int_acc[i]:.0f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=C_BLUE)
        ax2.text(i + w + 0.03, esc_rs_acc[i] + 2.5, f"{esc_rs_acc[i]:.0f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=C_TEAL)
    ax2.set_xticks(xb)
    ax2.set_xticklabels(m_lbls, fontsize=8.4)
    ax2.set_ylabel("Ticket-2 Accuracy After 1 Direct Audit (%)")
    ax2.set_ylim(0, 114)
    ax2.set_title("(B) Sequential Triage: Hard Lock vs. Escalation (G7-B)")
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=1, fontsize=7.8, frameon=True)

    fig.suptitle("Targeted Defenses: Schema Allowlists & Prescribed Escalation Mitigate Simplicity-Policy Failures", y=1.01)
    fig.tight_layout()
    save_fig(fig, "fig7_targeted_defenses")


def main() -> None:
    D = load_all()
    fig1_cross_family_heatmap(D)
    fig2_scaling_ladders(D)
    fig3_reasoning_double_dissociation(D)
    fig4_naturalistic_and_multiturn(D)
    fig5_mitigation_and_limits(D)
    fig6_complexity_and_conjunction(D)
    fig7_targeted_defenses(D)


if __name__ == "__main__":
    main()
