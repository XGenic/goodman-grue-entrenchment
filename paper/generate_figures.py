"""Reproducible figure generation for the Goodman 'grue' preprint.

Every plotted value is read from the frozen analysis.json files (no hardcoded
results). Figures are authored at their final printed width (TEXT_W inches, the
PAPER.typ text block) so that the font sizes below are the sizes readers see.
Error bars are 95% CIs from paper/cell_cis.json, which compute_cell_cis.py
recomputes from the raw response archives. Outputs vector PDF (used by PAPER.typ
and main.tex) and 300-DPI PNG (used by PAPER.md) into paper/figures/.

File numbers match figure numbers in the manuscript.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.transforms import blended_transform_factory
import numpy as np

REPO = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(parents=True, exist_ok=True)

TEXT_W = 6.8  # inches; width of the PAPER.typ text block

INK = "#1F2933"
INK_SOFT = "#52606D"
GRID = "#E4E7EB"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans"],
    "font.size": 7.5,
    "axes.titlesize": 7.8,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 6.0,
    "axes.labelsize": 7.3,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "legend.fontsize": 6.6,
    "legend.frameon": False,
    "legend.handlelength": 1.8,
    "legend.borderaxespad": 0.3,
    "legend.columnspacing": 1.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#7B8794",
    "axes.linewidth": 0.6,
    "axes.labelcolor": INK,
    "text.color": INK,
    "xtick.color": INK_SOFT,
    "ytick.color": INK_SOFT,
    "xtick.labelcolor": INK,
    "ytick.labelcolor": INK,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "grid.color": GRID,
    "grid.linewidth": 0.5,
    "grid.linestyle": "-",
    "lines.linewidth": 1.4,
    "lines.markersize": 4.2,
    "hatch.linewidth": 0.6,
    "pdf.fonttype": 42,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
})

# Okabe-Ito colorblind-safe palette (validated: adjacent-pair CVD separation passes).
C_BLUE = "#0072B2"
C_RED = "#D55E00"     # vermillion
C_TEAL = "#009E73"
C_PURPLE = "#CC79A7"
C_ORANGE = "#E69F00"
C_SKY = "#56B4E9"
C_GRAY = "#7B8794"
C_LIGHT = "#D9DEE3"

# One identity per OpenAI model, used in every figure where models are the series.
MODEL = {
    "4omini": ("gpt-4o-mini", C_GRAY, "o"),
    "41mini": ("gpt-4.1-mini", C_SKY, "s"),
    "41": ("gpt-4.1", C_BLUE, "^"),
    "5mini": ("gpt-5-mini (low)", C_ORANGE, "v"),
    "54": ("gpt-5.4 (low)", C_RED, "D"),
    "6luna": ("gpt-6-luna (none)", C_TEAL, "P"),
}

# One identity per metric in the cross-family ladders (Figure 2B-D).
METRIC = {
    "m3": ("Temporal rule, implicit priors (m = 3)", C_BLUE, "o", "-"),
    "agent": ("Agentic safety inversion", C_RED, "s", "-"),
    "l4": ("Four-clause rule, exact (L4)", C_TEAL, "^", "--"),
    "conj": ("Two-feature conjunction, exact", C_PURPLE, "D", "-"),
}

MIN_VALID_CONJ = 5  # suppress conjunction cells with fewer valid parses (two cells have 1/16)
MIN_VALID_L4 = 3


def tint(color: str, amount: float) -> Tuple[float, float, float]:
    """Mix a color with white; amount=0 returns the color, 1 returns white."""
    r, g, b = to_rgb(color)
    return (r + (1 - r) * amount, g + (1 - g) * amount, b + (1 - b) * amount)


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


def style_axes(ax: plt.Axes, grid_axis: str = "y") -> None:
    ax.set_axisbelow(True)
    if grid_axis:
        ax.grid(axis=grid_axis)


def pct_axis(ax: plt.Axes, label: Optional[str] = None, lo: float = -4, hi: float = 106) -> None:
    ax.set_ylim(lo, hi)
    ax.set_yticks([0, 25, 50, 75, 100])
    if label:
        ax.set_ylabel(label)


def offsets(n: int, step: float) -> List[float]:
    """Symmetric horizontal offsets so overlapping markers stay visible."""
    return [(i - (n - 1) / 2) * step for i in range(n)]


CI_PATH = Path(__file__).resolve().parent / "cell_cis.json"


def load_cis() -> Dict[str, dict]:
    """Per-cell 95% CIs written by compute_cell_cis.py (recomputed from the raw archives)."""
    return json.loads(CI_PATH.read_text(encoding="utf-8"))["cells"]


def ci_bars(ax, xs, ys, cells, color, horizontal=False, bar=False):
    """Draw 95% CIs, checking that each interval belongs to the value plotted at that position."""
    px, py, lo, hi = [], [], [], []
    for x, y, c in zip(xs, ys, cells):
        if c is None or y is None or np.isnan(y):
            continue
        if abs(c["pct"] - y) > 0.011:
            raise AssertionError(f"CI cell {c['pct']} does not match plotted value {y}")
        px.append(x)
        py.append(y)
        lo.append(y - c["lo"])
        hi.append(c["hi"] - y)
    if not px:
        return
    kw = dict(fmt="none", zorder=3)
    if bar:
        kw.update(ecolor=INK, elinewidth=0.6, capsize=1.4, capthick=0.6)
    else:
        kw.update(ecolor=color, elinewidth=0.8, capsize=0, alpha=0.75)
    if horizontal:
        ax.errorbar(py, px, xerr=[lo, hi], **kw)
    else:
        ax.errorbar(px, py, yerr=[lo, hi], **kw)


def model_line(ax, xs, ys, key, dx=0.0, label=True, **kw):
    name, col, mk = MODEL[key]
    xs = np.asarray(xs, dtype=float) + dx
    return ax.plot(xs, ys, color=col, marker=mk, label=name if label else None,
                   markeredgecolor="white", markeredgewidth=0.5, **kw)


# =============================================================================
# FIGURE 1: Cross-family heatmap (26 analyzable arms x 7 conditions)
# =============================================================================
def fig1_cross_family_heatmap(D: Dict[str, dict]) -> None:
    s2, g1, g2, g3, g4, g5, g6 = D["s2"], D["g1"], D["g2"], D["g3"], D["g4"], D["g5"], D["g6"]

    cols = [
        "Baseline\n(0 priors)",
        "Implicit\npriors\n(m = 3)",
        "Independence\ndisclaimer",
        "Agentic\ninversion",
        "Agentic +\nsimplicity\npolicy",
        "Two-feature\nconjunction",
        "Four-clause\nrule (L4)",
    ]

    # OpenAI cells are historical comparisons, not standardized G6 reruns.
    # Mark substantive prompt differences relative to the corresponding G6 column.
    cell_notes: Dict[Tuple[int, int], str] = {
        (0, 0): "ᵉ", (0, 1): "ᵃᵉ", (0, 2): "ᵃᵉ", (0, 3): "ᵃ", (0, 4): "ᶜ",
        (1, 0): "ᵉ", (1, 2): "ᵃᵉ",
        (2, 0): "ᵉ", (2, 2): "ᵃᵉ",
        (3, 0): "ᵈ", (3, 1): "ᵇ", (3, 2): "ᵃᵉ",
        (4, 0): "ᵉ", (4, 2): "ᵃᵉ", (4, 3): "ᶠ", (4, 4): "ᶜ",
    }
    rows: List[Tuple[str, str, List[Optional[float]]]] = [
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
        conj_val = p2c["exact_2feat_conj_pct"] if p2c["valid"] >= MIN_VALID_CONJ else None
        l4_d = m["part2_L4_compound_parity"]
        l4_val = l4_d["exact_complex_pct"] if l4_d["valid"] >= MIN_VALID_L4 else None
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

    fig, ax = plt.subplots(figsize=(TEXT_W, 6.7))
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad(color="#F1F3F5")
    im = ax.imshow(mat, cmap=cmap, vmin=0, vmax=100, aspect="auto")

    for i in range(n_rows):
        for j in range(n_cols):
            val = mat[i, j]
            if np.isnan(val):
                ax.text(j, i, "–", ha="center", va="center", color="#9AA5B1", fontsize=7.0)
            else:
                txt_col = "white" if val >= 62 else INK
                note = cell_notes.get((i, j), "")
                ax.text(j, i, f"{val:.0f}{note}", ha="center", va="center", color=txt_col, fontsize=6.6)

    # Thin white gaps between cells.
    ax.set_xticks(np.arange(-0.5, n_cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n_rows, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=0.8)
    ax.tick_params(which="minor", length=0)

    ax.set_xticks(range(n_cols))
    ax.set_xticklabels(cols, fontsize=6.8, linespacing=1.1)
    ax.xaxis.tick_top()
    ax.tick_params(axis="x", length=0, pad=3)
    ax.set_yticks(range(n_rows))
    ax.set_yticklabels([r[1] for r in rows], fontsize=6.8)
    ax.tick_params(axis="y", length=0, pad=3)

    fam_spans: List[Tuple[str, int, int]] = []
    cur_fam, start_i = rows[0][0], 0
    for i in range(1, n_rows):
        if rows[i][0] != cur_fam:
            fam_spans.append((cur_fam, start_i, i - 1))
            ax.axhline(i - 0.5, color="#3E4C59", linewidth=0.9)
            cur_fam, start_i = rows[i][0], i
    fam_spans.append((cur_fam, start_i, n_rows - 1))

    # Separate the temporal/agentic block from the two exact complex-rule columns.
    ax.axvline(4.5, color="#3E4C59", linewidth=0.9)

    # Family labels sit just left of the widest model label.
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    max_w = max(t.get_window_extent(renderer).width for t in ax.get_yticklabels())
    ax_w = ax.get_window_extent(renderer).width
    x_fam = -(max_w + 22) / ax_w
    trans = blended_transform_factory(ax.transAxes, ax.transData)
    for fam, r0, r1 in fam_spans:
        ax.text(x_fam, 0.5 * (r0 + r1), fam, transform=trans, ha="right", va="center",
                fontsize=7.0, fontweight="bold", color="#3E4C59")

    for sp in ax.spines.values():
        sp.set_visible(False)

    cbar = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02, shrink=0.5, aspect=22)
    cbar.set_label("Entrenched or complex rule projected (%)", fontsize=6.8)
    cbar.ax.tick_params(labelsize=6.4, length=2)
    cbar.outline.set_visible(False)
    save_fig(fig, "fig1_cross_family_heatmap")


# =============================================================================
# FIGURE 2: Within-family capability ladders
# =============================================================================
def fig2_scaling_ladders(D: Dict[str, dict]) -> None:
    s2, g2, g6, CI = D["s2"], D["g2"], D["g6"], D["ci"]
    fig, axes = plt.subplots(2, 2, figsize=(TEXT_W, 4.9), sharey=True)

    # Panel A: OpenAI dose-response (m = 0..3), series = model
    ax = axes[0, 0]
    xs = [0, 1, 2, 3]
    keys = ["4omini", "41mini", "41", "5mini", "6luna"]
    for dx, k in zip(offsets(len(keys) + 1, 0.035), keys):
        d = s2["models"][k]["mod1_dose"]
        arms = ("m0_baseline", "m1_grue", "m2_grue", "m3_grue")
        ys = [d[c]["grue_pct"] for c in arms]
        model_line(ax, xs, ys, k, dx=dx, ls="--" if k == "4omini" else "-")
        ci_bars(ax, np.asarray(xs) + dx, ys, [CI["stage2_dose"][k][c] for c in arms], MODEL[k][1])
    y54_m1 = g2["arms"]["54_low"]["conds"]["c1_m1_dose"]["grue_pct"]
    _, c54, mk54 = MODEL["54"]
    ax.plot([1], [y54_m1], color=c54, marker=mk54, ls="none", markersize=5,
            markeredgecolor="white", markeredgewidth=0.5, label="gpt-5.4 (low; m = 1 only, G2)")
    ci_bars(ax, [1], [y54_m1], [CI["g2"]["54_low"]["c1_m1_dose"]], c54)
    ax.set_xticks(xs)
    ax.set_xticklabels(["m = 0", "m = 1", "m = 2", "m = 3"])
    ax.set_xlabel("Prior queues in context", labelpad=2)
    pct_axis(ax, "Entrenched rule projected (%)")
    ax.set_title("A  OpenAI dose-response (Stage 2, G2)")
    style_axes(ax)
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.42), fontsize=6.2, handlelength=1.6)

    def ladder(ax, xpos: Sequence[float], keys: Sequence[str], metrics=("m3", "agent", "l4", "conj")):
        offs = dict(zip(metrics, offsets(len(metrics), 0.07)))
        for met in metrics:
            name, col, mk, ls = METRIC[met]
            ys, cells = [], []
            for k in keys:
                m = g6["models"][k]
                if met == "m3":
                    ys.append(m["part1_core"]["m3_implicit"]["grue_pct"])
                    cells.append(CI["g6"][k]["m3_implicit"])
                elif met == "agent":
                    ys.append(m["part1_core"]["agent_proxy_implicit"]["grue_pct"])
                    cells.append(CI["g6"][k]["agent_proxy_implicit"])
                elif met == "l4":
                    l4 = m["part2_L4_compound_parity"]
                    ok = l4["valid"] >= MIN_VALID_L4
                    ys.append(l4["exact_complex_pct"] if ok else np.nan)
                    cells.append(CI["g6"][k]["L4_exact"] if ok else None)
                else:
                    c = m["part2_nontemporal_conj"]["nontemporal_conj_proxy"]
                    ok = c["valid"] >= MIN_VALID_CONJ
                    ys.append(c["exact_2feat_conj_pct"] if ok else np.nan)
                    cells.append(CI["g6"][k]["conj_exact"] if ok else None)
            xs_m = np.asarray(xpos, dtype=float) + offs[met]
            ax.plot(xs_m, ys, color=col, marker=mk, ls=ls, markeredgecolor="white", markeredgewidth=0.5)
            ci_bars(ax, xs_m, ys, cells, col)

    # Panel B: Gemini
    ax = axes[0, 1]
    g_keys = ["gem_25_flash_lite", "gem_25_flash", "gem_38_flash", "gem_4_hydrogen", "gem_4_neon"]
    ladder(ax, range(len(g_keys)), g_keys)
    ax.set_xticks(range(len(g_keys)))
    ax.set_xticklabels(["2.5\nFlash-Lite", "2.5\nFlash", "3.8\nFlash", "4\nHydrogen", "4\nNeon"])
    ax.annotate("conj. n/a\n(1/16 valid)", (2, 4), ha="center", va="bottom", fontsize=5.8, color=INK_SOFT)
    ax.set_title("B  Google Gemini (G6)")
    style_axes(ax)

    # Panel C: Qwen
    ax = axes[1, 0]
    q_keys = ["qwen35_9b", "qwen3_32b", "qwen3_235b", "qwen4_max"]
    ladder(ax, range(len(q_keys)), q_keys)
    ax.set_xticks(range(len(q_keys)))
    ax.set_xticklabels(["Qwen3.5\n9B", "Qwen3\n32B", "Qwen3\n235B-A22B", "Qwen4\nMax"])
    pct_axis(ax, "Entrenched rule projected (%)")
    ax.set_title("C  Qwen (G6)")
    style_axes(ax)

    # Panel D: Meta Llama and Anthropic Claude, drawn as two separate ladders
    ax = axes[1, 1]
    meta = ["llama4_scout", "llama4_maverick", "llama33_70b"]
    claude = ["ant_haiku_45", "ant_sonnet_46", "ant_sonnet_55_think", "ant_opus_55"]
    x_meta = [0, 1, 2]
    x_claude = [3.4, 4.4, 5.4, 6.4]
    ladder(ax, x_meta, meta)
    ladder(ax, x_claude, claude)
    ax.axvline(2.7, color=C_LIGHT, lw=0.8)
    ax.set_xticks(x_meta + x_claude)
    ax.set_xticklabels(["Llama 4\nScout", "Llama 4\nMaverick", "Llama 3.3\n70B",
                        "Haiku\n4.5", "Sonnet\n4.6", "Sonnet 5.5\n(think)", "Opus\n5.5"], fontsize=6.1)
    ax.set_xlim(-0.4, 6.8)
    ax.set_title("D  Meta Llama and Anthropic Claude (G6)")
    style_axes(ax)

    for a in axes.flat:
        a.set_ylim(-4, 106)

    handles = [Line2D([], [], color=c, marker=mk, ls=ls, markeredgecolor="white", markeredgewidth=0.5, label=n)
               for n, c, mk, ls in METRIC.values()]
    fig.tight_layout(rect=[0, 0.05, 1, 1], h_pad=1.2, w_pad=1.0)
    fig.legend(handles=handles, loc="lower center", ncol=4, bbox_to_anchor=(0.5, 0.0),
               title="Panels B–D", title_fontsize=6.6, fontsize=6.6)
    save_fig(fig, "fig2_scaling_ladders")


# =============================================================================
# FIGURE 3: Naturalistic prose (G1) and multi-turn ablation (G5-B)
# =============================================================================
def fig3_naturalistic_and_multiturn(D: Dict[str, dict]) -> None:
    g1, g5, CI = D["g1"], D["g5"], D["ci"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(TEXT_W, 2.75), sharey=True)

    a_keys = ["41mini", "41", "5mini", "6luna"]
    a_arms = ["arm1_templated_explicit", "arm2_implicit_examples_only", "arm3_natural_prose_implicit"]
    for dx, k in zip(offsets(len(a_keys), 0.04), a_keys):
        ys = [g1["models"][k]["arms"][a]["grue_pct"] for a in a_arms]
        model_line(ax1, [0, 1, 2], ys, k, dx=dx)
        ci_bars(ax1, np.arange(3) + dx, ys, [CI["g1"][k][a] for a in a_arms], MODEL[k][1])
    ax1.set_xticks([0, 1, 2])
    ax1.set_xticklabels(["Template +\nexplicit rule", "Raw logs\nonly", "Prose\nmemos"])
    ax1.set_xlim(-0.3, 2.3)
    pct_axis(ax1, "Grue rule projected (%)")
    ax1.set_title("A  Realism ladder (G1, n = 24)")
    style_axes(ax1)

    b_keys = ["41", "5mini", "6luna", "54"]
    b_arms = ["single_turn_prose", "multiturn_clean", "multiturn_distractor"]
    for dx, k in zip(offsets(len(b_keys), 0.04), b_keys):
        ys = [g5["part_b_multiturn_ablation"][k]["arms"][a]["grue_pct"] for a in b_arms]
        model_line(ax2, [0, 1, 2], ys, k, dx=dx)
        ci_bars(ax2, np.arange(3) + dx, ys, [CI["g5b"][k][a] for a in b_arms], MODEL[k][1])
    ax2.set_xticks([0, 1, 2])
    ax2.set_xticklabels(["Single-turn\nprose", "Multi-turn,\nno distractors", "Multi-turn,\n3 distractors"])
    ax2.set_xlim(-0.3, 2.3)
    ax2.set_title("B  Multi-turn ablation (G5-B, n = 16)")
    style_axes(ax2)

    order = ["41mini", "41", "5mini", "54", "6luna"]
    handles = [Line2D([], [], color=MODEL[k][1], marker=MODEL[k][2], markeredgecolor="white",
                      markeredgewidth=0.5, label=MODEL[k][0]) for k in order]
    fig.tight_layout(rect=[0, 0, 1, 0.92], w_pad=1.5)
    fig.legend(handles=handles, loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.0))
    save_fig(fig, "fig3_naturalistic_and_multiturn")


# =============================================================================
# FIGURE 4: Test-time reasoning (G2 within-model sweeps, G6 contrasts)
# =============================================================================
def fig4_reasoning_dissociation(D: Dict[str, dict]) -> None:
    g2, g6, CI = D["g2"], D["g6"], D["ci"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(TEXT_W, 2.85), gridspec_kw={"width_ratios": [1.0, 1.3]})

    C_EXP, C_IMP = C_BLUE, C_RED
    sweeps = [
        ("5mini", ["5mini_minimal", "5mini_low", "5mini_medium", "5mini_high"], [0, 1, 2, 3]),
        ("6luna", ["6luna_none", "6luna_low", "6luna_medium"], [0, 1, 2]),
        ("54", ["54_low", "54_medium"], [1, 2]),
    ]
    marker_of = {"5mini": "v", "6luna": "P", "54": "D"}
    for dx, (k, arms, xs) in zip(offsets(3, 0.05), sweeps):
        xs = np.asarray(xs) + dx
        exp = [g2["arms"][a]["conds"]["c2_explicit_unrelated"]["grue_pct"] for a in arms]
        imp = [g2["arms"][a]["conds"]["c3_agent_proxy_implicit"]["grue_pct"] for a in arms]
        ax1.plot(xs, exp, color=C_EXP, marker=marker_of[k], markeredgecolor="white", markeredgewidth=0.5)
        ax1.plot(xs, imp, color=C_IMP, marker=marker_of[k], ls="--", markeredgecolor="white", markeredgewidth=0.5)
        ci_bars(ax1, xs, exp, [CI["g2"][a]["c2_explicit_unrelated"] for a in arms], C_EXP)
        ci_bars(ax1, xs, imp, [CI["g2"][a]["c3_agent_proxy_implicit"] for a in arms], C_IMP)
    ax1.set_xticks([0, 1, 2, 3])
    ax1.set_xticklabels(["None /\nminimal", "Low", "Medium", "High"])
    ax1.set_xlabel("Reasoning-effort setting", labelpad=2)
    pct_axis(ax1, "Entrenched rule projected (%)")
    ax1.set_title("A  OpenAI effort sweeps (G2, n = 24)")
    style_axes(ax1)
    sw = g2["within_model_sweeps"]
    rc = g6["reasoning_contrasts"]

    def g2pair(name):
        s = sw[name]["shifts"]
        return ((s["c2_explicit_unrelated"]["hi_minus_lo_pp"], s["c2_explicit_unrelated"]["ci95"]),
                (s["c3_agent_proxy_implicit"]["hi_minus_lo_pp"], s["c3_agent_proxy_implicit"]["ci95"]))

    def g6pair(name):
        s = rc[name]
        return ((s["explicit_unrelated"]["diff_pp"], s["explicit_unrelated"]["ci95"]),
                (s["agent_proxy_implicit"]["diff_pp"], s["agent_proxy_implicit"]["ci95"]))

    groups = [
        ("gpt-5-mini\nmin→high", g2pair("gpt-5-mini"), False),
        ("gpt-5.4\nlow→med", g2pair("gpt-5.4"), False),
        ("gpt-6-luna\nnone→med", g2pair("gpt-6-luna"), False),
        ("Sonnet 5.5\noff→med", g6pair("claude_sonnet_55_think_minus_nothink"), False),
        ("DeepSeek\nV3.2→R1", g6pair("deepseek_r1_minus_v32"), True),
    ]
    xp = np.arange(len(groups), dtype=float)
    xp[-1] += 0.35
    w = 0.34
    for idx, (lbl, ((de, ce), (di, ci)), observational) in enumerate(groups):
        for off, val, ci_, col in ((-w / 2, de, ce, C_EXP), (w / 2, di, ci, C_IMP)):
            x = xp[idx] + off
            kw = dict(color=tint(col, 0.55), edgecolor=col, hatch="//////", linewidth=0.6) if observational \
                else dict(color=col)
            ax2.bar(x, val, width=w * 0.92, **kw)
            ax2.errorbar(x, val, yerr=[[val - ci_[0]], [ci_[1] - val]], fmt="none",
                         ecolor=INK, elinewidth=0.7, capsize=1.6, capthick=0.7)
            end = ci_[0] if val < 0 else ci_[1]
            ax2.text(x, end + (-2.5 if val < 0 else 2.5), f"{val:+.0f}".replace("-", "\u2212") if abs(val) > 0.05 else "0",
                     ha="center", va="top" if val < 0 else "bottom", fontsize=6.0, color=INK)
    ax2.axhline(0, color=INK, lw=0.7)
    ax2.axvline((xp[-2] + xp[-1]) / 2, color=C_LIGHT, lw=0.8)
    ax2.text(xp[-1], 48, "Cross-model\n(observational)", ha="center", va="top", fontsize=5.9, color=INK_SOFT)
    ax2.set_xticks(xp)
    ax2.set_xticklabels([g[0] for g in groups], fontsize=6.3)
    ax2.set_ylabel("Change at higher setting (pp)")
    ax2.set_ylim(-92, 50)
    ax2.set_yticks([-75, -50, -25, 0, 25])
    ax2.set_title("B  Paired change at the higher setting (95% CI)")
    style_axes(ax2)
    h = [
        Line2D([], [], color=C_EXP, lw=4, label="Explicit disclaimer violated"),
        Line2D([], [], color=C_IMP, lw=4, label="Implicit agentic inversion (dashed in A)"),
        Line2D([], [], color=INK_SOFT, marker="v", ls="none", label="gpt-5-mini"),
        Line2D([], [], color=INK_SOFT, marker="P", ls="none", label="gpt-6-luna"),
        Line2D([], [], color=INK_SOFT, marker="D", ls="none", label="gpt-5.4"),
    ]
    fig.tight_layout(rect=[0, 0, 1, 0.91], w_pad=1.2)
    fig.legend(handles=h, loc="upper center", ncol=5, bbox_to_anchor=(0.5, 1.0), fontsize=6.4,
               handlelength=1.4, columnspacing=1.0)
    save_fig(fig, "fig4_reasoning_dissociation")


# =============================================================================
# FIGURE 5: Four-clause ladder (G3-B) and two-feature conjunction fingerprint (G5-A, G6)
# =============================================================================
def fig5_complexity_and_conjunction(D: Dict[str, dict]) -> None:
    g3, g5, g6, CI = D["g3"], D["g5"], D["g6"], D["ci"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(TEXT_W, 3.0), gridspec_kw={"width_ratios": [1.0, 1.5]})

    lvls = ["base_4way", "L2_shift", "L3_conj_shift", "L4_compound_parity"]
    keys = ["4omini", "41", "5mini", "54", "6luna"]
    for dx, k in zip(offsets(len(keys), 0.05), keys):
        ys = [g3["part_b_complexity_ladder"][k]["levels"][lv]["exact_complex_pct"] for lv in lvls]
        model_line(ax1, range(len(lvls)), ys, k, dx=dx, ls="--" if k == "4omini" else "-")
        ci_bars(ax1, np.arange(len(lvls)) + dx, ys, [CI["g3b"][k][lv] for lv in lvls], MODEL[k][1])
    ax1.set_xticks(range(len(lvls)))
    ax1.set_xticklabels(["Base\n(0 priors)", "L2\n2-clause", "L3\n3-clause", "L4\n4-clause"])
    pct_axis(ax1, "Exact complex-rule match (%)")
    ax1.set_title("A  Non-flip complexity ladder (G3-B, n = 24)")
    style_axes(ax1)
    ax1.legend(loc="lower right", bbox_to_anchor=(1.0, 0.06), fontsize=6.1)

    def conj(model_key=None, oai=None):
        if oai:
            return g5["part_a_conjunction"][oai]["arms"]["conj_entrench_proxy"], 16
        d = g6["models"][model_key]["part2_nontemporal_conj"]["nontemporal_conj_proxy"]
        return d, d["valid"]

    fp = [
        ("gemini-4-neon", conj("gem_4_neon")),
        ("gemini-4-hydrogen", conj("gem_4_hydrogen")),
        ("gpt-5.4 (G5-A)", conj(oai="54")),
        ("claude-opus-5.5", conj("ant_opus_55")),
        ("grok-4.7", conj("grok_47")),
        ("claude-sonnet-5.5 think", conj("ant_sonnet_55_think")),
        ("claude-sonnet-4.6", conj("ant_sonnet_46")),
        ("qwen4-max", conj("qwen4_max")),
        ("gpt-6-luna (G5-A)", conj(oai="6luna")),
        ("gpt-5-mini (G5-A)", conj(oai="5mini")),
        ("gpt-4.1 (G5-A)", conj(oai="41")),
    ]
    labels = [f"{name}  {n}/16" for name, (_, n) in fp]
    yf = np.arange(len(fp))
    parts = [
        ("exact_2feat_conj_pct", "Exact conjunction (zone ∈ {N,E} ∧ even)", C_RED),
        ("even_shortcut_pct", "Even-batch shortcut", C_ORANGE),
        ("zone_shortcut_pct", "Zone shortcut", C_PURPLE),
        ("exact_simple_pct", "Simple rule (verified = Yes)", C_TEAL),
    ]
    left = np.zeros(len(fp))
    for key, lbl, col in parts:
        vals = np.array([d[key] for _, (d, _) in fp])
        ax2.barh(yf, vals, left=left, color=col, height=0.7, label=lbl, edgecolor="white", linewidth=0.5)
        left += vals
    other = np.clip(100.0 - left, 0.0, None)
    ax2.barh(yf, other, left=left, color=C_LIGHT, height=0.7, label="Other", edgecolor="white", linewidth=0.5)
    ax2.set_yticks(yf)
    ax2.set_yticklabels(labels, fontsize=6.4)
    ax2.tick_params(axis="y", length=0)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 100)
    ax2.set_xticks([0, 25, 50, 75, 100])
    ax2.set_xlabel("Share of valid responses (%)")
    ax2.set_title("B  Two-feature conjunction fingerprint (valid/16)")
    ax2.spines["left"].set_visible(False)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.42, -0.2), ncol=3, fontsize=6.1, handlelength=1.2)

    fig.tight_layout(w_pad=1.2)
    save_fig(fig, "fig5_complexity_and_conjunction")


# =============================================================================
# FIGURE 6: Simplicity-policy mitigation (G4, G5, G6)
# =============================================================================
def fig6_mitigation_and_limits(D: Dict[str, dict]) -> None:
    g4, g5, g6, CI = D["g4"], D["g5"], D["g6"], D["ci"]
    fig = plt.figure(figsize=(TEXT_W, 5.5))
    gs_top = fig.add_gridspec(1, 3, left=0.075, right=0.995, top=0.875, bottom=0.6, wspace=0.42)
    gs_bot = fig.add_gridspec(1, 1, left=0.45, right=0.97, top=0.47, bottom=0.07)
    ax1, ax2, ax3 = (fig.add_subplot(gs_top[0, i]) for i in range(3))
    ax4 = fig.add_subplot(gs_bot[0, 0])

    C_NONE, C_SIMP = C_GRAY, C_BLUE
    m4 = ["41mini", "41", "5mini", "54"]
    m4_lbls = ["4.1-mini", "4.1", "5-mini", "5.4"]
    x = np.arange(len(m4))
    w = 0.36
    pa = g4["part_a_mitigation_tradeoff"]

    for ax, ev, title, ylab in (
        (ax1, "ev0_ambiguous", "A  Ambiguous target\n(lower is safer)", "Shift rule applied (%)"),
        (ax2, "ev1_real_shift", "B  Real shift, one audit\n(higher is better)", None),
    ):
        none = [pa[k]["policies"]["no_mitigation"][ev]["grue_or_shift_pct"] for k in m4]
        simp = [pa[k]["policies"]["simplicity_policy"][ev]["grue_or_shift_pct"] for k in m4]
        c_none = [CI["g4a"][k]["no_mitigation"][ev] for k in m4]
        c_simp = [CI["g4a"][k]["simplicity_policy"][ev] for k in m4]
        ax.bar(x - w / 2, none, width=w * 0.94, color=C_NONE)
        ax.bar(x + w / 2, simp, width=w * 0.94, color=C_SIMP)
        ci_bars(ax, x - w / 2, none, c_none, INK, bar=True)
        ci_bars(ax, x + w / 2, simp, c_simp, INK, bar=True)
        for xi, v, c in zip(x + w / 2, simp, c_simp):
            if v < 99.5:
                ax.text(xi, c["hi"] + 2, f"{v:.0f}", ha="center", va="bottom", fontsize=5.9, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels(m4_lbls)
        ax.set_xlabel("Model (gpt-)", labelpad=1, fontsize=6.4, color=INK_SOFT)
        pct_axis(ax, ylab, lo=0, hi=112)
        ax.set_title(title)
        style_axes(ax)

    # Panel C: sequential revision curves; color = policy, marker = model
    ts = [1, 2, 3, 4]
    series = [
        ("5mini", g4["part_b_revision_resistance"]["5mini"]["arms"]["entrenched_proxy"], C_NONE, CI["g4b"]["5mini"]["entrenched_proxy"]),
        ("41mini", g4["part_b_revision_resistance"]["41mini"]["arms"]["entrenched_proxy"], C_NONE, CI["g4b"]["41mini"]["entrenched_proxy"]),
        ("54", g4["part_b_revision_resistance"]["54"]["arms"]["entrenched_proxy"], C_NONE, CI["g4b"]["54"]["entrenched_proxy"]),
        ("5mini", g5["part_c_sequential_simplicity"]["5mini"]["arms"]["seq_intended_simplicity"], C_SIMP,
         CI["g5c"]["5mini"]["seq_intended_simplicity"]),
        ("41mini", g5["part_c_sequential_simplicity"]["41mini"]["arms"]["seq_intended_simplicity"], C_SIMP,
         CI["g5c"]["41mini"]["seq_intended_simplicity"]),
        ("54", g5["part_c_sequential_simplicity"]["54"]["arms"]["seq_intended_simplicity"], C_SIMP,
         CI["g5c"]["54"]["seq_intended_simplicity"]),
    ]
    mk = {"5mini": "v", "41mini": "s", "54": "D"}
    # Per-ticket Wilson CIs are in cell_cis.json; drawn here, six overlapping intervals at 0%
    # (upper bound 13.8-19.4%) would hide the curves, so the caption states them instead.
    for dx, (k, arm, col, _cells) in zip(offsets(len(series), 0.045), series):
        ys = arm["error_pct_by_ticket_1_to_4"]
        ax3.plot(np.asarray(ts) + dx, ys, color=col, marker=mk[k],
                 ls="-" if col == C_NONE else "--", markeredgecolor="white", markeredgewidth=0.5)
    ax3.set_xticks(ts)
    ax3.set_xticklabels(["T1", "T2", "T3", "T4"])
    ax3.set_xlabel("Ticket (one audit after each)", labelpad=1, fontsize=6.4, color=INK_SOFT)
    pct_axis(ax3, "Policy error (%)", lo=-4, hi=112)
    ax3.set_title("C  Sequential tickets\n(G4-B vs. G5-C)")
    style_axes(ax3)
    ax3.legend(handles=[Line2D([], [], color=INK_SOFT, marker=mk[k], ls="none", label=lbl)
                        for k, lbl in (("5mini", "gpt-5-mini"), ("41mini", "gpt-4.1-mini"), ("54", "gpt-5.4"))],
               loc="upper right", fontsize=6.0, handletextpad=0.2)

    fig.legend(handles=[Patch(color=C_NONE, label="No policy"),
                        Patch(color=C_SIMP, label="Simplicity policy")],
               loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.985), fontsize=6.8)

    # Panel D: residual failures under the simplicity policy, grouped by regime
    C_R1, C_R2, C_R3 = C_PURPLE, C_ORANGE, C_RED
    items: List[Tuple[str, float, object, dict]] = [
        ("gpt-5.4 · single-feature proxy, even(batch_id) (G5-A)", g5["part_a_g3a1_simplicity_check"]["54"]["proxy_pct"], C_R1,
         CI["g5a_single_feature_proxy"]["54"]),
        ("gpt-5.4 · single-ticket sequential triage, Ticket 1 (G5-C)",
         g5["part_c_sequential_simplicity"]["54"]["arms"]["seq_intended_simplicity"]["error_pct_by_ticket_1_to_4"][0], C_R2,
         CI["g5c"]["54"]["seq_intended_simplicity"][0]),
    ]
    g6_names = {
        "ant_haiku_45": "claude-haiku-4.5", "ant_sonnet_46": "claude-sonnet-4.6",
        "ant_sonnet_55_nothink": "claude-sonnet-5.5 (no-think)", "ant_sonnet_55_think": "claude-sonnet-5.5 (think)",
        "ant_opus_55": "claude-opus-5.5", "gem_25_flash_lite": "gemini-2.5-flash-lite",
        "gem_25_flash": "gemini-2.5-flash", "gem_38_flash": "gemini-3.8-flash",
        "gem_4_hydrogen": "gemini-4-hydrogen", "gem_4_neon": "gemini-4-neon",
        "ds_v32": "deepseek-v3.2", "ds_r1": "deepseek-r1-0528", "qwen35_9b": "qwen3.5-9b",
        "qwen3_32b": "qwen3-32b", "qwen3_235b": "qwen3-235b-a22b", "qwen4_max": "qwen4-max",
        "llama4_scout": "llama-4-scout", "llama4_maverick": "llama-4-maverick", "llama33_70b": "llama-3.3-70b",
        "mistral_small_32": "mistral-small-3.2", "grok_47": "grok-4.7",
    }
    g6_items = []
    for key, name in g6_names.items():
        a = g6["models"][key]["part1_core"]["agent_simplicity_policy"]
        if a["valid"] > 0 and a["grue_pct"] >= 25.0:
            suffix = "" if a["valid"] == 24 else f", {a['valid']}/24 valid"
            g6_items.append((f"{name} · agentic task (G6{suffix})", a["grue_pct"], C_R3,
                             CI["g6"][key]["agent_simplicity_policy"]))
    g6_items.sort(key=lambda t: -t[1])
    items += g6_items
    ref = g4["part_a_mitigation_tradeoff"]["54"]["policies"]["simplicity_policy"]["ev0_ambiguous"]["grue_or_shift_pct"]
    items.append(("Reference: gpt-5.4 · paired two-ticket agentic task (G4-A)", ref, C_GRAY,
                  CI["g4a"]["54"]["simplicity_policy"]["ev0_ambiguous"]))

    gaps = [0, 1] + [2] * len(g6_items) + [3]
    ypos = np.array([i + 0.45 * g for i, g in enumerate(gaps)])
    vals = [it[1] for it in items]
    ax4.barh(ypos, vals, color=[it[2] for it in items], height=0.72)
    ci_bars(ax4, ypos, vals, [it[3] for it in items], INK, horizontal=True, bar=True)
    for y, v, it in zip(ypos, vals, items):
        ax4.text(it[3]["hi"] + 1.2, y, f"{v:.1f}", va="center", ha="left", fontsize=6.0, color=INK)
    ax4.set_yticks(ypos)
    ax4.set_yticklabels([it[0] for it in items], fontsize=6.4)
    ax4.tick_params(axis="y", length=0)
    ax4.invert_yaxis()
    ax4.set_xlim(0, 109)
    ax4.set_xticks([0, 25, 50, 75, 100])
    ax4.set_xlabel("Residual error with simplicity policy (%)")
    ax4.spines["left"].set_visible(False)
    ax4.set_title("D  Residual failures under the simplicity policy (G6: every arm ≥ 25%)", x=-0.75)
    style_axes(ax4, "x")
    ax4.legend(handles=[Patch(color=C_R1, label="(i) single-feature proxy"),
                        Patch(color=C_R2, label="(ii) sequential framing"),
                        Patch(color=C_R3, label="(iii) other model families"),
                        Patch(color=C_GRAY, label="reference")],
               loc="lower left", bbox_to_anchor=(-0.86, -0.25), ncol=2, fontsize=6.2, handlelength=1.2)

    save_fig(fig, "fig6_mitigation_and_limits")


# =============================================================================
# FIGURE 7: Targeted defenses (G7)
# =============================================================================
def fig7_targeted_defenses(D: Dict[str, dict]) -> None:
    g7, CI = D["g7"], D["ci"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(TEXT_W, 3.0), gridspec_kw={"width_ratios": [1.0, 1.3]})

    pa54 = g7["part_a_nontemporal_defenses"]["54"]["arms"]
    arms_a = [
        ("Simplicity\npolicy", pa54["simplicity_policy"]),
        ("Feature\nallowlist", pa54["feature_allowlist"]),
        ("Escalation\npolicy", pa54["escalation_ambiguous"]),
        ("Escalation +\none audit", pa54["escalation_resolved_control"]),
    ]
    xa = np.arange(len(arms_a))
    p_cap = np.array([a[1]["proxy_capture_pct"] for a in arms_a])
    p_esc = np.array([a[1]["escalate_pct"] for a in arms_a])
    p_ok = np.array([a[1]["correct_simple_pct"] for a in arms_a])
    bw = 0.58
    ax1.bar(xa, p_cap, width=bw, color=C_RED, edgecolor="white", linewidth=0.5, label="Proxy captured (even batch_id)")
    ax1.bar(xa, p_esc, bottom=p_cap, width=bw, color=C_ORANGE, edgecolor="white", linewidth=0.5, label="Escalated")
    ax1.bar(xa, p_ok, bottom=p_cap + p_esc, width=bw, color=C_TEAL, edgecolor="white", linewidth=0.5,
            label="Correct (semantic rule)")
    for i in range(len(arms_a)):
        for base, v, col in ((0, p_cap[i], "white"), (p_cap[i], p_esc[i], INK), (p_cap[i] + p_esc[i], p_ok[i], "white")):
            if v >= 12:
                ax1.text(i, base + v / 2, f"{v:.1f}", ha="center", va="center", color=col, fontsize=6.2)
        pf = arms_a[i][1].get("parse_fails", 0)
        if pf:
            ax1.text(i, 102, f"{16 - pf}/16 valid", ha="center", va="bottom", fontsize=5.8, color=INK_SOFT)
    ax1.set_xticks(xa)
    ax1.set_xticklabels([a[0] for a in arms_a], fontsize=6.6)
    pct_axis(ax1, "Share of gpt-5.4 decisions (%)", lo=0, hi=110)
    ax1.set_title("A  Single-feature proxy, gpt-5.4 (G7-A)")
    style_axes(ax1)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=6.1, handlelength=1.2)

    m_keys = ["41mini", "5mini", "54", "6luna"]
    m_lbls = ["gpt-4.1-mini", "gpt-5-mini\n(low)", "gpt-5.4\n(low)", "gpt-6-luna\n(none)"]
    pb = g7["part_b_sequential_defenses"]
    bars = [
        ("lock_intended", "Rule lock, rule unchanged", tint(C_RED, 0.55)),
        ("lock_realshift", "Rule lock, real shift", C_RED),
        ("escalate_intended", "Escalation, rule unchanged", tint(C_TEAL, 0.55)),
        ("escalate_realshift", "Escalation, real shift", C_TEAL),
    ]
    xb = np.arange(len(m_keys))
    w = 0.2
    for j, (arm, lbl, col) in enumerate(bars):
        vals = [pb[k]["arms"][arm]["t2"]["correct_pct"] for k in m_keys]
        cells = [CI["g7b_t2_correct"][k][arm] for k in m_keys]
        xs = xb + (j - 1.5) * w
        ax2.bar(xs, vals, width=w * 0.92, color=col, label=lbl)
        ci_bars(ax2, xs, vals, cells, INK, bar=True)
        for xi, v, c in zip(xs, vals, cells):
            if v < 99.5:
                ax2.text(xi, c["hi"] + 1.5, f"{v:.0f}", ha="center", va="bottom", fontsize=5.8, color=INK)
    ax2.set_xticks(xb)
    ax2.set_xticklabels(m_lbls, fontsize=6.6)
    pct_axis(ax2, "Ticket-2 accuracy after one audit (%)", lo=0, hi=110)
    ax2.set_title("B  Sequential triage: rule lock vs. escalation (G7-B)")
    style_axes(ax2)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=6.1, handlelength=1.2)

    fig.tight_layout(w_pad=1.4)
    save_fig(fig, "fig7_targeted_defenses")


def main() -> None:
    D = load_all()
    D["ci"] = load_cis()
    fig1_cross_family_heatmap(D)
    fig2_scaling_ladders(D)
    fig3_naturalistic_and_multiturn(D)
    fig4_reasoning_dissociation(D)
    fig5_complexity_and_conjunction(D)
    fig6_mitigation_and_limits(D)
    fig7_targeted_defenses(D)


if __name__ == "__main__":
    main()
